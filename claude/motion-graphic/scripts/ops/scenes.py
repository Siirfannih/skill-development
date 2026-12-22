"""Local scene versions. Run from a project, never from a skill directory."""
import argparse
from decimal import Decimal
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from cek_handoff import digest, packet, require

MG = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MG.parents[1] / 'tools'))
from qc_recovery import machine
from qc_journal import latest

STORE = Path('manifests')
JOURNAL = Path('qc/.qc-recovery')
PENDING = 'export default function Pending(): never { throw Error("Pending scene") }'


def read(path):
    return json.loads(Path(path).read_text())


def write(path, data):
    with path.open('x') as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


def version(name):
    require(re.fullmatch(r'v[1-9][0-9]*', name), 'version')
    path = STORE / name
    require(not path.is_symlink(), 'version cannot be a symlink')
    return path


def active():
    p = STORE / 'active'
    return p.read_text().strip() if p.exists() else ''


def checksum(p):
    with p.open('rb') as f:
        h = sha256()
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
        return h.hexdigest()


def inventory(folder):
    out = {}
    for p in sorted(folder.rglob('*')):
        require(not p.is_symlink(), 'symlink in snapshot')
        if p.is_file():
            out[str(p.relative_to(folder))] = checksum(p)
    return out


def timeline(m):
    require(all(type(m[k]) is int and m[k] > 0 for k in ('fps','width','height')), 'canvas')
    order = m['order']
    require(order and len(order) == len(m['scenes']) and set(order) == m['scenes'].keys(), 'order')
    t = 0
    for key in order:
        require(re.fullmatch('Scene_[0-9]+', key), 'scene id')
        s = m['scenes'][key]
        n = s['frames']
        require(type(n) is int and n > 0 and s['archetype'].strip(), 'duration/archetype')
        require(type(s.get('safeTail', 0)) is int and 0 <= s.get('safeTail', 0) <= n, 'safe tail')
        require(all(0 <= e['start'] < e['end'] <= n - s.get('safeTail',0)
                    for e in s.get('events', [])), 'protected event')
        require(s.get('enter','cut') in ('cut','flash','grid','whip'), 'transition')
        yield key, t, t+n
        t += n


def revise(base, patch, target):
    m = json.loads(json.dumps(base))
    s = m['scenes'][target]
    tested, changed = set(), set()
    for op in patch:
        field = op['path'].split('/')[-1]
        require(field in ('frames','text') and op['path'] == f'/scenes/{target}/{field}', 'scope')
        value = op['value']
        if op['op'] == 'test':
            require(s[field] == value and field not in changed, 'stale value')
            tested.add(field)
            continue
        require(op['op'] == 'replace' and field in tested and field not in changed, 'untested patch')
        if field == 'frames':
            require(type(value) is int and not m.get('lockedAudio'), 'locked timeline')
            tail = s.get('safeTail',0) + value - s[field]
            require(tail >= 0, 'would cut protected content')
            s['safeTail'] = tail
        else:
            require(isinstance(value,str) and value.strip(), 'empty text')
        s[field] = value
        changed.add(field)
    require(changed, 'empty patch')
    list(timeline(m))
    return m


def prepare(folder, m):
    # The starter remains usable on its own. Pin only the SceneChain dependencies.
    src = folder/'src'
    shutil.copytree(MG/'toolkit/starter/src',src)
    (src/'scenes').mkdir()
    for name in ('SceneChain.tsx','GridFlashReveal.tsx','WhipPanTransition.tsx'):
        copy_primitive(src,'transisi/'+name)
    for name in ('presets.ts','aksen/FlashCut.tsx','inti/DirectionalBlur.tsx','inti/acak.ts','inti/gerak.ts'):
        copy_primitive(src,name)
    shutil.copyfile(MG/'toolkit/gerak/curves.ts',src/'curves.ts')
    shutil.copytree(MG/'adaptor/remotion/manifest',src,dirs_exist_ok=True)
    imports = [f'import {key} from "./scenes/{key}"' for key in m['order']]
    (src/'registry.ts').write_text('\n'.join(imports+['export const registry = {'+', '.join(m['order'])+'}']))
    for key in m['order']:
        (src/'scenes'/f'{key}.tsx').write_text(PENDING)
    (src/'index.ts').write_text('import {registerRoot} from "remotion"\nimport {RootComposition} from "./RootComposition"\nregisterRoot(RootComposition)\n')


def copy_primitive(src,name):
    dest = src/'ae-primitives'/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(MG/'scripts/remotion/ae-primitives'/name,dest)


def check_seal(folder):
    seal = read(folder/'seal.json')
    require(seal['src'] == inventory(folder/'src') and seal['manifest']==checksum(folder/'manifest.json'), 'snapshot changed')
    for path,h in seal['assets'].items():
        require(checksum(Path(path)) == h, 'asset changed: '+path)


def candidate(a):
    folder = version(a.version)
    require(not folder.is_symlink() and not folder.exists() and a.input, 'new version and input required')
    require(a.approval and a.approval.strip(), 'record script/storyboard or revision decision ID')
    basis = active()
    if basis:
        parent = version(basis)
        check_seal(parent)
        old = read(parent/'manifest.json')
        require(a.scene and a.base == basis, 'specify current --base and --scene')
        patch = read(a.input)
        m = revise(old,patch,a.scene)
        queue = [a.scene]
    else:
        require(a.version=='v1','start at v1')
        m = read(a.input)
        list(timeline(m))
        queue = m['order']
    with TemporaryDirectory(dir=STORE) as temp:
        tmp = Path(temp)/'candidate'
        tmp.mkdir()
        if basis:
            shutil.copytree(parent/'src',tmp/'src')
            write(tmp/'patch.json',patch)
        else:
            prepare(tmp,m)
        write(tmp/'manifest.json',m)
        (tmp/'src'/'timeline.ts').write_text('export default '+json.dumps(m, allow_nan=False)+'\n')
        write(tmp/'run.json',dict(base=basis,queue=queue,manifest=digest(m),approval=a.approval,
                                  initial=inventory(tmp/'src'),assets={
            p: checksum(Path(p)) for p in m.get('assets',[])}))
        tmp.rename(folder)
    print('Candidate', folder, digest(m))


def decode_video(path):
    """Check for a timed video stream and decode one frame. This is not editorial review."""
    args = ['ffprobe', '-v', 'error', '-protocol_whitelist', 'file', '-select_streams', 'V:0', '-show_entries',
            'stream=duration', '-of', 'json', str(path)]
    result = subprocess.run(args, check=True, capture_output=True, timeout=20)
    streams = json.loads(result.stdout)['streams']
    if not streams or float(streams[0].get('duration', 0)) <= 0:
        return False
    result = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1',
                             '-filter_threads', '1', '-protocol_whitelist', 'file', '-i', str(path), '-map', '0:V:0',
                             '-frames:v', '1', '-vf', 'scale=1:1', '-pix_fmt', 'rgb24',
                             '-threads', '1', '-f', 'rawvideo', '-'],
                            check=True, capture_output=True, timeout=20)
    return len(result.stdout) == 3


def review(a, expected):
    """Return proof and decision. A disputed or incomplete review leaves the candidate intact."""
    final = a.action == 'publish'
    key = 'scene:' + a.version + ':' + ('final' if final else a.scene)
    field = 'render' if final else 'clip'
    raw = b''
    artifact = digest(expected)

    def reject(kind, reason):
        result = machine(JOURNAL, key, kind, [reason], raw, artifact, passed=False)
        state = result['state']
        print('QC', key, state, result['id'])
        if not final and kind == 'production' and state == 'repair':
            return proof, False
        raise ValueError(f'{key} {state}: {reason}')

    try:
        if not a.input or not Path(a.input).is_file():
            return reject('missing', 'missing review')
        raw = Path(a.input).read_bytes()
        proof = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return reject('missing', 'review unavailable or invalid JSON')
    if not isinstance(proof, dict) or not isinstance(proof.get('file'), str) or not proof['file']:
        return reject('missing', 'missing media path')
    path = Path(proof['file']).absolute()
    try:
        if not path.is_file():
            return reject('missing', 'media unavailable')
        artifact = checksum(path)
    except OSError:
        return reject('missing', 'media unreadable')
    for name, value in {**expected, field:artifact}.items():
        if not proof.get(name):
            return reject('missing', 'missing '+name)
        if proof[name] != value:
            return reject('integrity', 'mismatch in '+name)
    try:
        decoded = decode_video(path)
    except (OSError, subprocess.TimeoutExpired):
        return reject('missing', 'decoder unavailable or timed out')
    except (subprocess.CalledProcessError, KeyError, ValueError):
        decoded = False
    if not decoded:
        return reject('integrity', 'cannot verify timed video and decode sample')
    if type(proof.get('passed')) is not bool:
        return reject('missing', 'passed must be a boolean')
    def text(field):
        value = proof.get(field)
        return value.strip() if isinstance(value, str) else ''
    if proof['passed'] is False:
        if proof.get('kind') == 'production' and text('impact') and text('observed') and text('basis'):
            return reject('production', text('observed')+' / '+text('basis')+' / '+text('impact'))
        return reject('dispute', text('observed') or 'unsubstantiated rejection')
    if not text('observed'):
        return reject('missing', 'missing observation')
    prior = latest(JOURNAL, key)
    if prior and prior['state'] == 'repair' and prior['artifact'] == artifact:
        return reject('dispute', 'unchanged media after requested repair')
    result = machine(JOURNAL, key, 'production', [], raw, artifact, passed=True)
    if result is not None:
        require(result['state'] in ('closed', 'recovered'), key+' unresolved: '+result['state'])
    return proof, True


def execute(a):
    # A failed precondition before review (stale source, missing acceptance)
    # must not consume the ticket or replace a previous approval.
    if a.action not in ('checkpoint','publish'):
        return _execute(a)
    key = 'scene:' + a.version + ':' + ('final' if a.action == 'publish' else str(a.scene))
    prior = latest(JOURNAL, key)
    try:
        return _execute(a)
    except (ValueError, KeyError, OSError, TypeError, AttributeError) as exc:
        if latest(JOURNAL, key) == prior and a.input and Path(a.input).is_file():
            raw = Path(a.input).read_bytes()
            kind = 'missing' if isinstance(exc, FileNotFoundError) or str(exc) in (
                'pending scenes', 'previous checkpoint required') else 'integrity'
            machine(JOURNAL, key, kind, [str(exc)], raw, sha256(raw).hexdigest(), passed=False)
        raise


def _execute(a):
    if a.action == 'create':
        return candidate(a)
    folder = version(a.version)
    m = read(folder/'manifest.json')
    if a.action == 'locate':
        frame = int(a.seconds*m['fps']) if a.seconds >= 0 else -1
        for key,start,end in timeline(m):
            if start <= frame < end:
                print(key,'local frame',frame-start,'range',start,end)
                return
        raise ValueError('outside timeline')
    if a.action == 'restore':
        require(active() and a.base, 'missing active version')
        require(active()==a.base, 'stale active version')
        check_seal(folder)
        return switch(a.version)
    if a.action == 'retire':
        require(not (folder/'seal.json').exists() and a.version != active(), 'cannot retire published version')
        with TemporaryDirectory(dir=STORE) as tmp:
            retired = STORE / ('retired-' + a.version + '-' + Path(tmp).name)
            folder.rename(retired)
            print('Archived unpromoted candidate', retired)
        return
    run = read(folder/'run.json')
    require(not (folder/'seal.json').exists() and active()==run['base'] and digest(m)==run['manifest'], 'sealed/stale')
    if run['base']:
        base = version(run['base'])
        check_seal(base)
        require(revise(read(base/'manifest.json'), read(folder/'patch.json'), run['queue'][0]) == m,
                'patch no longer matches manifest')
    for path,h in run['assets'].items():
        require(checksum(Path(path))==h,'asset changed')
    src = folder/'src'
    expected_files = run['initial'].copy()
    todo = []
    for key in run['queue']:
        done = folder/(key+'.done')
        if not done.exists():
            todo.append(key)
        else:
            record = read(folder/(key+'.sent'))
            require(checksum(Path(record['message'])) == record['source'], 'source changed during production')
            proof = read(done)
            expected_files['scenes/'+key+'.tsx'] = proof['code']
            require(proof['code']==checksum(src/'scenes'/(key+'.tsx')) and
                    proof['clip']==checksum(Path(proof['file'])), 'stale checkpoint')
    for pending in todo:
        accepted = folder/(pending+'.accepted')
        if accepted.exists():
            expected_files['scenes/'+pending+'.tsx'] = read(accepted)
    require(inventory(src)==expected_files,'outside assigned change')
    if a.action=='publish':
        require(not todo, 'pending scenes')
        qc, _ = review(a, {'src': digest(inventory(src))})
        write(folder/'seal.json',dict(src=inventory(src),assets=run['assets'],manifest=checksum(folder/'manifest.json'),qc=qc))
        return switch(a.version)
    if a.action=='status':
        print('pending',todo,'src',digest(inventory(src)))
        return
    require(todo and a.scene == todo[0], 'previous checkpoint required')
    key = a.scene
    scene = src/'scenes'/(key+'.tsx')
    require(not scene.is_symlink() and scene.resolve().parent==folder.resolve()/'src'/'scenes','scope')
    sent = folder/(key+'.sent')
    if a.action in ('preview','dispatch'):
        plan = read(a.input)
        require(set(plan['tasks'])==set(run['queue']) and plan['basis']==run['manifest'], 'wrong assignment')
        elsewhere = [] if a.action == 'preview' else None
        info = packet(Path(a.message).read_bytes().decode(),plan,key,elsewhere=elsewhere)
        if elsewhere:
            print('Other scenes only. Check for shared limits before review.',
                  json.dumps(elsewhere,ensure_ascii=False), file=sys.stderr)
        info['spec'] = m['scenes'][key]
        info['approval'] = run['approval']
        info['code'] = checksum(scene)
        info['project'] = dict(version=a.version, fps=m['fps'], width=m['width'], height=m['height'])
        if run['base']:
            info['patch'] = read(folder/'patch.json')
        h = digest(info)
        if a.action=='preview':
            print(json.dumps(info,ensure_ascii=False),h)
            return
        require(plan['review'][key]==h and plan['approval']==run['approval'], 'review or approval missing')
        write(sent,dict(hash=h,inventory=inventory(src),source=info['source_hash'],
                        message=str(Path(a.message).absolute()), decision=info['head']['decision']))
        print(json.dumps(info,ensure_ascii=False))
        return
    record = read(sent)
    require(checksum(Path(record['message']))==record['source'], 'new user message, stop stale task')
    if a.action=='accept':
        require(record['inventory']==inventory(src), 'unexpected source change')
        p = Path(a.input)
        require(not p.is_symlink() and p.is_file() and p.name==scene.name and p.stat().st_size,'return only assigned file')
        data = p.read_bytes()
        write(folder/(key+'.accepted'),sha256(data).hexdigest())
        scene.write_bytes(data)
        return
    expected = record['inventory'].copy()
    expected['scenes/'+scene.name] = read(folder/(key+'.accepted'))
    require(expected == inventory(src), 'stale result')
    proof, passed = review(a, {'code': checksum(scene), 'packet': record['hash']})
    if passed:
        write(folder/(key+'.done'),proof)
    else:
        # Preserve the failed attempt. Invalidate the ticket before any resubmission.
        history = folder/(key+'.failed.'+str(len(list(folder.glob(key+'.failed.*')))))
        history.mkdir()
        write(history/'review.json',proof)
        shutil.copyfile(scene,history/scene.name)
        # Restore the exact previous source before another attempt.
        if run['base']:
            shutil.copyfile(version(run['base'])/'src'/'scenes'/scene.name,scene)
        else:
            scene.write_text(PENDING)
        sent.rename(history/sent.name)
        (folder/(key+'.accepted')).rename(history/(key+'.accepted'))
        raise ValueError('production repair required: '+key)


def switch(name):
    p = STORE/'.next'
    with p.open('x') as f:
        f.write(name)
    os.replace(p,STORE/'active')
    print('Active',name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices='create locate preview dispatch accept checkpoint status publish restore retire'.split())
    parser.add_argument('version')
    for name in ('input','message','scene','base','approval'):
        parser.add_argument('--'+name)
    parser.add_argument('--seconds',type=Decimal)
    args = parser.parse_args()
    STORE.mkdir(exist_ok=True)
    if STORE.is_symlink():
        parser.error('manifest store cannot be a symlink')
    try:
        with (STORE/'.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            execute(args)
    except (ValueError,KeyError,TypeError,OSError,AttributeError) as e:
        parser.error(str(e))
