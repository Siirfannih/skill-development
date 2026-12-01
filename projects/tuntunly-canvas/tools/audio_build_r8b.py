"""Tuntunly Canvas R8b · audio build. Koreksi Irfan 30 Nov: satu SFX untuk satu objek/visual, kata per kata berbunyi,
kemunculan/penulisan teks dan geser berbunyi, sumber pertama ~/sfx/SFXIrfan (nama file = fungsinya, guide/sfx/SFXIRFAN.md).
VO utuh (gain 0), mulai global f24. Pakai: mg-venv/bin/python tools/audio_build_r8b.py audio/mix_plan_r8b.json"""
import json, sys, os, numpy as np, soundfile as sf, pyloudnorm as pyln, librosa, scipy.signal as ss

SR = 48000; FPS = 30
PROJ = "/home/irfan/work/skill-development/projects/tuntunly-canvas"
TOTAL_F = 2085; TOTAL = TOTAL_F / FPS; N = int(TOTAL * SR)
VO_FILE = f"{PROJ}/vo/tuntunly_canvas_vo_megan_v5.mp3"; VO_START = 24 / FPS
WORDS = json.load(open(f"{PROJ}/vo/words_v5.json"))["words"]
plan = json.load(open(sys.argv[1]))
OUT = f"{PROJ}/audio/render"; os.makedirs(OUT, exist_ok=True)
meter = pyln.Meter(SR)
X = f"{PROJ}/audio/sfx_irfan/"

def load(p, start=0.0, dur=None):
    y, _ = librosa.load(p, sr=SR, mono=False, offset=start, duration=dur)
    if y.ndim == 1: y = np.stack([y, y]) * 0.70710678  # mono -> stereo equal-power
    y = y[:2].copy()
    if dur:  # potongan: ekor kosinus 12 ms supaya tidak klik
        f = min(y.shape[1], int(0.012 * SR)); y[:, -f:] *= np.cos(np.linspace(0, np.pi / 2, f))
    return y
def lufs(y):
    try:
        v = meter.integrated_loudness(y.T)
        if np.isfinite(v): return v
    except Exception: pass
    return 20 * np.log10(np.sqrt(np.mean(y ** 2) + 1e-12)) - 0.7
def db(x): return 10 ** (x / 20)
def peq(y, f0, gdb, q=1.0):
    A = 10 ** (gdb / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return ss.lfilter(b, a, y, axis=1)

vo = load(VO_FILE); VO_L = lufs(vo); VO_PK = 20 * np.log10(np.abs(vo).max() + 1e-12)
stem_vo = np.zeros((2, N)); a0 = int(VO_START * SR); stem_vo[:, a0:a0 + vo.shape[1]] = vo[:, : N - a0]
speech = np.zeros(N, bool)
for w in WORDS:
    s_ = int((VO_START + w["start"]) * SR); e_ = int((VO_START + w["end"]) * SR); speech[s_:e_] = True

# ---------- PERAN -> file SFXIrfan (start/dur dalam detik untuk file berisi banyak bunyi)
R = {
  'pembuka':    (X + 'pembuka.mp3', 0.0, 2.2),       # tekstur pembuka sebelum VO
  'kata-pertama': (X + 'katapertama.mp3', 0, None),  # kata pertama teks muncul
  'kata':       (X + 'kinetic.mp3', 0, 0.35),        # tiap kata kinetik muncul/berganti
  'woosh':      (X + 'woosh.mp3', 0.0, 1.15),        # gerak kamera / slide / whip (satu lintasan)
  'ting':       (X + 'laser.mp3', 0, None),          # transisi halus / ting penutup
  'cut-kontras': (X + 'cutcontras.mp3', 0, None),    # potong terang <-> gelap
  'cut':        (X + 'cut.mp3', 0, None),            # potong tegas
  'ketik':      (X + 'typing.mp3', 0.4, 0.9),        # teks diketik
  'pop':        (X + 'popup.mp3', 0, None),          # kartu/objek muncul
  'klik':       (X + 'enter.mp3', 0, None),          # klik tombol penting
  'konfirmasi': (X + 'confirm.mp3', 0, None),        # konfirmasi UI (Connected, centang)
  'ai-balas':   (X + 'respon_ai.mp3', 0, 1.2),       # respons AI muncul
  'ai-sukses':  (X + 'popup_ai.mp3', 0, None),       # popup AI / sukses
  'pesan':      (X + 'message.mp3', 0, None),        # pesan/toast masuk
  'notif':      (X + 'notif.mp3', 0, None),          # notifikasi
  'menu':       (X + 'menuopen.mp3', 0, None),       # drawer/menu terbuka
  'label':      (X + 'glasspop.mp3', 0, None),       # label/klaim muncul
  'kertas':     (X + 'documenter.mp3', 2.95, 0.6),   # kartu kertas mendarat
  'rentetan':   (X + 'pergantianfoto.mp3', 0.0, 2.6),# rentetan kartu/logo (satu potongan panjang)
  'centang':    (X + 'pergantianfoto.mp3', 1.2, 0.35),# satu klik pena untuk centang
  'kurva':      (X + 'scanning.mp3', 0.0, 0.8),      # garis/kabel/kurva bergerak
  'riser':      (X + 'riser.mp3', 0, None),          # menuju jawaban/kilat
  'slam':       (X + 'bassdive.mp3', 0, 2.2),        # punchline AI slop
  'logo':       (X + 'basmenyebar.mp3', 0, 3.0),     # logo/puncak
  'variasi':    (X + 'variasi.mp3', 0, 0.45),        # pergantian beat di tempat
}
C = []
def cue(f, peran, pilar, g, align, alasan): C.append(dict(f=f, peran=peran, pilar=pilar, g=g, align=align, alasan=alasan))
K = lambda fs, why: [cue(f, 'kata', 'tick', -13, 'onset', why) for f in fs]
# V01 0-55: pembuka, kata ditulis di onset VO, selam ke "idea"
cue(0, 'pembuka', 'aksen', -16, 'onset', 'pembuka: kursor ketik berkedip di kertas')
cue(24, 'kata-pertama', 'aksen', -12, 'onset', '"Every" mulai ditulis (kata pertama)')
K([33, 43], 'kata "strong"/"idea" ditulis di onset VO')
cue(38, 'pop', 'tick', -14, 'onset', 'sticky note kuning di huruf s')
cue(51, 'woosh', 'transisi', -6, 'peak', 'kamera menyelam ke "idea" lalu potong ke "starts"')
# V02 55-94
K([68], 'kata "messy." mendarat')
cue(86, 'ting', 'transisi', -9, 'onset', 'titik "messy." membuka jendela sketsa (X02)')
# V03 85-178
K([94], 'judul "A quick sketch." muncul')
cue(98, 'kertas', 'taktil', -12, 'onset', 'kartu sketsa mendarat')
cue(119, 'woosh', 'transisi', -8, 'peak', 'whip ke catatan kasar')
K([124], 'judul "A rough note." muncul')
cue(128, 'ketik', 'tick', -14, 'onset', 'catatan kasar diketik')
K([147], 'judul "An empty prompt." muncul')
cue(156, 'ketik', 'tick', -13, 'onset', 'permintaan "Make me a launch video" diketik')
cue(171, 'konfirmasi', 'tick', -14, 'onset', 'tombol kirim aktif')
cue(178, 'cut-kontras', 'transisi', -8, 'onset', 'selam ke caret: terang -> gelap')
# V04 178-281
K([182, 193], 'kata "Then you bounce" muncul satu per satu')
cue(209, 'woosh', 'transisi', -8, 'peak', 'seam vertikal gelap -> papan alat')
K([213, 219, 230], 'kamera fokus "five", "different", "tools" kata per kata')
for f, why in ((236, 'komentar Figma muncul'), (241, 'chip warna muncul'), (246, 'toolbar muncul'), (250, 'menu export muncul')): cue(f, 'pop', 'tick', -14, 'onset', why)
cue(255, 'rentetan', 'taktil', -12, 'onset', 'logo alat masuk satu per satu (satu potongan)')
cue(274, 'woosh', 'transisi', -8, 'peak', 'pan ke kanvas gelap F06a')
# V05 281-495 (F06a lokal +281)
for f in (285, 307, 319): cue(f, 'kertas', 'taktil', -12, 'onset', 'kartu kerja jatuh ke kanvas')
cue(333, 'rentetan', 'taktil', -12, 'onset', 'kartu dilempar menumpuk')
K([337, 351, 371], 'kata "pile", "disconnected", "boxes." muncul')
cue(354, 'kurva', 'tick', -14, 'onset', 'konektor ditarik lalu putus')
cue(393, 'woosh', 'transisi', -7, 'peak', 'whip tumpukan -> chat AI')
cue(398, 'pop', 'tick', -14, 'onset', 'pesan user muncul di chat AI')
cue(405, 'ai-balas', 'tick', -12, 'onset', 'balasan AI muncul')
cue(412, 'ai-sukses', 'tick', -13, 'onset', 'pratinjau video AI muncul')
cue(437, 'klik', 'tick', -12, 'onset', 'kursor klik play video slop')
cue(492, 'riser', 'aksen', -10, 'peak', 'push-through menuju vonis')
# V06 495-618
K([495], 'kata "Result" menghantam')
cue(511, 'slam', 'aksen', -5, 'onset', 'kata "AI slop" menghantam')
cue(522, 'rentetan', 'taktil', -14, 'onset', 'desain AI slop mengelilingi teks')
cue(546, 'cut', 'transisi', -9, 'onset', 'potong tegas ke "Your tools"')
K([558, 568, 575, 585, 592], 'kalimat "tools don\'t speak the same language" kata per kata')
cue(612, 'riser', 'aksen', -7, 'peak', 'kilat bintang ke dunia Tuntunly')
# V07 618-768
cue(622, 'ketik', 'tick', -13, 'onset', '"Meet Tuntunly Canvas" diketik')
cue(628, 'pop', 'tick', -14, 'onset', 'Buddy muncul')
cue(658, 'konfirmasi', 'tick', -13, 'onset', 'kursor klik pil hey, let\'s build')
cue(681, 'woosh', 'transisi', -9, 'peak', 'kamera mundur ke UI Tuntunly')
cue(724, 'klik', 'tick', -12, 'onset', 'klik + Add a note')
cue(764, 'woosh', 'transisi', -8, 'peak', 'push-through ke papan kanvas')
# V08 768-1526 (lokal +768)
cue(823, 'klik', 'tick', -13, 'onset', 'klik node Sketch')
for f in (828, 866, 911): cue(f, 'kurva', 'tick', -15, 'onset', 'kabel ditarik ke node berikut')
for f, why in ((840, 'node Design muncul'), (878, 'node Storyboard live muncul'), (923, 'node Video muncul')): cue(f, 'pop', 'tick', -14, 'onset', why)
cue(927, 'ai-sukses', 'tick', -13, 'onset', 'render 100 % selesai')
cue(962, 'menu', 'tick', -13, 'onset', 'drawer Connect AI / MCP terbuka')
for f, why in ((1054, 'Claude terhubung'), (1085, 'ChatGPT terhubung'), (1116, 'agen sendiri terhubung')): cue(f, 'konfirmasi', 'tick', -12, 'onset', why)
cue(1164, 'notif', 'tick', -13, 'onset', 'URL MCP menyala: 3 connected')
cue(1186, 'klik', 'tick', -12, 'onset', 'klik Copy as prompt')
cue(1192, 'pesan', 'tick', -13, 'onset', 'toast Prompt copied')
cue(1228, 'woosh', 'transisi', -9, 'peak', 'masuk ke tab Storyboard, panel Claude')
cue(1233, 'pop', 'tick', -13, 'onset', 'prompt di-paste ke chat Claude')
cue(1250, 'ai-balas', 'tick', -12, 'onset', 'Claude mulai merevisi')
for f, why in ((1260, 'label Your Claude plan'), (1310, 'label 0% token markup')): cue(f, 'label', 'tick', -12, 'onset', why)
for f in (1363, 1372, 1381, 1390): cue(f, 'centang', 'tick', -15, 'onset', 'aturan desain tercentang')
cue(1396, 'klik', 'tick', -13, 'onset', 'klik Review with AI')
cue(1402, 'menu', 'tick', -14, 'onset', 'popover Taste gates terbuka')
for f in (1414, 1423, 1432, 1444): cue(f, 'centang', 'tick', -15, 'onset', 'taste gate tercentang')
cue(1454, 'ai-sukses', 'tick', -12, 'onset', 'Taste gates PASS')
cue(1468, 'pop', 'tick', -14, 'onset', 'pil You · director')
cue(1494, 'klik', 'tick', -12, 'onset', 'klik Approve')
cue(1522, 'woosh', 'transisi', -8, 'peak', 'whip ke Your process')
# V09 1526-1756
K([1528, 1570, 1614], 'kata "process" / "iterations" / "control" berganti')
cue(1575, 'rentetan', 'taktil', -15, 'onset', 'strip versi v1 v2 v3 muncul')
cue(1702, 'klik', 'tick', -12, 'onset', 'klik Render')
cue(1706, 'kurva', 'tick', -15, 'onset', 'progres render berjalan')
cue(1733, 'ai-sukses', 'tick', -12, 'onset', 'render Ready')
cue(1750, 'woosh', 'transisi', -8, 'peak', 'zoom ke kartu render = match cut V10')
# V10 1756-2085
K([1758, 1780, 1800, 1835, 1849], '"A canvas for" + builders/educators/students/anyone')
cue(1873, 'logo', 'aksen', -6, 'onset', 'logo Tuntunly + Buddy mendarat')
cue(1905, 'variasi', 'transisi', -12, 'onset', 'logo keluar, tagline masuk (slot swap)')
K([1911, 1922, 1931, 1943, 1948, 1958], 'tagline kata per kata')
cue(1969, 'variasi', 'transisi', -12, 'onset', 'tagline keluar, CTA masuk (slot swap)')
cue(1975, 'pop', 'tick', -12, 'onset', 'pil tuntunly.com muncul')
cue(2012, 'klik', 'tick', -11, 'onset', 'kursor klik tuntunly.com')
cue(2040, 'ting', 'aksen', -9, 'onset', 'ting penutup')

PK_REL = {'tick': -6.0, 'taktil': -6.0, 'transisi': -5.0, 'aksen': -3.0}
POOL = {}
def onset_of(y):
    m = np.abs(y).max(axis=0); pk = m.max(); return int(np.argmax(m > pk * db(-30)))
def peak_of(y):
    m = np.abs(y).mean(axis=0); w = int(0.02 * SR); e = np.convolve(m, np.ones(w) / w, 'same'); return int(np.argmax(e))
stem_sfx = np.zeros((2, N)); rot = {}; placed = []
for c in sorted(C, key=lambda c: c['f']):
    fp, st, du = R[c['peran']]
    key = (fp, st, du)
    if key not in POOL: POOL[key] = load(fp, st, du)
    y = POOL[key]
    k = rot.get(c['peran'], 0); rot[c['peran']] = k + 1
    rate = [1.0, 0.97, 1.03][k % 3] if c['pilar'] == 'tick' else 1.0
    yy = librosa.resample(y, orig_sr=SR, target_sr=int(SR / rate)) if rate != 1.0 else y
    gain = min(db(VO_L + c['g'] - lufs(yy)), db(VO_PK + PK_REL[c['pilar']]) / (np.abs(yy).max() + 1e-12))
    t = c['f'] / FPS
    off = peak_of(yy) if c['align'] == 'peak' else onset_of(yy)
    s0 = int(t * SR) - off; seg = yy * gain
    if c['pilar'] != 'aksen' and speech[max(0, int(t * SR)):int(t * SR) + int(0.25 * SR)].any(): seg = seg * db(plan.get('sfx_speech_db', -2.0))
    if s0 < 0: seg = seg[:, -s0:]; s0 = 0
    e0 = min(N, s0 + seg.shape[1]); seg = seg[:, : e0 - s0]
    stem_sfx[:, s0:e0] += seg
    placed.append(dict(t=round(t, 3), frame=c['f'], peran=c['peran'], pilar=c['pilar'], file=os.path.basename(os.path.realpath(fp)),
                       potong=[st, du], db_rel_vo=c['g'], rate=rate, alasan=c['alasan'], dengar='SFXIrfan: ' + c['peran']))
b = load(plan["bed"]); reps = int(np.ceil(N / b.shape[1])) + 1
bb = np.concatenate([b] * reps, axis=1)[:, :N]; bb *= db(-36 - lufs(bb)); fi = int(0.05 * SR); bb[:, :fi] *= np.linspace(0, 1, fi)
stem_sfx += bb
placed.append(dict(t=0.0, frame=0, peran='bed', pilar='bed', dur=round(TOTAL, 2), file=os.path.basename(plan["bed"]), db_rel_vo=round(-36 - VO_L, 1), alasan='bed ruang konstan', dengar='room tone (SFX_POOL)'))

stem_mu = np.zeros((2, N))
for i, m in enumerate(plan["music"]):
    y = load(m["file"])
    for f0, gdb, q in m.get("eq", [[2500, -3.0, 0.9]]): y = peq(y, f0, gdb, q)
    o = int(m.get("offset", 0) * SR); a_ = int(m["from"] * SR); b_ = min(N, int(m["to"] * SR)); xf = int(0.3 * SR)
    a0_ = max(0, a_ - (xf if i else 0)); seg = y[:, o: o + (b_ - a0_) + xf]; seg = seg[:, : min(seg.shape[1], N - a0_)]
    seg = seg * db(VO_L + m.get("db", -14) - lufs(seg))
    if i: seg[:, :xf] *= np.sqrt(np.linspace(0, 1, xf))
    if b_ < N and seg.shape[1] > b_ - a0_: seg[:, b_ - a0_:] *= np.sqrt(np.linspace(1, 0, seg.shape[1] - (b_ - a0_)))
    stem_mu[:, a0_: a0_ + seg.shape[1]] += seg
gap_ok = speech.copy()
st_ = np.flatnonzero(np.diff(np.r_[0, speech.astype(int)]) == 1); en_ = np.flatnonzero(np.diff(np.r_[speech.astype(int), 0]) == -1)
for e1, s1 in zip(en_[:-1], st_[1:]):
    if (s1 - e1) / SR < 0.3: gap_ok[e1:s1] = True
env = np.convolve(np.where(gap_ok, plan.get("duck_db", -6.0), 0.0), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
stem_mu *= db(env)
# ekor: musik turun halus 1,2 dtk terakhir (tidak terpotong mendadak)
fo = int(1.2 * SR); stem_mu[:, -fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))

# Ruang puncak dijaga di lapisan NON-suara: SFX+musik diturunkan halus hanya di titik jumlahnya melewati -1,6 dBFS
# (suara asli tidak disentuh, E23). Envelope = min-filter 20 ms lalu rata-rata 20 ms (tanpa klik).
from scipy.ndimage import minimum_filter1d, uniform_filter1d
lim = db(-1.6); other = stem_sfx + stem_mu
need = np.abs(stem_vo + other).max(axis=0); oth = np.abs(other).max(axis=0) + 1e-9
g_env = np.where(need > lim, np.clip(1 - (need - lim) / oth, 0, 1), 1.0)
w20 = int(0.02 * SR); g_env = uniform_filter1d(minimum_filter1d(g_env, w20), w20)
stem_sfx *= g_env; stem_mu *= g_env
mix = stem_vo + stem_sfx + stem_mu  # gain akhir unity: suara asli tidak diturunkan
pk = 20 * np.log10(np.abs(mix).max() + 1e-12)
if pk > -1.5: print(f"CATATAN: puncak mix {pk:.1f} dBFS > -1,5")
for name, st in (("stem_vo", stem_vo), ("stem_sfx", stem_sfx), ("stem_music", stem_mu), ("mix", mix)):
    sf.write(f"{OUT}/{name}.wav", st.T.astype(np.float32), SR, subtype='FLOAT')
json.dump({"fps": FPS, "vo_start_frame": 24, "vo_lufs": round(VO_L, 2), "cues": placed}, open(f"{OUT}/cues.json", "w"), indent=1)
print(f"VO {VO_L:.1f} LUFS · mix {lufs(mix):.1f} LUFS · peak {pk:.1f} dBFS · cues {len(placed)}")
