"""Exercise the real cross-discipline CLI with isolated, local examples."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO=Path(__file__).resolve().parents[3]
TOOL=REPO/'tools/qc_recovery.py'


class Cases(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        (self.folder/'original').write_text('Tukar buku')
        (self.folder/'corrected').write_text('Tukar buku, Sabtu')
        (self.folder/'review').write_text('reviewer report')

    def cli(self,*args,fail=False):
        r=subprocess.run([sys.executable,str(TOOL),*map(str,args)],cwd=self.folder,text=True,capture_output=True)
        if fail:
            self.assertNotEqual(r.returncode,0)
            return
        self.assertEqual(r.returncode,0,r.stderr)
        return json.loads(r.stdout)

    def report(self,kind,*args):
        return self.cli('report','copy','--kind',kind,'--reason','complaint',
                        '--by','reviewer','--author','author','--artifact','original','--report','review',*args)

    def decide(self,event,decision,*args,by='peer',fail=False):
        return self.cli('decide',event['id'],'--decision',decision,'--basis','actual inspection',
                        '--by',by,'--evidence','review',*args,fail=fail)

    def test_unsubstantiated_rejection_does_not_revise(self):
        e=self.report('production')
        self.assertEqual(e['state'],'independent')
        self.assertNotIn('reasons',self.cli('queue')[0])
        self.decide(e,'keep',by='reviewer',fail=True)
        self.decide(e,'repair',fail=True)
        self.assertEqual(self.decide(e,'keep')['state'],'closed')
        self.decide(e,'repair',fail=True)
        self.assertFalse(self.cli('queue'))
        self.cli('snapshot',e['id'],'archive')
        self.assertEqual((self.folder/'archive').read_bytes(),(self.folder/'review').read_bytes())
        self.cli('snapshot',e['id'],'original',fail=True)
        self.assertEqual((self.folder/'original').read_text(),'Tukar buku')

    def test_repair_new_artifact_and_peer(self):
        e=self.report('production','--source','brief','--impact','missing time','--evidence','original')
        self.assertEqual(e['state'],'repair')
        self.cli('submit',e['id'],'--by','author','--artifact','original','--basis','unchanged',fail=True)
        new=self.cli('submit',e['id'],'--by','author','--artifact','corrected','--basis','restored date')
        self.decide(new,'resolved',by='author',fail=True)
        self.assertEqual(self.decide(new,'resolved')['state'],'closed')

    def test_indicator_appeal_and_integrity(self):
        e=self.report('indicator')
        self.assertFalse(self.cli('queue'))
        appeal=self.cli('appeal',e['id'],'--by','author','--basis','brief permits silence','--evidence','original')
        self.assertEqual(self.decide(appeal,'keep')['state'],'closed')
        e=self.report('integrity')
        self.assertEqual(e['state'],'independent')
        for d in ['keep','owner','resolved']:
            self.decide(e,d,fail=True)
        self.assertEqual(self.decide(e,'recheck')['state'],'recheck')

    def test_ambiguity_requires_owner_input(self):
        e=self.report('preference')
        self.assertEqual(e['state'],'owner')
        self.decide(e,'keep',fail=True)
        self.assertEqual(self.decide(e,'owner-record')['state'],'recheck')

    def test_reviewer_can_release_for_actual_production_repair(self):
        sys.path.insert(0,str(REPO/'tools'))
        from qc_recovery import machine
        root=self.folder/'qc/.qc-recovery'
        e=machine(root,'scene:v1:Scene_01','dispute',['unclear'],b'{}','clip')
        self.decide(e,'repair','--source','brief','--impact','date not visible')
        first=machine(root,e['key'],'production',['date hidden'],b'{}','clip')
        self.assertEqual(first['state'],'repair')
        second=machine(root,e['key'],'production',['date hidden'],b'{}','clip2')
        self.assertEqual(second['state'],'independent')

    def test_stale_case(self):
        e=self.report('dispute')
        (self.folder/'original').write_text('other')
        self.decide(e,'keep',fail=True)

    @unittest.skipUnless(shutil.which('node'),'Node required')
    def test_real_jury_to_journal(self):
        lib=REPO/'claude/vibedesign/juri/lib.js'
        def send(data,ok,rc):
            js='require(process.argv[1]).report(process.argv[2],"teks_cek",JSON.parse(process.argv[3]),process.argv[4]=="true")'
            r=subprocess.run(['node','-e',js,str(lib),str(self.folder),json.dumps(data),json.dumps(ok)],
                             capture_output=True,text=True)
            self.assertEqual(r.returncode,rc,r.stderr)
            return self.cli('history')[-1]
        e=send({'slide':{'1':{'kecil':[{'px':20}]}}},True,0)
        self.assertEqual(e['state'],'advisory')
        e=send({'slide':{'1':{'terpotong':['judul']}}},False,1)
        self.assertEqual(e['state'],'independent')
        e=send({'slide':{}},True,0)
        self.assertEqual(e['state'],'independent')
        self.decide(e,'recheck')
        self.assertEqual(send({'slide':{}},True,0)['state'],'closed')
        self.assertEqual(send({'errorsHalaman':['missing font']},True,2)['state'],'verify')
