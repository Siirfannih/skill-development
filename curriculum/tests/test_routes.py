import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import route


class Curriculum(unittest.TestCase):
    def test_scope_and_transfer(self):
        with tempfile.TemporaryDirectory() as d:
            def call(cmd, stage, *args, model='v1', space='a', agent='editor', ok=True):
                res = subprocess.run([sys.executable, '-B', str(ROOT/'route.py'),cmd,stage,*args,
                                      '--profile',str(Path(d)/'db'),'--scope',space,agent,model],
                                     capture_output=True,text=True)
                self.assertEqual(res.returncode == 0,ok,res.stderr)
                return res.stdout.strip()
            for key, expected in [('one','method'),('two','case')]:
                self.assertEqual(call('record','visual','correction','--evidence',key),expected)
            call('record','visual','correction','--evidence','two',ok=False)
            self.assertEqual(call('show','visual'),route.lesson('visual','case').strip())
            for scope in [dict(model='v2'),dict(space='b'),dict(agent='other')]:
                self.assertEqual(call('show','visual',**scope),route.lesson('visual','guide'))
            self.assertEqual(call('show','narrative'),route.lesson('narrative','guide'))
            self.assertEqual(call('show','visual','--level','skip'),'')
            for key, expected in [('three','guide'),('four','skip')]:
                self.assertEqual(call('record','visual','transfer','--evidence',key),expected)
            self.assertEqual(call('show','visual'),'')
            self.assertEqual(call('show','visual','--level','guide'),route.lesson('visual','guide'))

    def test_selective_read(self):
        original = Path.read_text
        for level,expected in [('skip',[]),('guide',['INDEX.json']),
                               ('method',['INDEX.json','methods/visual.md']),
                               ('case',['INDEX.json','cases/visual.md'])]:
            seen = []
            def trace(path,*args,**kwargs):
                seen.append(path.relative_to(ROOT).as_posix())
                return original(path,*args,**kwargs)
            with patch.object(Path,'read_text',trace):
                route.lesson('visual',level)
            self.assertEqual(seen,expected)

    def test_inventory(self):
        self.assertEqual(route.audit(ROOT.parent),0)
        self.assertEqual(set(route.read('INDEX.json')),set('understanding creative narrative visual storyboard production'.split()))
        for domain,refs in route.read('sources.json').items():
            for item in refs:
                if '/evals/' in item['path']:
                    self.assertEqual(item['use'],'held_out')
            for level in ['guide','method','case']:
                text=route.lesson(domain,level)
                self.assertNotRegex(text.lower(),r'jadisatu|irfan|tuntunly|/evals/')
            self.assertIn('Transfer',route.lesson(domain,'case'))
