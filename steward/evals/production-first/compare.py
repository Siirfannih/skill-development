"""Measure documents, not transmitted tokens. Run at repository root with 21d3e641 reachable."""
from pathlib import Path
from subprocess import check_output
import json, re, subprocess,sys
base='21d3e641'
def read(f,old):
    return check_output(['git','show',base+':'+f]).decode() if old else Path(f).read_text()
w='claude/working-with-irfan/SKILL.md'
m='claude/motion-graphic/'
c='claude/cinedance-block-library/'
b=['AGENTS.md',w]
r=[m+'SKILL.md',m+'references/routes/worker.md']
routes={'profile':[w],'video':b+[m+'SKILL.md',m+'references/kontrak-wajib.md'],'static':b+['claude/vibedesign/DESIGN-CORE.md'],'script':b+['claude/script-workshop/SKILL.md'],'cinedance':[c+'SKILL.md'],'worker':r,'pilot':b+['claude/vibedesign/DESIGN-CORE.md',m+'SKILL.md']}
out={}
for k,files in routes.items():
    row=[]
    for old in [True,False]:
        fs=files+(['claude/_bersama/NEGATIF.md'] if old and k=='worker' else [])
        row.append(sum(len(read(f,old)) for f in fs))
    out[k]=row
assert read(c+'SKILL.md',True).split('---\n',2)[2]==read(c+'LIBRARY.md',False)
def blocks(*codes):return check_output([sys.executable,c+'blocks.py',*codes]).decode()
codes=blocks().split()
for code in codes:
    item=blocks(code).strip()
    assert item in read(c+'LIBRARY.md',False) and item.count('#### ')==1
assert len(codes)==len(re.findall('^#### ',read(c+'LIBRARY.md',False),re.M))
assert subprocess.run([sys.executable,c+'blocks.py','NO-SUCH-BLOCK'],capture_output=True).returncode!=0
assert not check_output(['git','diff','--name-only','--diff-filter=D',base,'--','claude/'])
assert not check_output(['git','diff','--name-only',base,'--',m+'cookbook/_vault/'])
print(json.dumps(dict(chars_before_after=out,codes=len(codes),vault='unchanged'),indent=2))
