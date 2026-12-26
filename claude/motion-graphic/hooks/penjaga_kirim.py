#!/usr/bin/env python3
"""Hook PreToolUse (Bash), OPSIONAL dan tidak terpasang otomatis: menahan `rclone copy/move/sync` MP4 yang belum lulus scripts/gerbang/cek_revisi.py.
Pasang lewat pemilik di settings.json: hooks.PreToolUse, matcher "Bash", command "python3 <path>/hooks/penjaga_kirim.py".
Hanya berlaku untuk proyek yang punya gerbang.json di folder video atau dua tingkat di atasnya; proyek lain tidak tersentuh.
Ini pengingat supaya langkah periksa tidak terlewat, bukan batas keamanan: skrip lain yang memanggil rclone tidak terlihat dari sini."""
import glob,hashlib,json,os,re,shlex,sys
SUB={'copy','copyto','move','moveto','sync'};LULUS=os.path.expanduser('~/.cache/skill-development/lulus')
G=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scripts/gerbang/cek_revisi.py')
def tahan(m):print(f'DITAHAN: {m}',file=sys.stderr);sys.exit(2)
def dijaga(q):
    for _ in range(3):
        if os.path.exists(os.path.join(q,'gerbang.json')):return True
        q=os.path.dirname(q)
    return False
def periksa(p):
    if dijaga(os.path.dirname(p)):
        with open(p,'rb') as f:h=hashlib.md5(f.read()).hexdigest()
        if not os.path.exists(os.path.join(LULUS,h)):tahan(f'{p} belum lulus. Jalankan: python {G} <gerbang.json>, perbaiki atau beri alasan, lalu kirim lagi.')
def main():
    try:d=json.load(sys.stdin)
    except ValueError:return              # tanpa masukan yang terbaca, jangan mematikan semua perintah Bash
    c=(d.get('tool_input') or {}).get('command','').replace('\\\n',' ');cwd=d.get('cwd') or os.getcwd()
    if 'rclone' not in c:return
    if re.search(r'\brclone\b[^;&|\n]*\b(copy|copyto|move|moveto|sync)\b[^;&|\n]*(\$\(|`)',c) and dijaga(cwd):tahan('jalur dari $(...) tidak bisa dipastikan; tulis jalurnya langsung.')
    try:
        lx=shlex.shlex(c.replace('\n',' ; '),posix=True,punctuation_chars=';&|()');lx.whitespace_split=True;lx.commenters='';tok=list(lx)
    except ValueError:
        if dijaga(cwd):tahan('perintah rclone tidak bisa dibaca; tulis ulang dengan jalur biasa.')
        return
    bag=[[]]
    for t in tok:
        if t and set(t)<=set(';&|()'):bag.append([])
        else:bag[-1].append(t)
    var={}
    for b in bag:
        for t in b:                       # D=/folder lalu "$D/film.mp4"
            m=re.fullmatch(r'(\w+)=(.*)',t)
            if not m:break
            var[m[1]]=m[2]
        isi=lambda t:os.path.expanduser(os.path.expandvars(re.sub(r'\$\{?(\w+)\}?',lambda m:var.get(m[1],m[0]),t)))
        if b[:1]==['cd'] and len(b)>1:cwd=os.path.join(cwd,isi(b[1]))
        i=next((i for i,t in enumerate(b) if os.path.basename(t)=='rclone'),None)
        k=None if i is None else next((j for j in range(i+1,len(b)) if b[j] in SUB),None)
        if k is None:continue
        for t in [t for t in b[k+1:] if not t.startswith('-')][:-1]:      # yang terakhir = tujuan
            t=isi(t)
            if re.match(r'[\w .-]+:',t):continue                          # sumber di Drive: unduhan
            if re.search(r'[$`]',t):
                if dijaga(cwd):tahan(f'jalur {t} tidak bisa dipastikan; tulis jalurnya langsung.')
                continue
            for p in glob.glob(os.path.join(cwd,t)) or [os.path.join(cwd,t)]:
                p=os.path.abspath(p)
                if os.path.isdir(p):
                    for a,_,f in os.walk(p):
                        for n in f:
                            if n.lower().endswith('.mp4'):periksa(os.path.join(a,n))
                elif p.lower().endswith('.mp4') and os.path.exists(p):periksa(p)
main()
