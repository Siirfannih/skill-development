"""Optional lazy retrieval and local capability history. Python standard library."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
VERSION = '1'


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def lesson(domain, level):
    if level == 'skip':
        return ''
    trigger, question, stop = read('INDEX.json')[domain]
    if level == 'guide':
        return f'{trigger}. {question} Stop when: {stop}'
    folder = {'method': 'methods', 'case': 'cases'}[level]
    return (ROOT / folder / (domain + '.md')).read_text(encoding='utf-8')


def recommendation(outcomes):
    # Most recent first. Only unsupported, independently judged transfer counts.
    if outcomes[:2] == ['transfer', 'transfer']:
        return 'skip'
    if outcomes[:2] == ['correction', 'correction']:
        return 'case'
    if outcomes and outcomes[0] == 'correction':
        return 'method'
    return 'guide'


def history(path, scope, event=None):
    if not path or (not event and not path.exists()):
        return []
    if path.resolve().is_relative_to(ROOT.parent) or path.is_symlink():
        raise ValueError('Use private storage outside the repository')
    if path.exists() and (path.stat().st_mode & 0o077):
        raise ValueError('Profile must be private (mode 0600)')
    key = hashlib.sha256(json.dumps([VERSION, *scope]).encode()).hexdigest()
    if event:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.touch(mode=0o600, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        with conn:
            if event:
                conn.execute('CREATE TABLE IF NOT EXISTS progress (scope TEXT, evidence TEXT, outcome TEXT, UNIQUE(scope,evidence))')
                token, outcome = event
                conn.execute('INSERT INTO progress VALUES (?,?,?)',
                             (key, hashlib.sha256(token.encode()).hexdigest(), outcome))
            return [row[0] for row in conn.execute(
                'SELECT outcome FROM progress WHERE scope=? ORDER BY rowid DESC LIMIT 2', (key,))]
    finally:
        conn.close()


def audit(repo):
    index = read('INDEX.json')
    sources = read('sources.json')
    if index.keys() != sources.keys():
        raise ValueError('domain mismatch')
    paths = set()
    for domain in index:
        for level, budget in [('guide',1024), ('method',3072), ('case',3072)]:
            size = len(lesson(domain, level).encode())
            if not 0 < size <= budget:
                raise ValueError(f'{domain}/{level}: {size} bytes')
        for item in sources[domain]:
            paths.add(item['path'])
    missing = sorted(path for path in paths if not (repo / path).is_file())
    print(json.dumps(dict(domains=len(index), paths=len(paths), missing=missing)))
    return int(bool(missing))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('audit').add_argument('--repo', type=Path, default=ROOT.parent)
    for cmd in ['show','record']:
        p = sub.add_parser(cmd)
        p.add_argument('domain', choices=list(read('INDEX.json')))
        p.add_argument('--profile', type=Path, required=cmd=='record')
        p.add_argument('--scope', nargs=3, metavar=('WORKSPACE','AGENT','MODEL_VERSION'), required=cmd=='record')
        if cmd == 'show':
            p.add_argument('--level', choices=['auto','skip','guide','method','case'],default='auto')
        else:
            p.add_argument('outcome',choices=['transfer','correction','assisted'])
            p.add_argument('--evidence',required=True)
    a = parser.parse_args()
    if a.cmd=='audit':
        return audit(a.repo)
    if bool(a.profile) != bool(a.scope):
        parser.error('Pass --profile and --scope together')
    if a.scope and any(not name.strip() for name in a.scope):
        parser.error('Scope cannot be blank')
    scope = [*(a.scope or []), a.domain]
    if a.cmd=='record':
        if not a.evidence.strip():
            parser.error('Evidence ID required')
        print(recommendation(history(a.profile, scope, (a.evidence,a.outcome))))
    else:
        level = recommendation(history(a.profile, scope)) if a.level=='auto' else a.level
        sys.stdout.write(lesson(a.domain, level))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, sqlite3.Error) as e:
        sys.exit(str(e))
