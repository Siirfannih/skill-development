#!/usr/bin/env python3
"""Periksa revisi dari hasil render: kamera maju-mundur, kursor tersendat, bagian lain yang ikut berubah, adegan tanpa SFX, bunyi yang terputus.

  python cek_revisi.py proyek/gerbang.json            (buat contoh: python cek_revisi.py --contoh gerbang.json)
Keluar 0 = boleh dikirim ke tinjauan, 1 = ada yang harus diperbaiki atau diberi alasan, 2 = pemeriksaan tidak bisa jalan.
Temuan bukan larangan: bila disengaja, tulis tujuannya di "alasan" beserta siapa yang memutuskan ("oleh").
"yang_diubah" ditulis SEBELUM revisi. "acuan" = versi terakhir yang diterima.
Lembar 960 px dibuat di folder "lembar"; isi catatan tiap lembar setelah melihatnya. Tanyakan per benda: menempel pada apa,
tersambung ke apa, sedang mengerjakan apa, ke mana perginya saat habis.
Batas: ambang disetel dari satu film; "kursor_hsv" disetel per proyek (tanpa itu kursor dilewati). Lulus = tidak ada kesalahan
yang dikenal, bukan bagus. Bukan pengganti serah_gate.py. Butuh cv2, numpy, ffmpeg."""
import sys,json,os,subprocess,hashlib,cv2,numpy as np
W,H=640,360
DEBUG=bool(os.environ.get('GERBANG_DEBUG'))
CONTOH={"video":"film.mp4","acuan":"versi-sebelumnya.mp4","stem_sfx":"sfx.wav",
 "yang_diubah":[[7.0,10.5]],"kursor_hsv":[[22,190,195],[28,255,250]],"suara_mulai_maks":0.5,"sfx_lembut":[["sfx/napas.wav",33.25]],"sfx_jeda_maks":1.5,"sfx_boleh_hening":[[38.9,42.0]],
 "alasan":[{"jenis":"kamera_berbalik","dari":25.6,"sampai":27.9,"oleh":"pemilik","alasan":"mundur untuk memperlihatkan reaksi tokoh, lalu masuk untuk transisi"}],
 "lembar":"lembar"}
def fr(f):
    c=cv2.VideoCapture(f);fps=c.get(5)
    if not c.isOpened() or fps<=0:raise SystemExit(f"tidak bisa dibuka: {f}")
    i=0
    while True:
        ok,x=c.read()
        if not ok:return
        yield i/fps,x;i+=1
def suara(f,r=16000):
    o=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(r),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(o,np.float32),r
def puncak(f):
    o=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-'],capture_output=True).stdout
    return float(np.abs(np.frombuffer(o,np.float32)).max())
def db(x):return 20*np.log10(np.sqrt((x.astype(float)**2).mean())+1e-9)
def analisis(f,hsv):
    p=None;T=[];Z=[];C=[];K=[];kecil=[]
    for t,x in fr(f):
        sx=x.shape[1]/1920;y=cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA);g=cv2.cvtColor(y,cv2.COLOR_BGR2GRAY);z=np.nan;cut=False
        if p is not None:
            q=cv2.goodFeaturesToTrack(p[0],400,.01,6);M=None
            if q is not None and len(q)>=12:
                n,s,_=cv2.calcOpticalFlowPyrLK(p[0],g,q,None,winSize=(25,25),maxLevel=4);o=s.ravel()==1
                if o.sum()>=12:
                    M,inl=cv2.estimateAffinePartial2D(q[o],n[o],ransacReprojThreshold=3.)
                    if M is not None and inl.mean()<.3:M=None
            if M is not None:z=float(np.log(np.hypot(M[0,0],M[1,0])))*30
            else:cut=bool((np.abs(y.astype(int)-p[1].astype(int)).max(2)>30).mean()>.30)
        k=(np.nan,np.nan)
        if hsv:
            m=cv2.inRange(cv2.cvtColor(y,cv2.COLOR_BGR2HSV),tuple(hsv[0]),tuple(hsv[1]));n,_,st,ce=cv2.connectedComponentsWithStats(m);b=0
            for i in range(1,n):
                bw,bh,ar=st[i][2],st[i][3],st[i][4]
                if not(60<ar<2600 and bw<80 and bh<80 and .3<ar/(bw*bh)<.72):continue
                q=(ce[i][0]*1920/W,ce[i][1]*1920/W);w=ar
                if K and not np.isnan(K[-1][0]):w=ar/(1+np.hypot(q[0]-K[-1][0],q[1]-K[-1][1])/60)
                if w>b:b=w;k=q
        T.append(t);Z.append(z);C.append(cut);K.append(k);kecil.append(cv2.resize(g,(160,90)).astype(np.int16));p=(g,y)
    return np.array(T),np.array(Z),np.array(C),np.array(K),kecil
def berbalik(T,Z,C):
    ok=~np.isnan(Z);v=np.where(C,0,np.interp(T,T[ok],Z[ok]));v=np.convolve(v,np.ones(5)/5,'same');s=[];i=0
    while i<len(v):
        k=1 if v[i]>.22 else -1 if v[i]<-.22 else 0;j=i
        while j<len(v) and (1 if v[j]>.22 else -1 if v[j]<-.22 else 0)==k:j+=1
        if k and abs(v[i:j].sum())/30>.25:s.append((T[i],T[j-1],k))
        i=j
    cut=T[C];return [(a[0],b[1]) for a,b in zip(s,s[1:]) if a[2]!=b[2] and b[0]-a[1]<1 and not((cut>a[1]-.05)&(cut<b[0]+.05)).any()]
def laju(T,K,C):
    d=np.hypot(*np.diff(K,axis=0).T)*30;d[C[1:]|(d>9000)]=np.nan;o=[];i=0
    for q in range(1,len(d)-1):          # satu frame hilang tidak memutus satu perpindahan
        if np.isnan(d[q]) and not C[q+1] and not np.isnan(d[q-1]) and not np.isnan(d[q+1]):d[q]=(d[q-1]+d[q+1])/2
    while i<len(d):
        j=i
        while j<len(d) and not np.isnan(d[j]) and d[j]>250:j+=1
        if j-i>=9:
            e=d[i:j];v=np.convolve(np.pad(e,2,'edge'),np.ones(5)/5,'valid');n=0;hi=v[0];lo=None
            for x in v:
                if lo is None:
                    hi=max(hi,x)
                    if x<.6*hi:n+=1;lo=x
                else:
                    lo=min(lo,x)
                    if x>lo/.6 and x-lo>500:hi=x;lo=None
            if lo is None:n+=1
            getar=float(np.median(np.abs(np.diff(e,2)))/np.median(e))
            if DEBUG:print(f'    laju {T[i]:.2f}-{T[j]:.2f} puncak {n} getar {getar:.2f} median {np.median(e):.0f}')
            if n>1 or getar>(.10 if T[j]-T[i]>=.8 else .35):o.append((T[i],T[j]))
        i=max(j,i+1)
    return o
def ujung(f):
    """Bunyi lembut (napas, kain, angin) harus lahir dan hilang bertahap. Mengembalikan keluhan, atau '' bila halus."""
    x,r=suara(f,48000);h=r//200                       # 5 ms
    if len(x)<h*20:return 'terlalu pendek'
    e=np.array([db(x[i:i+h]) for i in range(0,len(x)-h+1,h)]);e=np.maximum(e-e.max(),-80);k=[]
    if e[:2].max()>-35:k.append(f'awal sudah {e[:2].max():.0f} dB dari puncak')
    z,y=e[-16:-8].mean(),e[-40:-30].mean() if len(e)>60 else 0      # fade sungguhan terus turun; desis rata yang putus tidak
    if e[-2:].max()>-30 or (z>-45 and z>y-6):k.append(f'60 ms sebelum habis masih {z:.0f} dB dan belum menurun')
    return '; '.join(k)
def rentang(T,m,g=.4):
    r=[]
    for t,v in zip(T,m):
        if v:
            if r and t-r[-1][1]<g:r[-1][1]=t
            else:r.append([t,t])
    return [tuple(x) for x in r]
def main():
    if sys.argv[1]=='--contoh':json.dump(CONTOH,open(sys.argv[2],'w'),ensure_ascii=False,indent=1);print('ditulis',sys.argv[2]);return 0
    c=json.load(open(sys.argv[1]));B=os.path.dirname(os.path.abspath(sys.argv[1]));P=lambda x:os.path.join(B,x) if x else None
    f=P(c['video']);hsv=c.get('kursor_hsv');T,Z,C,K,g=analisis(f,hsv);G=[];S=[]
    G+=[('kamera_berbalik',a,b,'maju-mundur tanpa potongan: ke mana kamera sebenarnya mau pergi?') for a,b in berbalik(T,Z,C)]
    if hsv:G+=[('kursor_tersendat',a,b,'cepat, pelan, cepat lagi dalam satu perpindahan') for a,b in laju(T,K,C)]
    x,r=suara(f)
    if not len(x):S.append('VIDEO TANPA SUARA')
    else:
        h=r//20;e=[db(x[i:i+h]) for i in range(0,len(x)-h,h)];m=next((i*.05 for i,v in enumerate(e) if v>-40),99)
        if m>c.get('suara_mulai_maks',.5):S.append(f'suara baru terdengar di {m:.2f} dtk')
        if puncak(f)>=.999:S.append('suara menyentuh batas (pecah)')
    if not c.get('stem_sfx') or not os.path.exists(P(c['stem_sfx'])):S.append('stem SFX tidak ada: jangan kirim tinjauan tanpa SFX')
    else:
        y,r=suara(P(c['stem_sfx']));h=r//20;d=[i*.05 for i in range(len(y)//h) if db(y[i*h:(i+1)*h])>-52]
        if abs(len(y)/r-T[-1])>.3:S.append('panjang stem SFX tidak sama dengan video')
        for a,b in zip([0]+d,d+[T[-1]]):
            if b-a>c.get('sfx_jeda_maks',1.5) and not any(p-.2<=a and b<=q+.6 for p,q in c.get('sfx_boleh_hening',[])):G.append(('sfx_kosong',a,b,'adegan tanpa SFX'))
        n=min(len(x),len(y))
        if n:
            X=np.fft.rfft(np.diff(x[:n]));Y=np.fft.rfft(np.diff(y[:n]));k=(X*np.conj(Y)).real.sum()/((np.abs(X)*np.abs(Y)).sum()+1e-9)
            if k<.05:S.append(f'SFX tidak terdengar di dalam campuran (kemiripan {k:.2f})')
    for q in c.get('sfx_lembut',[]):
        k=ujung(P(q[0]))
        if k:G.append(('sfx_mendadak',q[1],q[1],f'{q[0]}: {k}; beri fade-in 40-80 ms dan fade-out 150-300 ms'))
    if c.get('acuan'):
        g0=[cv2.resize(cv2.cvtColor(cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY),(160,90)).astype(np.int16) for _,q in fr(P(c['acuan']))]
        if len(g0)!=len(g):S.append(f'jumlah frame berubah: {len(g0)} -> {len(g)}')
        n=min(len(g),len(g0));beda=[(np.abs(g[i]-g0[i])>14).mean()>.004 for i in range(n)]
        for a,b in rentang(T[:n],beda):
            if not any(p-.15<=a and b<=q+.15 for p,q in c.get('yang_diubah',[])):G.append(('berubah_diam_diam',a,b,'berbeda dari versi sebelumnya, tetapi tidak ada di "yang_diubah"'))
    # lembar periksa ukuran besar: benda melayang, tangan lepas, dan arti benda hanya bisa dinilai dengan melihat
    L=P(c.get('lembar','lembar'));os.makedirs(L,exist_ok=True);sid=hashlib.md5(open(f,'rb').read()).hexdigest()[:8];tj=os.path.join(L,f'{sid}.json')
    if not os.path.exists(tj):
        buf=[];nm=[];u=0
        for t,q in fr(f):
            if t+1e-6>=u:
                q=cv2.resize(q,(960,540),interpolation=cv2.INTER_AREA);cv2.putText(q,f'{t:.1f}',(8,32),0,1,(0,0,255),2);buf.append(q);u+=.5
                if len(buf)==6:nm.append(buf);buf=[]
        if buf:nm.append(buf+[np.zeros_like(buf[0])]*(6-len(buf)))
        d={}
        for i,b in enumerate(nm):
            n=f'{sid}-{i+1:02d}.jpg';cv2.imwrite(os.path.join(L,n),np.vstack([np.hstack(b[j:j+2]) for j in(0,2,4)]),[1,88]);d[n]=''
        json.dump(d,open(tj,'w'),indent=1)
    td=json.load(open(tj));kosong=[n for n,v in td.items() if len(v.strip())<25];sama=len(set(td.values()))<len(td) and not kosong
    if kosong:S.append(f'{len(kosong)} dari {len(td)} lembar belum dilihat. Buka gambarnya di {L}, isi {os.path.basename(tj)}')
    if sama:S.append('catatan lembar ada yang disalin; tulis apa yang terlihat di tiap lembar')
    al=c.get('alasan',[]);buruk=0;print(f'== {c["video"]} ==')
    for j,a,b,k in sorted(G,key=lambda q:q[1]):
        w=[q for q in al if q['jenis']==j and q['dari']-.3<=a and b<=q['sampai']+.3 and len(q.get('alasan',''))>=15]
        if w:print(f'  boleh  {j} {a:.1f}-{b:.1f}: {w[0]["alasan"]} ({w[0].get("oleh","?")})')
        else:buruk+=1;print(f'  GAGAL  {j} {a:.1f}-{b:.1f}: {k}')
    for s in S:print('  GAGAL ',s)
    if not(buruk or S):
        R=os.path.expanduser('~/.cache/skill-development/lulus');os.makedirs(R,exist_ok=True)
        open(os.path.join(R,hashlib.md5(open(f,'rb').read()).hexdigest()),'w').write(os.path.abspath(f)+'\n')
    print('GERBANG LULUS' if not(buruk or S) else f'GERBANG GAGAL: {buruk+len(S)} hal');return 1 if buruk or S else 0
if __name__=='__main__':
    if len(sys.argv)<2:print(__doc__);sys.exit(2)
    sys.exit(main())
