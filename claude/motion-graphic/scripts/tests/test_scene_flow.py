"""Small disk-only integration checks. No renderer, network or models."""
import argparse
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ops'))
import scenes as flow
from cek_handoff import packet, digest, sha256
from paket_konteks import kutip


class SceneFlow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir,os.getcwd())
        os.chdir(temp.name)
        flow.STORE.mkdir()
        self.ids = ['Scene_01','Scene_02','Scene_03']
        self.m = dict(fps=30,width=1080,height=1920,order=self.ids,scenes={
            k:dict(frames=f,archetype='demo',text='Stok tersdia',safeTail=60 if f==150 else 0)
            for k,f in zip(self.ids,[60,150,90])})
        self.msg = 'Jaga UI. Potong 2 detik.'
        self.plan = dict(source_hash=sha256(self.msg.encode()).hexdigest(),shared='global',
                         tasks={k:dict(context='local',strategy='shorten',preserve='click',expected='demo',
                                       risk='cut',decision='D1') for k in self.ids},
                         review={},approval='D1',basis=digest(self.m))
        Path('source').write_text(self.msg)
        self.v = 'v1'

    def run_action(self,action,data=None,key=None,**kw):
        path = 'input'
        if isinstance(data,Path):
            path=str(data)
        elif data is not None:
            Path(path).write_text(flow.json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            flow.execute(argparse.Namespace(action=action,version=self.v,input=path,approval="D1",
                         scene=key,message='source',**kw))
        return output.getvalue()

    def test_global(self):
        Path('excerpt').write_text('GLOBAL_A\n## Rules\nGLOBAL_B\n## 1-2\nSkip\n### Child\nSkip\n## 10-20\nLOCAL')
        self.assertEqual(kutip('excerpt',11,15),'GLOBAL_A\n## Rules\nGLOBAL_B\n## 10-20\nLOCAL')
        self.assertEqual(packet(self.msg,self.plan,self.ids[0])['original'][0]['text'],self.msg)
        self.plan['spans']=[{'end':4,'to':'*'}]
        with self.assertRaises(ValueError):
            packet(self.msg,self.plan,self.ids[0])

    def test_keep_owner_limits(self):
        first = 'Ganti judul jadi merah. '
        msg = first + 'Jangan ubah harga.'
        plan = dict(self.plan,source_hash=sha256(msg.encode()).hexdigest())
        self.assertEqual(packet(msg,plan,self.ids[0])['original'][0]['text'],msg)
        plan['spans'] = [dict(end=len(first),to='*'),dict(end=len(msg),to=[],exclude_reason='x')]
        with self.assertRaisesRegex(ValueError,'unassigned source'):
            packet(msg,plan,self.ids[0])
        plan['spans'][1]['to'] = [self.ids[1]]
        other = []
        packet(msg,plan,self.ids[0],elsewhere=other)
        self.assertEqual(other[0]['text'],'Jangan ubah harga.')
        self.assertEqual(other[0]['to'],[self.ids[1]])

    def test_preview_reveals_nonlocal_text_before_dispatch(self):
        self.run_action('create',self.m)
        key = self.ids[0]
        self.plan['spans'] = [dict(end=8,to='*'),dict(end=len(self.msg),to=self.ids[1:])]
        with contextlib.redirect_stderr(io.StringIO()) as notice:
            preview = self.run_action('preview',self.plan,key)
        self.assertIn('Potong 2 detik.', notice.getvalue())
        self.plan['review'][key] = preview.split()[-1]
        self.plan['spans'][1]['to'] = '*'
        with self.assertRaisesRegex(ValueError,'review'):
            self.run_action('dispatch',self.plan,key)

    def test_scope(self):
        for path,value in [('/scenes/Scene_01/frames',15),('/scenes/Scene_02/frames',30)]:
            with self.assertRaises(ValueError):
                flow.revise(self.m,[dict(op='test',path=path,value=150),dict(op='replace',path=path,value=value)],'Scene_02')

    def complete(self,key,passed=True):
        v=flow.version(self.v)
        h=self.run_action('preview',self.plan,key).split()[-1]
        self.plan['review'][key]=h
        self.run_action('dispatch',self.plan,key)
        with self.assertRaises(FileExistsError):
            self.run_action('dispatch',self.plan,key)
        p=Path(key+'.tsx')
        p.write_text('export default function Demo(){return null}')
        self.run_action('accept',p,key)
        proof=dict(file='source',clip=flow.checksum(Path('source')),observed='fixture',
                   code=flow.checksum(p),packet=h,passed=passed)
        self.run_action('checkpoint',proof,key)

    def publish(self,base):
        folder=flow.version(self.v)
        self.run_action('publish',dict(file='source',render=flow.checksum(Path('source')),
                        passed=True,src=digest(flow.inventory(folder/'src'))),base=base)

    def test_versions(self):
        self.run_action('create',self.m)
        with self.assertRaises(ValueError):
            self.run_action('preview',self.plan,self.ids[1])
        self.complete(self.ids[0],False)
        for key in self.ids:
            self.complete(key)
        self.publish('')
        self.v='v2'
        path='/scenes/Scene_02/frames'
        patch=[dict(op='test',path=path,value=150),dict(op='replace',path=path,value=90)]
        self.run_action('create',patch,self.ids[1],base='v1')
        m=flow.read(flow.version('v2')/'manifest.json')
        self.assertEqual(list(flow.timeline(m))[-1],('Scene_03',150,240))
        self.plan.update(basis=digest(m),tasks={'Scene_02':self.plan['tasks']['Scene_02']})
        self.complete('Scene_02')
        self.publish('v1')
        self.v='v1'
        self.run_action('restore',base='v2')
        self.assertEqual(flow.active(),'v1')
        self.assertTrue(flow.version('v2').exists())
