"""Local review queue. No scores, release permissions or external calls."""
import argparse
import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

from qc_journal import append, history, latest, read_snapshot

ROOT = Path('qc/.qc-recovery')
ACTIONS = {
    'repair': 'Perbaiki hanya dampak yang terbukti. Jaga versi lama dan periksa hasil baru.',
    'verify': 'Lengkapi bukti dari sumber yang sama. Jangan ubah karya untuk mengisi laporan.',
    'independent': 'Tahan klaim. Berikan brief dan hasil ke peninjau lain sebelum memperlihatkan alasan QC.',
    'owner': 'Tanyakan keputusan yang belum jelas dengan contoh dan konsekuensinya. Jangan belanjakan kredit.',
    'advisory': 'Sinyal saja. Pertahankan karya bila tujuan tercapai.',
    'recheck': 'Uji ulang pada hasil yang dimaksud. Keputusan ini tidak menggantikan pemeriksaan teknis.',
    'closed': 'Kasus ditutup. Persetujuan tayang tetap terpisah.',
}
ROUTE = dict(production='repair', integrity='independent', missing='verify',
             dispute='independent', preference='owner', permission='owner', indicator='advisory')


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as f:
        if not Path(path).stat().st_size:
            raise ValueError('empty evidence')
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def record(root, key, kind, reasons, snapshot, artifact, *, passed=False, meta=None):
    if kind not in ROUTE or not key.strip():
        raise ValueError('unknown finding or empty case')
    old = latest(root, key)
    if passed and (not old or old['state'] == 'closed'):
        return None
    active = old and old['state'] != 'closed'
    # An independent decision authorizes a new attempt without erasing history.
    attempts = old['attempts'] if active and old['event'] not in (
        'repair','recheck','owner-record') else 0
    hold = active and old['state'] in ('independent', 'owner')
    if passed:
        state = old['state'] if hold else 'closed'
    else:
        state = ROUTE[kind]
        attempts += 1
        if active and old['state'] == 'owner':
            state = 'owner'
        elif hold or (attempts > 1 and state in ('verify','repair')):
            state = 'independent'
    event = dict(event='check_ok' if passed else 'finding', kind=kind, state=state,
                 artifact=artifact, attempts=attempts, reasons=reasons, action=ACTIONS[state])
    if active:
        event['parent'] = old['id']
        event['reviewers'] = old.get('reviewers', [])
        if hold:
            event['hold_kind'] = old.get('hold_kind', old['kind'])
            # Keep the original problem visible after an otherwise positive check.
            if passed:
                event['kind'] = event['hold_kind']
    if active and kind == 'integrity':
        event['hold_kind'] = 'integrity'
    if meta:
        event.update(meta)
        if active:
            event['reviewers'] = list(dict.fromkeys(old.get('reviewers',[]) + meta.get('reviewers',[])))
    return append(root, key, event, expected=old['id'] if old else 0, snapshot=snapshot)


def machine(root, key, kind, reasons, snapshot, artifact, passed=False):
    return record(root, key, kind, reasons, snapshot, artifact, passed=passed)


def follow(root, old, action, state, **fields):
    event = {k: old[k] for k in ('artifact','kind','attempts','reviewers','hold_kind',
                                 'source','impact','case_file') if k in old}
    event.update(event=action, state=state, action=ACTIONS[state], parent=old['id'])
    event.update(fields)
    return append(root, old['key'], event, expected=old['id'])


def design(root, name, raw):
    data = json.loads(raw)
    if data['juri'] != name:
        raise ValueError('juri mismatch')
    errors = data.get('errorsHalaman')
    if errors or any(x.get('tidakTerukur') for x in data.get('slide',{}).values()):
        kind, ok = 'missing', False
    elif name == 'teks_cek' and data.get('lulus') is True and any(
            x.get('kecil') for x in data.get('slide',{}).values()):
        kind, ok = 'indicator', False
    elif name == 'hierarki_cek':
        kind, ok = 'indicator', data['temuan'] == 0
    else:
        if type(data.get('lulus')) is not bool:
            raise ValueError('lulus must be boolean')
        kind, ok = ('missing' if name=='aset_cek' else 'dispute'), data['lulus']
    return machine(root, 'design:'+name, kind, [name] if not ok else [], raw,
                   hashlib.sha256(raw).hexdigest(), passed=ok)


def text(value):
    if not value.strip():
        raise argparse.ArgumentTypeError('empty value')
    return value.strip()


def case(root, eid):
    for e in history(root):
        if e['id']==eid:
            return e
    raise ValueError('unknown event')


def run(a):
    root = a.root
    if a.cmd=='design':
        raw = sys.stdin.buffer.read() if a.file=='-' else Path(a.file).read_bytes()
        return design(root,a.name,raw)
    if a.cmd=='history':
        return history(root,a.key)
    if a.cmd=='queue':
        last = {e['key']:e for e in history(root)}
        # Do not prime the new reviewer with previous conclusions.
        return [{k:e[k] for k in ('key','id','state','action','artifact','case_file') if k in e}
                for e in last.values() if e['state'] not in ('closed','advisory')]
    if a.cmd=='report':
        kind = a.kind
        if a.author.casefold()==a.by.casefold():
            raise ValueError('declare distinct creator and reviewer')
        proof = sha(a.evidence) if a.evidence else None
        if kind=='production' and not (a.source and a.impact and proof):
            kind='dispute'
        key = 'work:'+a.key
        prior = latest(root,key)
        if prior and prior['state'] not in ('closed','advisory'):
            raise ValueError('active case: appeal, decide or submit against its latest ID')
        raw = a.report.read_bytes() if a.report else json.dumps(
            vars(a), default=str, ensure_ascii=False).encode()
        return record(root,key,kind,[a.reason],raw,sha(a.artifact),meta=dict(
            requested=a.kind,source=a.source,impact=a.impact,evidence=proof,
            reviewers=[a.author,a.by],case_file=str(a.artifact.absolute())))
    if a.cmd=='snapshot':
        b=read_snapshot(root,a.id)
        if b is None:
            raise ValueError('no snapshot on this event')
        with os.fdopen(os.open(a.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as f:
            f.write(b)
        return dict(saved=str(a.out))
    old = case(root,a.id)
    if latest(root,old['key'])['id']!=a.id or old['state']=='closed':
        raise ValueError('stale or closed event')
    if a.cmd=='submit':
        if not old['key'].startswith('work:') or old['state'] not in ('repair','verify','recheck'):
            raise ValueError('use original checker or resolve pending review')
        h=sha(a.artifact)
        if old['state']=='repair' and old['artifact']==h:
            raise ValueError('unchanged work: appeal instead')
        return follow(root,old,'resubmitted','independent',artifact=h,
                      case_file=str(a.artifact.absolute()),basis=a.basis,by=a.by,
                      reviewers=old.get('reviewers',[])+[a.by])
    if a.cmd=='appeal':
        if old['state']=='owner':
            raise ValueError('owner decision needed')
        return follow(root,old,'appeal','independent',basis=a.basis,by=a.by,
                      evidence=sha(a.evidence),reviewers=old.get('reviewers',[])+[a.by])
    # IDs are provenance declarations. The host must enforce identity and access.
    if a.by.casefold() in {
            name.casefold() for name in old.get('reviewers',[])}:
        raise ValueError('use another reviewer')
    manual=old['key'].startswith('work:')
    if manual and sha(old['case_file']) != old['artifact']:
        raise ValueError('artifact changed: review the archived version before reassigning')
    if a.decision=='recheck' and old['event']=='resubmitted':
        raise ValueError('inspect this resubmission before resolving or requesting changes')
    if (old['state']=='owner') != (a.decision=='owner-record'):
        raise ValueError('record actual owner decision separately')
    if a.decision=='owner-record':
        state='recheck'
    elif a.decision=='owner':
        if old.get('hold_kind',old['kind'])=='integrity':
            raise ValueError('technical evidence cannot be waived')
        state='owner'
    elif a.decision=='repair':
        if not a.impact or not a.source:
            raise ValueError('identify the affected goal and its source')
        if old.get('hold_kind',old['kind']) in ('integrity','missing'):
            raise ValueError('recheck evidence before requesting production changes')
        state='repair'
    elif a.decision=='keep':
        visual = old['key'] in ('design:teks_cek','design:hierarki_cek','design:kontras_cek')
        if not (manual or visual) or old.get('hold_kind',old['kind']) in ('integrity','missing','permission'):
            raise ValueError('cannot override evidence or permission')
        state='closed'
    elif a.decision=='resolved':
        if not manual or old['event']!='resubmitted':
            raise ValueError('verify a resubmission or rerun the original checker')
        state='closed'
    else:
        state='recheck'
    return follow(root,old,a.decision,state,basis=a.basis,evidence=sha(a.evidence),by=a.by,
                  source=a.source or old.get('source'),impact=a.impact or old.get('impact'),
                  reviewers=old.get('reviewers',[])+[a.by])


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('queue')
    sub.add_parser('history').add_argument('--key')
    d=sub.add_parser('design')
    d.add_argument('name')
    d.add_argument('file')
    r=sub.add_parser('report')
    r.add_argument('key',type=text)
    r.add_argument('--kind',choices=list(ROUTE),required=True)
    r.add_argument('--reason',type=text,required=True)
    r.add_argument('--author',type=text,required=True)
    r.add_argument('--by',type=text,required=True)
    r.add_argument('--artifact',type=Path,required=True)
    r.add_argument('--report',type=Path)
    r.add_argument('--evidence',type=Path)
    for name in ('snapshot','appeal','submit','decide'):
        cmd=sub.add_parser(name)
        cmd.add_argument('id',type=int)
        if name=='snapshot':
            cmd.add_argument('out',type=Path)
            continue
        cmd.add_argument('--by',required=True,type=text)
        cmd.add_argument('--basis',required=True,type=text)
        cmd.add_argument('--artifact' if name=='submit' else '--evidence',required=True,type=Path)
    cmd.add_argument('--decision',choices=['keep','repair','recheck','resolved','owner','owner-record'],required=True)
    for parser in (cmd,r):
        parser.add_argument('--source',type=text)
        parser.add_argument('--impact',type=text)
    a=p.parse_args()
    try:
        result = run(a)
        if a.cmd != 'design' or result:
            print(json.dumps(result, ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError,sqlite3.Error) as exc:
        p.error(str(exc))


if __name__=='__main__':
    cli()
