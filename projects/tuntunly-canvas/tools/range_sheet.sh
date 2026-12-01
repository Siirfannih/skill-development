#!/bin/bash -l
# Lembar kontak rentang frame (skala 0.25). Pakai: range_sheet.sh <nama> <a-b> [COLS] [STEP]
cd /home/irfan/work/skill-development/projects/tuntunly-canvas/remotion
NAME=$1; RANGE=$2; COLS=${3:-8}; STEP=${4:-2}
B=/tmp/tc_sheet_bundle
[ -n "$REBUNDLE" ] || [ ! -d $B ] && { rm -rf $B; npx remotion bundle src/index.ts --out-dir=$B --quiet >/dev/null 2>&1 || { echo BUNDLE_FAIL; exit 1; }; }
D=out/r8b/$NAME; rm -rf $D; mkdir -p $D
npx remotion render $B TuntunlyCanvasV2 $D --sequence --frames=$RANGE --scale=0.25 --image-format=jpeg --muted --quiet 2>&1 | grep -i error
python3 - "$D" "$RANGE" "$COLS" "$STEP" <<'PY'
import sys,glob,os,re
from PIL import Image, ImageDraw
d,rng,cols,step=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
a=int(rng.split('-')[0])
fs=sorted(glob.glob(d+"/*.jpeg"), key=lambda f:int(re.findall(r'(\d+)',os.path.basename(f))[-1]))
fs=[f for i,f in enumerate(fs) if i%step==0]
W,H=480,270; rows=(len(fs)+cols-1)//cols
out=Image.new("RGB",(W*cols,(H+2)*rows),"white"); dr=ImageDraw.Draw(out)
for i,f in enumerate(fs):
    n=int(re.findall(r'(\d+)',os.path.basename(f))[-1])
    out.paste(Image.open(f).convert("RGB"),((i%cols)*W,(i//cols)*(H+2)))
    dr.rectangle(((i%cols)*W,(i//cols)*(H+2),(i%cols)*W+40,(i//cols)*(H+2)+14),fill="white")
    dr.text(((i%cols)*W+3,(i//cols)*(H+2)+2),str(n),fill=(255,0,0))
out.save(d+".jpg",quality=85); print("sheet",len(fs))
PY
rm -rf $D
