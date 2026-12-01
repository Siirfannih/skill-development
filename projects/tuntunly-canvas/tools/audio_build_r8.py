"""Tuntunly Canvas R8 · audio build: cue sheet dari event visual terkunci -> stem SFX, stem musik, stem VO, mix.
Aturan: audio.md E23-E25a, guide/sfx/FAMILI.md. VO tidak diproses (gain saja). SFX relatif ke VO.
Pakai: mg-venv/bin/python tools/audio_build_r8.py audio/mix_plan.json
mix_plan.json: {"pool": "audio/sfx/SFX_POOL.json", "roles": {peran: file}, "music": [{"from":s,"to":s,"file":p,"offset":s,"db":x}], "bed": file}
"""
import json, sys, os, numpy as np, soundfile as sf, pyloudnorm as pyln, librosa

SR = 48000; FPS = 30
PROJ = "/home/irfan/work/skill-development/projects/tuntunly-canvas"
TOTAL_F = 2106; TOTAL = TOTAL_F / FPS; N = int(TOTAL * SR)
VO_FILE = f"{PROJ}/vo/tuntunly_canvas_vo_megan_v5.mp3"; VO_START = 45 / FPS
WORDS = json.load(open(f"{PROJ}/vo/words_v5.json"))["words"]
plan = json.load(open(sys.argv[1]))
OUT = f"{PROJ}/audio/render"; os.makedirs(OUT, exist_ok=True)
meter = pyln.Meter(SR)

def load(p):
    y, sr = librosa.load(p, sr=SR, mono=False)
    if y.ndim == 1: y = np.stack([y, y]) * 0.70710678  # mono -> stereo equal-power (sama dengan ffmpeg -ac 2 / voice_level.py)
    return y[:2]
def lufs(y):
    try:
        v = meter.integrated_loudness(y.T)
        if np.isfinite(v): return v
    except Exception: pass
    rms = np.sqrt(np.mean(y ** 2) + 1e-12); return 20 * np.log10(rms) - 0.7
def db(x): return 10 ** (x / 20)
import scipy.signal as ss
def peq(y, f0, gdb, q=1.0):
    A = 10 ** (gdb / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return ss.lfilter(b, a, y, axis=1)

# ---------- VO (utuh, gain saja)
vo = load(VO_FILE); VO_L = lufs(vo); VO_PK = 20 * np.log10(np.abs(vo).max() + 1e-12)
# puncak cue relatif ke puncak VO per pilar: bunyi pendek tidak boleh lebih tajam dari suara (LUFS saja menaikkan transien)
PK_REL = {'tick': -6.0, 'taktil': -8.0, 'transisi': -6.0, 'aksen': -3.0}
stem_vo = np.zeros((2, N)); a = int(VO_START * SR); stem_vo[:, a:a + vo.shape[1]] = vo[:, : N - a]

# ---------- cue sheet (frame global, terkunci ke render R8)
# (frame, peran, pilar, gain dB relatif VO, align, alasan)
C = []
def cue(f, peran, pilar, g, align, alasan): C.append(dict(f=f, peran=peran, pilar=pilar, g=g, align=align, alasan=alasan))
# transisi kamera (puncak di kecepatan tertinggi)
cue(74, 'whip', 'transisi', -7, 'peak', 'V01 slide cepat ke V02')
cue(108, 'mask', 'transisi', -9, 'peak', 'titik messy. membuka jendela sketsa (X02)')
cue(197, 'push', 'transisi', -7, 'peak', 'zoom-through kursor prompt ke dunia gelap')
cue(231, 'seam', 'transisi', -7, 'peak', 'seam vertikal gelap ke papan alat')
cue(294, 'pan', 'transisi', -8, 'peak', 'pan lateral ke kanvas gelap F06a')
cue(413, 'whip', 'transisi', -7, 'peak', 'whip tumpukan kartu ke chat AI')
cue(786, 'push', 'transisi', -7, 'peak', 'push-through UI V07 ke papan V08')
cue(1259, 'whip', 'transisi', -8, 'peak', 'whip ke kertas teks harga')
cue(1368, 'push', 'transisi', -8, 'peak', 'push-through ke tab Storyboard')
cue(1545, 'whip', 'transisi', -7, 'peak', 'whip V08 ke V09')
cue(1774, 'push', 'transisi', -7, 'peak', 'zoom ke kartu render = match cut V10')
# aksen
cue(516, 'riser', 'aksen', -6, 'peak', 'menuju vonis Result/AI slop')
cue(532, 'slam', 'aksen', -5, 'onset', 'kata AI slop menghantam')
cue(566, 'hard-cut', 'aksen', -5, 'onset', 'potong keras ke "Your tools" (glitch)')
cue(633, 'flash-riser', 'aksen', -10, 'peak', 'kilat bintang ke dunia Tuntunly')
cue(1897, 'logo', 'aksen', -2, 'onset', 'lockup Tuntunly mendarat')
# taktil
for f in (306, 316, 328, 340): cue(f, 'card-drop', 'taktil', -14, 'onset', 'kartu kerja jatuh ke kanvas')
cue(357, 'card-pile', 'taktil', -12, 'onset', 'kartu dilempar menumpuk (satu cue panjang)')
# tick KT (accent-only) dan UI
for f in (100, 207, 250, 372, 613, 1589, 1633, 1801, 1821, 1856, 1870): cue(f, 'kt-tick', 'tick', -12, 'onset', 'kata penekanan mendarat')
for f in (418, 431, 985, 1213, 1996): cue(f, 'ui-pop', 'tick', -15, 'onset', 'kartu/pesan UI muncul')
for f in (458, 1075, 1106, 1137, 1207, 1515, 1723, 2033): cue(f, 'ui-click', 'tick', -9, 'onset', 'kursor klik tombol')
for f in (1185, 1475, 1754): cue(f, 'ui-success', 'tick', -13, 'onset', 'status berhasil (3 connected / PASS / Ready)')
cue(384, 'snap', 'taktil', -14, 'onset', 'konektor putus')
# V07 (global = 639 + lokal): ketikan selesai, klik pil, klik + Add a note
cue(666, 'kt-tick', 'tick', -17, 'onset', 'judul Meet Tuntunly Canvas selesai diketik')
cue(679, 'ui-click', 'tick', -9, 'onset', 'kursor klik pil hey, let\'s build')
cue(745, 'ui-click', 'tick', -9, 'onset', 'kursor klik + Add a note')
# V08 (global = 789 + lokal): kabel menyambung node, checklist aturan desain, popover taste gates
for f in (863, 901): cue(f, 'check', 'tick', -16, 'onset', 'kabel menyambung ke node berikut')
cue(948, 'ui-success', 'tick', -13, 'onset', 'render 100 % selesai')
for f in (1384, 1393, 1402, 1411, 1435, 1444, 1453, 1465): cue(f, 'check', 'tick', -18, 'onset', 'butir aturan/taste gate tercentang')
cue(1423, 'ui-pop', 'tick', -15, 'onset', 'popover Taste gates terbuka')

speech = np.zeros(N, bool)
for w in WORDS:
    ws = int((VO_START + w["start"]) * SR); we = int((VO_START + w["end"]) * SR); speech[ws:we] = True
SPEECH_DUCK = plan.get("sfx_speech_db", -4.0)
roles = plan["roles"]
def onset_of(y):
    m = np.abs(y).max(axis=0); pk = m.max(); idx = np.argmax(m > pk * db(-30)); return idx
def peak_of(y):
    m = np.abs(y).mean(axis=0); w = int(0.02 * SR); e = np.convolve(m, np.ones(w) / w, 'same'); return int(np.argmax(e))
stem_sfx = np.zeros((2, N)); used = {}; rot = {}
placed = []
POOL = json.load(open(f"{PROJ}/audio/sfx/SFX_POOL.json"))
DENGAR = {os.path.join(PROJ, "audio", x["file"]): x.get("earshot_label", "") for v in POOL.values() if isinstance(v, list) for x in v}
for c in sorted(C, key=lambda c: c['f']):
    files = roles[c['peran']]; files = files if isinstance(files, list) else [files]
    k = rot.get(c['peran'], 0); rot[c['peran']] = k + 1; fp = files[k % len(files)]
    y = used.get(fp)
    if y is None: y = load(fp); used[fp] = y
    rate = 1.0 if len(files) > 1 or c['pilar'] != 'tick' else [1.0, 0.97, 1.03][k % 3]
    yy = librosa.resample(y, orig_sr=SR, target_sr=int(SR / rate)) if rate != 1.0 else y
    L = lufs(yy); gain = db(VO_L + c['g'] - L)
    pk_cap = db(VO_PK + PK_REL[c['pilar']]) / (np.abs(yy).max() + 1e-12)
    gain = min(gain, pk_cap)
    off = peak_of(yy) if c['align'] == 'peak' else onset_of(yy)
    t = c['f'] / FPS; s = int(t * SR) - off
    seg = yy * gain
    if c['pilar'] != 'aksen' and speech[max(0, int(t * SR)):int(t * SR) + int(0.25 * SR)].any(): seg = seg * db(SPEECH_DUCK)
    if s < 0: seg = seg[:, -s:]; s = 0
    e = min(N, s + seg.shape[1]); seg = seg[:, : e - s]
    fo = min(seg.shape[1], int(0.01 * SR)); seg[:, -fo:] *= np.linspace(1, 0, fo)  # ekor bersih
    stem_sfx[:, s:e] += seg
    placed.append(dict(t=round(t, 3), frame=c['f'], peran=c['peran'], pilar=c['pilar'], file=os.path.relpath(fp, PROJ), db_rel_vo=c['g'], rate=rate, alasan=c['alasan'], dengar=DENGAR.get(fp, "")))

# bed ruang: loop konstan ±-36 LUFS dari frame 0
if plan.get("bed"):
    b = load(plan["bed"]); reps = int(np.ceil(N / b.shape[1])) + 1
    bb = np.concatenate([b] * reps, axis=1)[:, :N]
    bb *= db(-36 - lufs(bb)); fi = int(0.05 * SR); bb[:, :fi] *= np.linspace(0, 1, fi)
    stem_sfx += bb
    placed.append(dict(t=0.0, frame=0, peran='bed', pilar='bed', dur=round(TOTAL, 2), file=os.path.relpath(plan["bed"], PROJ), db_rel_vo=round(-36 - VO_L, 1), alasan='bed ruang konstan, tidak ada hening digital', dengar=DENGAR.get(plan["bed"], "")))

# ---------- musik per babak + duck automation (turun saat bicara, naik di jeda >= 0,3 dtk, ramp >= 250 ms)
stem_mu = np.zeros((2, N))
for i, m in enumerate(plan.get("music", [])):
    y = load(m["file"]); o = int(m.get("offset", 0) * SR)
    for f0, gdb, q in m.get("eq", [[2500, -3.0, 0.9]]): y = peq(y, f0, gdb, q)
    a = int(m["from"] * SR); b = min(N, int(m["to"] * SR)); xf = int(0.3 * SR)
    a0 = max(0, a - (xf if i else 0)); seg = y[:, o: o + (b - a0) + xf]
    seg = seg[:, : min(seg.shape[1], N - a0)]
    seg = seg * db(VO_L + m.get("db", -12) - lufs(seg))
    if i: seg[:, :xf] *= np.sqrt(np.linspace(0, 1, xf))
    if b < N and seg.shape[1] > b - a0: seg[:, b - a0:] *= np.sqrt(np.linspace(1, 0, seg.shape[1] - (b - a0)))
    stem_mu[:, a0: a0 + seg.shape[1]] += seg
# isi jeda < 0,3 dtk (musik tidak naik-turun di jeda pendek)
idx = np.flatnonzero(np.diff(speech.astype(int)))
gap_ok = speech.copy(); i = 0
on = np.flatnonzero(speech)
if on.size:
    st = on[0]
    seg_starts = np.flatnonzero(np.diff(np.r_[0, speech.astype(int)]) == 1)
    seg_ends = np.flatnonzero(np.diff(np.r_[speech.astype(int), 0]) == -1)
    for e0, s1 in zip(seg_ends[:-1], seg_starts[1:]):
        if (s1 - e0) / SR < 0.3: gap_ok[e0:s1] = True
duck_db = plan.get("duck_db", -3.0)
target = np.where(gap_ok, duck_db, 0.0)
r = int(0.25 * SR); kern = np.ones(r) / r
env = np.convolve(target, kern, 'same')
stem_mu *= db(env)

# ---------- mix + level akhir (linear, VO tidak di-limit)
mix = stem_vo + stem_sfx + stem_mu
# gain akhir linear dipilih dari suara: VO ke plan["vo_lufs"] (bawaan -15,5; E23: tanpa kompresi/limiter pada suara)
g = 1.0 if plan.get("vo_lufs") is None else db(plan["vo_lufs"] - VO_L)  # bawaan unity: suara asli tidak pernah diturunkan (voice_level.py)
pk = np.abs(mix * g).max()
if 20 * np.log10(pk + 1e-12) > -1.5: print(f"CATATAN: puncak mix {20*np.log10(pk):.1f} dBFS > -1,5; turunkan cue yang tajam")
for name, st in (("stem_vo", stem_vo), ("stem_sfx", stem_sfx), ("stem_music", stem_mu), ("mix", mix)):
    sf.write(f"{OUT}/{name}.wav", (st * g).T.astype(np.float32), SR, subtype='FLOAT')
json.dump({"fps": FPS, "vo_lufs": round(VO_L, 2), "cues": placed}, open(f"{OUT}/cues.json", "w"), indent=1)
print(f"VO {VO_L:.1f} LUFS · mix -> {lufs(mix * g):.1f} LUFS · peak {20*np.log10(np.abs(mix*g).max()):.1f} dBFS · cues {len(placed)}")
