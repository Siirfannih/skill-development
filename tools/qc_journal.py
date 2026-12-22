"""Append-only local recovery events and optional exact report copies (SQLite)."""
import fcntl
import hashlib
import json
import os
import sqlite3
import stat
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

_COLUMNS = "id, at, case_key, payload, snapshot_sha256"


def _private(path, mode, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(info.st_mode) or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != mode
            or (not directory and info.st_nlink != 1)):
        raise ValueError(f"Expected private {'directory' if directory else 'file'} {path} ({mode:o})")


@contextmanager
def _open(root, write=False):
    root = Path(root)
    db = root / "journal.sqlite3"
    if write:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
    elif not os.path.lexists(root):
        yield None
        return
    _private(root, 0o700, directory=True)
    # Serialize first use, including the ignore file, before exposing a database.
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    conn = None
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            if write:
                ignore = root / ".gitignore"
                if not os.path.lexists(ignore):
                    with os.fdopen(os.open(ignore, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
                        f.write(b"*\n")
                if ignore.is_symlink() or not ignore.is_file() or ignore.read_bytes().strip() != b"*":
                    raise ValueError("Journal requires a dedicated directory with .gitignore '*'")
                if not os.path.lexists(db):
                    os.close(os.open(db, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            if os.path.lexists(db):
                _private(db, 0o600)
                conn = sqlite3.connect(db, timeout=15, isolation_level=None)
                if write and db.stat().st_size == 0:
                    conn.executescript("""
                        BEGIN IMMEDIATE;
                        CREATE TABLE events (
                            id INTEGER PRIMARY KEY, at TEXT NOT NULL, case_key TEXT NOT NULL,
                            payload TEXT NOT NULL, snapshot_sha256 TEXT, snapshot BLOB);
                        CREATE INDEX events_case ON events(case_key, id);
                        COMMIT;
                    """)
        finally:
            os.close(fd)
        yield conn
    finally:
        if conn is not None:
            conn.close()  # also rolls back any uncommitted write


def _decode(row):
    event_id, at, key, payload, digest = row
    return dict(json.loads(payload), id=event_id, at=at, key=key, snapshot_sha256=digest)


def append(root, key, event, *, expected=None, snapshot=None):
    """Compare the last event ID for this case and append in one write transaction."""
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Expected non-empty case key")
    if not isinstance(event, dict) or {"at", "id", "key", "snapshot_sha256"}.intersection(event):
        raise ValueError("Expected an event object without journal metadata")
    if expected is not None and (type(expected) is not int or expected < 0):
        raise ValueError("Expected a nonnegative integer ID or None")
    if snapshot is not None and not isinstance(snapshot, bytes):
        raise ValueError("Expected report bytes or None")
    payload = json.dumps(event, ensure_ascii=False, allow_nan=False)
    digest = hashlib.sha256(snapshot).hexdigest() if snapshot is not None else None
    with _open(root, write=True) as conn:
        conn.execute("BEGIN IMMEDIATE")
        if expected is not None:
            last = conn.execute("SELECT COALESCE(MAX(id), 0) FROM events WHERE case_key=?", (key,)).fetchone()[0]
            if last != expected:
                raise ValueError(f"Journal conflict: expected event {expected}, current event {last}")
        at = datetime.now(timezone.utc).isoformat()
        cur = conn.execute("INSERT INTO events(at, case_key, payload, snapshot_sha256, snapshot) "
                           "VALUES (?,?,?,?,?)", (at, key, payload, digest, snapshot))
        conn.commit()
        return _decode((cur.lastrowid, at, key, payload, digest))


def history(root, key=None):
    with _open(root) as conn:
        if conn is None:
            return []
        query = f"SELECT {_COLUMNS} FROM events"
        if key is not None:
            query += " WHERE case_key=?"
        return [_decode(row) for row in conn.execute(query + " ORDER BY id", () if key is None else (key,))]


def latest(root, key):
    with _open(root) as conn:
        if conn is None:
            return None
        row = conn.execute(f"SELECT {_COLUMNS} FROM events WHERE case_key=? ORDER BY id DESC LIMIT 1",
                           (key,)).fetchone()
        return _decode(row) if row else None


def read_snapshot(root, event_id):
    with _open(root) as conn:
        if conn is None:
            return None
        row = conn.execute("SELECT snapshot, snapshot_sha256 FROM events WHERE id=?", (event_id,)).fetchone()
        if not row:
            return None
        data, digest = row
        if (hashlib.sha256(data).hexdigest() if data is not None else None) != digest:
            raise ValueError("Snapshot does not match recorded digest")
        return data
