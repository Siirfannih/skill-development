"""Tuntunly Canvas R10 · audio build (standar penuh skill-development: audibility HP >= 90%, windows < 8 dB <= 5, harsh = 0, VO 1.0x utuh).
Pakai: /home/irfan/work/mg-venv/bin/python tools/audio_build_r10.py audio/mix_plan_r10.json
"""
import json, sys, os, numpy as np, soundfile as sf, pyloudnorm as pyln, librosa, scipy.signal as ss
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
FPS = 30
PROJ = "/home/irfan/work/skill-development/projects/tuntunly-canvas"
TOTAL_F = 2085
TOTAL = TOTAL_F / FPS
N = int(TOTAL * SR)
VO_FILE = f"{PROJ}/vo/tuntunly_canvas_vo_megan_v5.mp3"
VO_START = 24 / FPS
WORDS = json.load(open(f"{PROJ}/vo/words_v5.json"))["words"]
plan = json.load(open(sys.argv[1]))
OUT = f"{PROJ}/audio/render_r10"
os.makedirs(OUT, exist_ok=True)
meter = pyln.Meter(SR)

X_IRFAN = f"{PROJ}/audio/sfx_irfan/"
X_POOL = f"{PROJ}/audio/sfx/"
X_EPI = "/home/irfan/sfx/Epidemic/"


def load(p, start=0.0, dur=None, tail_ms=18):
    y, _ = librosa.load(p, sr=SR, mono=False, offset=start, duration=dur)
    if y.ndim == 1:
        y = np.stack([y, y]) * 0.70710678
    y = y[:2].copy()
    if dur is not None and y.shape[1] > 16:
        f = min(y.shape[1], int((tail_ms / 1000.0) * SR))
        y[:, -f:] *= np.cos(np.linspace(0, np.pi / 2, f))
    return y


def lufs(y):
    try:
        v = meter.integrated_loudness(y.T)
        if np.isfinite(v):
            return v
    except Exception:
        pass
    return 20 * np.log10(np.sqrt(np.mean(y ** 2) + 1e-12)) - 0.7


def db(x):
    return 10 ** (x / 20.0)


def peq(y, f0, gdb, q=1.0):
    A = 10 ** (gdb / 40.0)
    w = 2 * np.pi * f0 / SR
    al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return ss.lfilter(b, a, y, axis=1)


def hpf(y, fc=35.0, order=2):
    sos = ss.butter(order, fc, btype="highpass", fs=SR, output="sos")
    return ss.sosfilt(sos, y, axis=1)


vo = load(VO_FILE)
VO_L = lufs(vo)
VO_PK = 20 * np.log10(np.abs(vo).max() + 1e-12)
stem_vo = np.zeros((2, N))
a0 = int(VO_START * SR)
stem_vo[:, a0:a0 + vo.shape[1]] = vo[:, :N - a0]

speech = np.zeros(N, bool)
for w in WORDS:
    s_ = int((VO_START + w["start"]) * SR)
    e_ = int((VO_START + w["end"]) * SR)
    speech[s_:min(N, e_)] = True

R = {
    "kata-tick": [
        (X_EPI + "mekanik/keyboard-apple-key-press-single-d58cda3c.wav", 0.0, 0.16, "single key press clean apple"),
        (X_EPI + "mekanik/led-plastic-button-press-single-ab33e364.wav", 0.0, 0.22, "soft plastic mechanical press"),
        (X_EPI + "mekanik/keyboard-laptop-key-press-single-f94a21b7.wav", 0.0, 0.18, "single laptop key press"),
    ],
    "pop": [
        (X_POOL + "ui/ep-ui-pops-digital-cute-d04f7b98.wav", 0.0, None, "soft ui pop bubble click"),
        (X_IRFAN + "popup.mp3", 0.0, None, "soft bubble pop"),
    ],
    "klik": [
        (X_IRFAN + "enter.mp3", 0.0, None, "crisp UI enter key click"),
        (X_EPI + "mekanik/led-plastic-button-press-single-ab33e364.wav", 0.0, 0.20, "tactile UI button click"),
    ],
    "centang": [
        (X_EPI + "mekanik/camera-sony-alpha-shutter-click-d8dd8d3d.wav", 0.0, 0.28, "crisp single shutter tick"),
        (X_EPI + "mekanik/light-switch-flick-rounded-single-45b2f66a.wav", 0.0, 0.18, "clean soft switch tick"),
    ],
    "whoosh-soft":  (X_POOL + "air/designed-whoosh-soft-airy-073cf199_trim.wav", 0.0, 0.50, "soft airy whoosh transition"),
    "whoosh-mid":   (X_POOL + "air/whoosh-mids-16bb9f7c_trim.wav", 0.0, 0.60, "mid-presence whoosh transition"),
    "whoosh-light": (X_EPI + "air/swoosh-designed-light-c52cf22f.wav", 0.32, 0.56, "light clean swoosh motion"),
    "ketik":        (X_IRFAN + "typing.mp3", 0.42, 0.78, "keyboard typing sequence"),
    "konfirmasi":   (X_IRFAN + "confirm.mp3", 0.0, None, "soft UI confirm ding"),
    "menu":         (X_IRFAN + "menuopen.mp3", 0.0, None, "UI drawer menu open"),
    "pesan":        (X_IRFAN + "message.mp3", 0.0, None, "UI message toast chime"),
    "notif":        (X_IRFAN + "notif.mp3", 0.0, None, "UI notification chime"),
    "label":        (X_IRFAN + "glasspop.mp3", 0.0, None, "clean glass label pop"),
    "ai-balas":     (X_IRFAN + "respon_ai.mp3", 0.0, 0.65, "kalimba AI response chime"),
    "ai-sukses":    (X_IRFAN + "popup_ai.mp3", 0.0, 0.90, "AI success chime"),
    "kertas-drop":  (X_EPI + "taktil/paper-letter-drop-on-table-02-cda39aae.wav", 0.04, 0.35, "paper card drop on table"),
    "kertas-slide": (X_POOL + "taktil/paper-sheet-laminated-slide-01-91b5b50b.wav", 0.0, 0.68, "crisp paper slide short"),
    "card-flick":   (X_POOL + "taktil/taktil-freesound-828802.wav", 0.25, 0.25, "crisp card flick single"),
    "cut-kontras":  (X_IRFAN + "cutcontras.mp3", 0.0, None, "clean contrast cut click"),
    "variasi":      (X_IRFAN + "variasi.mp3", 0.0, 0.32, "soft slot swap UI scroll"),
    "riser-build":  (X_POOL + "riser/ep-riser-short-fast-build-up-f49e5a72_trim.wav", 1.15, 0.90, "short fast suspense riser"),
    "riser-cymbal": (X_POOL + "riser/riser-cymbal-reverse-crescendo-02-566b642a_trim.wav", 0.0, 0.83, "reverse cymbal swell"),
    "render-swell": (X_EPI + "riser/pad-short-warm-low-deep-cc2269a9.wav", 0.30, 0.95, "warm deep progress swell"),
    "slam":         (X_POOL + "impact/ep-impact-crunchy-hits-01-95b31582.wav", 0.0, 1.05, "punchy cinematic impact hit"),
    "logo":         (X_EPI + "stab/stinger-bass-impact-musical-tone-09-9a006d86.wav", 0.0, 0.90, "warm bass musical tone stinger"),
    "ting":         (X_IRFAN + "laser.mp3", 0.0, None, "clean glass transition ting"),
    "ting-pluck":   (X_EPI + "stab/ping-string-pluck-02-203cc987.wav", 0.0, 0.38, "warm string pluck closing chime"),
}

C = []
def cue(f, peran, pilar, g, align, alasan, sampai_f=None, dur_override=None, tail_ms=80):
    C.append(dict(f=f, peran=peran, pilar=pilar, g=g, align=align, alasan=alasan,
                  sampai_f=sampai_f, dur_override=dur_override, tail_ms=tail_ms))

def K(fs, why, g=-10.0):
    for f in fs:
        cue(f, "kata-tick", "tick", g, "onset", why)

# V01 (0-55)
cue(4, "kata-tick", "tick", -16.0, "onset", "pembuka: kursor ketik berkedip di kertas kosong")
K([24, 33, 43], 'kata "Every" / "strong" / "idea" ditulis di onset VO', g=-9.5)
cue(38, "pop", "tick", -11.0, "onset", "sticky note kuning muncul di huruf s")
cue(51, "whoosh-mid", "transisi", -7.5, "peak", "kamera menyelam ke 'idea' menuju 'starts'", sampai_f=62, dur_override=0.60)

# V02 (55-94)
cue(56, "kata-tick", "tick", -10.0, "onset", 'kata "starts" mendarat di V02')
cue(64, "kertas-slide", "taktil", -11.5, "onset", 'kamera pan tracking melintasi "starts messy."', sampai_f=84, dur_override=0.68)
cue(68, "kata-tick", "tick", -9.5, "onset", 'kata "messy." terungkap di V02')
cue(86, "ting", "transisi", -9.5, "onset", 'titik "messy." membuka mask sketsa (X02)', sampai_f=96)

# V03 (85-178)
cue(91, "kertas-slide", "taktil", -10.0, "onset", "pensil menggambar sketsa cepat di artboard", sampai_f=110, dur_override=0.65)
cue(96, "kertas-drop", "taktil", -10.5, "onset", 'kartu & judul "A quick sketch." mendarat')
cue(113, "whoosh-soft", "transisi", -7.5, "peak", "whip pan F03a ke F03b catatan kasar", sampai_f=122, dur_override=0.48)
cue(120, "ketik", "tick", -5.0, "onset", 'catatan "A rough note." diketik', sampai_f=138, dur_override=0.62)
cue(147, "kata-tick", "tick", -10.0, "onset", 'judul "An empty prompt." mendarat')
cue(151, "ketik", "tick", -5.0, "onset", 'prompt "Make me a launch video" diketik', sampai_f=168, dur_override=0.58)
cue(171, "konfirmasi", "tick", -10.0, "onset", "tombol kirim prompt aktif")
cue(178, "cut-kontras", "transisi", -8.5, "onset", "selam ke caret hitam: terang -> gelap V04")

# V04 (178-281)
K([182, 193], 'kata "Then you" / "bounce" masuk', g=-10.0)
cue(209, "whoosh-soft", "transisi", -7.5, "peak", "seam vertikal gelap ke papan alat", sampai_f=216, dur_override=0.45)
K([213, 219, 230], 'kamera fokus "five", "different", "tools"', g=-9.5)
for f, why in ((236, "komentar Figma muncul"), (241, "chip warna muncul"), (246, "toolbar muncul"), (250, "menu export muncul")):
    cue(f, "pop", "tick", -11.0, "onset", why)
cue(255, "card-flick", "taktil", -10.0, "onset", "logo alat gelombang 1 masuk", sampai_f=262, dur_override=0.25)
cue(265, "card-flick", "taktil", -10.0, "onset", "logo alat gelombang 2 masuk", sampai_f=272, dur_override=0.25)
cue(276, "whoosh-mid", "transisi", -7.5, "peak", "pan ke kanvas gelap F06a", sampai_f=284, dur_override=0.48)

# V05 (281-495)
for f in (285, 307, 319):
    cue(f, "kertas-drop", "taktil", -10.0, "onset", "kartu kerja jatuh ke kanvas")
cue(332, "card-flick", "taktil", -10.0, "onset", "kartu samping dilempar menumpuk (1)", sampai_f=339, dur_override=0.25)
cue(344, "card-flick", "taktil", -10.0, "onset", "kartu samping dilempar menumpuk (2)", sampai_f=350, dur_override=0.25)
K([338, 351, 371], 'kata "pile", "disconnected", "boxes." muncul', g=-9.5)
cue(355, "kertas-slide", "taktil", -10.5, "onset", "konektor ditarik lalu putus", sampai_f=368, dur_override=0.45)
cue(393, "whoosh-soft", "transisi", -7.0, "peak", "whip tumpukan kartu ke chat AI", sampai_f=401, dur_override=0.48)
cue(399, "pop", "tick", -11.0, "onset", "pesan user muncul di chat AI")
cue(406, "ai-balas", "tick", -10.0, "onset", "balasan AI muncul", sampai_f=425, dur_override=0.65)
cue(414, "ai-sukses", "tick", -10.5, "onset", "pratinjau video AI muncul", sampai_f=434, dur_override=0.68)
cue(437, "klik", "tick", -8.5, "onset", "kursor klik play video slop")
cue(491, "riser-build", "aksen", -8.0, "peak", 'push-through menuju vonis "Result"', sampai_f=496, dur_override=0.88)

# V06 (495-618)
cue(496, "kata-tick", "tick", -9.0, "onset", 'kata "Result" menghantam')
cue(511, "slam", "aksen", -6.0, "onset", 'kata "AI slop" menghantam', sampai_f=543, dur_override=1.05, tail_ms=260)
cue(522, "card-flick", "taktil", -10.0, "onset", "kolase desain AI slop masuk (kiri/kanan)", sampai_f=529, dur_override=0.25)
cue(533, "card-flick", "taktil", -10.0, "onset", "kolase desain AI slop masuk (atas/bawah)", sampai_f=540, dur_override=0.25)
cue(545, "whoosh-mid", "transisi", -7.5, "peak", 'dolly menembus kolase menuju "Tools don\'t speak"', sampai_f=553, dur_override=0.48)
K([558, 568, 575, 585, 592], 'kalimat "tools don\'t speak the same language" kata per kata', g=-10.0)
cue(614, "riser-cymbal", "aksen", -8.0, "peak", "kilat bintang ungu ke dunia Tuntunly", sampai_f=619, dur_override=0.83)

# V07 (618-768)
cue(621, "ketik", "tick", -5.0, "onset", '"Meet Tuntunly Canvas" diketik (local 3..27)', sampai_f=645, dur_override=0.82)
cue(628, "pop", "tick", -11.0, "onset", "Buddy muncul di lockup")
cue(658, "konfirmasi", "tick", -9.5, "onset", 'kursor klik kata "Canvas"')
cue(679, "whoosh-soft", "transisi", -7.5, "peak", "zoom-through ke shell UI Tuntunly", sampai_f=687, dur_override=0.48)
cue(724, "klik", "tick", -8.5, "onset", "klik + Add a note")
cue(764, "whoosh-mid", "transisi", -7.5, "peak", "seam zoom-in ke papan kanvas V08", sampai_f=780, dur_override=0.65)

# V08 (768-1526)
cue(792, "kertas-slide", "taktil", -10.0, "onset", "coretan pensil digambar di node Sketch", sampai_f=820, dur_override=0.95)
cue(823, "klik", "tick", -8.5, "onset", "klik port node Sketch")
cue(834, "whoosh-light", "transisi", -8.5, "peak", "kabel ditarik ke node Design", sampai_f=843, dur_override=0.56)
cue(840, "pop", "tick", -10.5, "onset", "node Design muncul")
cue(872, "whoosh-light", "transisi", -8.5, "peak", "kabel ditarik ke node Storyboard", sampai_f=881, dur_override=0.56)
cue(878, "pop", "tick", -10.5, "onset", "node Storyboard live muncul")
cue(917, "whoosh-light", "transisi", -8.5, "peak", "kabel ditarik ke node Video", sampai_f=926, dur_override=0.56)
cue(923, "pop", "tick", -10.5, "onset", "node Video muncul")
cue(927, "ai-sukses", "tick", -9.5, "onset", "render node Video 100 % selesai", sampai_f=955, dur_override=0.90)
cue(962, "menu", "tick", -8.0, "onset", "drawer Connect AI / MCP terbuka")
cue(1008, "kertas-slide", "taktil", -10.5, "onset", 'garis bawah "already pay for" tergambar', sampai_f=1030, dur_override=0.72)
cue(1033, "variasi", "transisi", -11.5, "onset", "kamera zoom mendekati baris agen MCP", sampai_f=1043, dur_override=0.32)
cue(1054, "klik", "tick", -8.5, "onset", "klik Connect Claude")
cue(1060, "konfirmasi", "tick", -9.5, "onset", "Claude terhubung")
cue(1085, "klik", "tick", -8.5, "onset", "klik Connect ChatGPT")
cue(1091, "konfirmasi", "tick", -9.5, "onset", "ChatGPT terhubung")
cue(1116, "klik", "tick", -8.5, "onset", "klik Connect coding agent")
cue(1122, "konfirmasi", "tick", -9.5, "onset", "coding agent terhubung")
cue(1164, "notif", "tick", -9.5, "onset", "URL MCP menyala: 3 connected")
cue(1174, "whoosh-light", "transisi", -9.5, "peak", "kamera pan keluar drawer menuju node Storyboard", sampai_f=1185, dur_override=0.52)
cue(1186, "klik", "tick", -8.5, "onset", "klik Copy as prompt")
cue(1192, "pesan", "tick", -10.0, "onset", "toast Prompt copied muncul")
cue(1228, "whoosh-soft", "transisi", -7.5, "peak", "push-through ke tab Storyboard & panel Claude", sampai_f=1236, dur_override=0.48)
cue(1234, "pop", "tick", -10.5, "onset", "prompt di-paste ke chat Claude")
cue(1250, "ai-balas", "tick", -10.0, "onset", "Claude mulai merevisi", sampai_f=1268, dur_override=0.62)
cue(1260, "label", "tick", -9.5, "onset", "label Your Claude plan muncul")
cue(1310, "label", "tick", -9.5, "onset", "label 0% token markup muncul")
cue(1356, "variasi", "transisi", -11.5, "onset", "kamera geser ke daftar aturan desain", sampai_f=1365, dur_override=0.30)
for f in (1363, 1372, 1381, 1390):
    cue(f, "centang", "tick", -9.5, "onset", "aturan desain tercentang")
cue(1396, "klik", "tick", -8.5, "onset", "klik Review with AI")
cue(1402, "menu", "tick", -8.5, "onset", "popover Taste gates terbuka")
for f in (1414, 1423, 1432, 1444):
    cue(f, "centang", "tick", -9.5, "onset", "taste gate tercentang")
cue(1454, "ai-sukses", "tick", -9.5, "onset", "Taste gates 12/12 PASS", sampai_f=1476, dur_override=0.72)
cue(1476, "whoosh-light", "transisi", -8.5, "peak", "kamera mundur mengungkap jendela & pil You · director", sampai_f=1489, dur_override=0.56)
cue(1494, "klik", "tick", -8.5, "onset", "klik Approve")
cue(1502, "konfirmasi", "tick", -10.0, "onset", "status Approved")
cue(1522, "whoosh-soft", "transisi", -7.5, "peak", "whip ke Your process V09", sampai_f=1530, dur_override=0.48)

# V09 (1526-1756)
cue(1528, "kata-tick", "tick", -9.5, "onset", '"Your process." muncul')
cue(1568, "kata-tick", "tick", -9.5, "onset", 'kata berganti "Your iterations."')
cue(1572, "klik", "tick", -8.5, "onset", "klik Style widget")
cue(1576, "card-flick", "taktil", -10.0, "onset", "strip versi v1/v2 muncul", sampai_f=1583, dur_override=0.25)
cue(1583, "card-flick", "taktil", -10.0, "onset", "strip versi v3 aktif", sampai_f=1590, dur_override=0.25)
cue(1608, "klik", "tick", -8.5, "onset", "klik Focus widget")
cue(1612, "kata-tick", "tick", -9.5, "onset", 'kata berganti "Your control." + kotak seleksi')
cue(1642, "klik", "tick", -8.5, "onset", "klik Export widget menuju workspace")
cue(1666, "whoosh-mid", "transisi", -8.0, "peak", "kamera mundur 1.0 -> 0.5 mengungkap 4 kartu workspace", sampai_f=1686, dur_override=0.65)
cue(1702, "klik", "tick", -8.5, "onset", "klik tombol Render")
cue(1706, "render-swell", "aksen", -8.0, "onset", "progres render berjalan 0->100%", sampai_f=1733, dur_override=0.95, tail_ms=140)
cue(1733, "ai-sukses", "tick", -9.5, "onset", 'render selesai "Ready"', sampai_f=1750, dur_override=0.58)
cue(1748, "whoosh-soft", "transisi", -7.5, "peak", "push-through ke thumbnail render -> match cut V10", sampai_f=1758, dur_override=0.48)

# V10 (1756-2085)
cue(1758, "kata-tick", "tick", -9.5, "onset", '"A canvas for" mendarat')
cue(1772, "variasi", "transisi", -11.5, "onset", "kolom kata persona membuka", sampai_f=1780, dur_override=0.28)
K([1780, 1800, 1835, 1849], 'kata persona "builders." / "educators." / "students." / "anyone."', g=-9.5)
cue(1873, "logo", "aksen", -7.0, "onset", "Buddy + wordmark Tuntunly. mendarat", sampai_f=1899, dur_override=0.86, tail_ms=260)
cue(1905, "variasi", "transisi", -12.5, "onset", "slot swap logo keluar -> tagline masuk", sampai_f=1914, dur_override=0.30)
K([1909, 1920, 1929, 1941, 1946, 1956], 'tagline "The work behind your best work." kata per kata', g=-10.0)
cue(1969, "variasi", "transisi", -12.0, "onset", "slot swap tagline keluar -> CTA masuk", sampai_f=1978, dur_override=0.30)
cue(1975, "pop", "tick", -10.0, "onset", "pil tuntunly.com muncul")
cue(2012, "klik", "tick", -8.0, "onset", "kursor klik tuntunly.com")
cue(2026, "ting-pluck", "aksen", -8.5, "onset", "chime penutup hangat setelah klik CTA", sampai_f=2038, dur_override=0.38)

PK_REL = {"tick": -6.0, "taktil": -6.0, "transisi": -5.0, "aksen": -3.0}
POOL = {}

def onset_of(y):
    m = np.abs(y).max(axis=0)
    pk = m.max()
    return int(np.argmax(m > pk * db(-30)))

def peak_of(y):
    m = np.abs(y).mean(axis=0)
    w = int(0.02 * SR)
    e = np.convolve(m, np.ones(w) / w, "same")
    return int(np.argmax(e))

# Pre-compute VO 2-6 kHz harshness reference (sama seperti audio_phone.py)
b26 = ss.butter(4, [2000, 6000], "band", fs=SR, output="sos")
vo_mono = stem_vo.mean(axis=0)
v26 = ss.sosfilt(b26, vo_mono)
w16 = int(0.16 * SR)
vref_26 = np.percentile([10 * np.log10(np.mean(v26[i:i + w16] ** 2) + 1e-14)
                         for i in range(0, N - w16, w16)
                         if 10 * np.log10(np.mean(vo_mono[i:i + w16] ** 2) + 1e-14) > 10 * np.log10(np.mean(vo_mono ** 2) + 1e-14) - 12], 90)

# Build music first so phone calibration can measure masking vs music
stem_mu = np.zeros((2, N))
for i, m in enumerate(plan["music"]):
    y = load(m["file"])
    y = hpf(y, fc=35.0, order=2)
    for f0, gdb, q in m.get("eq", [[2200, -4.2, 0.9]]):
        y = peq(y, f0, gdb, q)
    o = int(m.get("offset", 0) * SR)
    a_ = int(m["from"] * SR)
    b_ = min(N, int(m["to"] * SR))
    xf = int(0.60 * SR)
    a0_ = max(0, a_ - (xf if i else 0))
    seg = y[:, o: o + (b_ - a0_) + (xf if b_ < N else 0)].copy()
    seg = seg[:, : min(seg.shape[1], N - a0_)]

    win_l = int(1.5 * SR)
    rms_curve = uniform_filter1d(np.sqrt(np.mean(seg ** 2, axis=0) + 1e-12), size=win_l)
    target_rms = np.median(rms_curve)
    corr = np.clip(target_rms / (rms_curve + 1e-9), db(-3.0), db(3.0))
    corr = uniform_filter1d(corr, size=int(1.0 * SR))
    seg *= corr

    seg = seg * db(VO_L + m.get("db", -11.2) - lufs(seg))
    if i:
        seg[:, :xf] *= np.sin(np.linspace(0, np.pi / 2, xf))
    if b_ < N and seg.shape[1] > b_ - a0_:
        tail_n = seg.shape[1] - (b_ - a0_)
        seg[:, b_ - a0_:] *= np.cos(np.linspace(0, np.pi / 2, tail_n))
    stem_mu[:, a0_: a0_ + seg.shape[1]] += seg

gap_ok = speech.copy()
st_ = np.flatnonzero(np.diff(np.r_[0, speech.astype(int)]) == 1)
en_ = np.flatnonzero(np.diff(np.r_[speech.astype(int), 0]) == -1)
for e1, s1 in zip(en_[:-1], st_[1:]):
    if (s1 - e1) / SR < 0.30:
        gap_ok[e1:s1] = True
la = int(0.08 * SR)
gap_la = np.r_[gap_ok[la:], np.zeros(la, bool)]
env = uniform_filter1d(np.where(gap_la, plan.get("duck_db", -5.8), 0.0), size=int(0.28 * SR))
stem_mu *= db(env)
fo = int(1.1 * SR)
stem_mu[:, -fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))

# Phone model filters for per-cue audibility check
hp_ph = ss.butter(4, 320, "high", fs=SR, output="sos")
lpf_ph = ss.butter(2, 11000, "low", fs=SR, output="sos")
ph = lambda x: ss.sosfilt(lpf_ph, ss.sosfilt(hp_ph, x))
pv_ph = ph(vo_mono)
pm_ph = ph(stem_mu.mean(axis=0))

stem_sfx = np.zeros((2, N))
rot = {}
placed = []

for c in sorted(C, key=lambda c: c["f"]):
    spec = R[c["peran"]]
    k = rot.get(c["peran"], 0)
    rot[c["peran"]] = k + 1
    if isinstance(spec, list):
        fp, st, du_def, desc = spec[k % len(spec)]
    else:
        fp, st, du_def, desc = spec

    du = c["dur_override"] if c["dur_override"] is not None else du_def
    key = (fp, st, du, c["tail_ms"])
    if key not in POOL:
        POOL[key] = load(fp, st, du, tail_ms=c["tail_ms"])
    y = POOL[key]

    rate = [1.0, 0.97, 1.03][k % 3] if c["pilar"] == "tick" else 1.0
    yy = librosa.resample(y, orig_sr=SR, target_sr=int(SR / rate)) if rate != 1.0 else y
    gain = min(db(VO_L + c["g"] - lufs(yy)), db(VO_PK + PK_REL[c["pilar"]]) / (np.abs(yy).max() + 1e-12))

    t = c["f"] / FPS
    off = peak_of(yy) if c["align"] == "peak" else onset_of(yy)
    s0 = int(t * SR) - off
    seg = yy * gain

    if c["sampai_f"] is not None:
        max_end_idx = int((c["sampai_f"] / FPS) * SR)
        if s0 + seg.shape[1] > max_end_idx:
            keep = max(int(0.08 * SR), max_end_idx - s0)
            if keep < seg.shape[1]:
                seg = seg[:, :keep].copy()
                tf = min(keep, int((c["tail_ms"] / 1000.0) * SR))
                seg[:, -tf:] *= np.cos(np.linspace(0, np.pi / 2, tf))

    if c["pilar"] != "aksen" and speech[max(0, int(t * SR)):min(N, int(t * SR) + int(0.25 * SR))].any():
        seg = seg * db(plan.get("sfx_speech_db", -2.5))

    if s0 < 0:
        seg = seg[:, -s0:]
        s0 = 0
    e0 = min(N, s0 + seg.shape[1])
    seg = seg[:, : e0 - s0]

    # Kalibrasi audibility HP internal (hanya naik bila kurang terdengar di 50% HP, tidak pernah melewati batas harsh 2-6 kHz)
    i_w = int(max(0, t - 0.02) * SR)
    j_w = min(N, i_w + w16)
    seg_m = seg.mean(axis=0)
    # align seg_m slice into global window [i_w:j_w]
    loc_buf = np.zeros(j_w - i_w)
    ov_a = max(s0, i_w); ov_b = min(e0, j_w)
    if ov_b > ov_a:
        loc_buf[ov_a - i_w:ov_b - i_w] = seg_m[ov_a - s0:ov_b - s0]
    seg_ph = ph(loc_buf)
    sfx_l = 10 * np.log10(np.mean(seg_ph ** 2) + 1e-14)
    mask_l = 10 * np.log10(np.mean(pm_ph[i_w:j_w] ** 2) + 1e-14)
    mvo_l = 10 * np.log10(np.mean(pv_ph[i_w:j_w] ** 2) + 1e-14)
    # 50% vol = -12 dB -> spl_50 = sfx_l + 92 - 12 + (-14 - (-17)) ~= sfx_l + 83
    spl_50 = sfx_l + 92 - 12 + (-14 - (-17.2))
    need_boost = max(-5.0 - (sfx_l - mask_l), -14.0 - (sfx_l - mvo_l), 31.0 - spl_50, 0.0)
    if need_boost > 0.1 and c["f"] > 10:
        # Check 2-6kHz headroom against vref_26
        seg_26 = ss.sosfilt(b26, loc_buf)
        cur_26 = 10 * np.log10(np.mean(seg_26 ** 2) + 1e-14)
        max_safe = max(0.0, (vref_26 - 1.8) - cur_26)
        boost_db = min(need_boost, 4.5, max_safe)
        if boost_db > 0.1:
            seg = seg * db(boost_db)

    stem_sfx[:, s0:e0] += seg

    actual_dur = round(seg.shape[1] / SR * rate, 3)
    item = dict(
        t=round(t, 3),
        frame=c["f"],
        peran=c["peran"],
        pilar=c["pilar"],
        file=os.path.basename(os.path.realpath(fp)),
        potong=[round(st, 3), round(st + actual_dur, 3)],
        db_rel_vo=c["g"],
        rate=rate,
        alasan=c["alasan"],
        dengar=desc,
    )
    if c["sampai_f"] is not None:
        item["sampai"] = round(min(c["sampai_f"] / FPS, t + seg.shape[1] / SR), 3)
    placed.append(item)

# Bed ruang vinyl bersih
b = load(plan["bed"])
b = hpf(b, fc=plan.get("bed_hp_hz", 150.0), order=2)
xf_b = int(0.15 * SR)
step_b = b.shape[1] - xf_b
bb = np.zeros((2, N + b.shape[1]))
pos = 0
while pos < N:
    end = pos + b.shape[1]
    seg_b = b.copy()
    if pos > 0:
        seg_b[:, :xf_b] *= np.sin(np.linspace(0, np.pi / 2, xf_b))
    seg_b[:, -xf_b:] *= np.cos(np.linspace(0, np.pi / 2, xf_b))
    bb[:, pos:end] += seg_b
    pos += step_b
bb = bb[:, :N]
bb *= db(plan.get("bed_lufs", -38.5) - lufs(bb))
fi = int(0.05 * SR)
fo_b = int(0.60 * SR)
bb[:, :fi] *= np.linspace(0, 1, fi)
bb[:, -fo_b:] *= np.cos(np.linspace(0, np.pi / 2, fo_b))
stem_sfx += bb
placed.append(dict(
    t=0.0,
    frame=0,
    peran="bed",
    pilar="bed",
    dur=round(TOTAL, 2),
    file=os.path.basename(plan["bed"]),
    db_rel_vo=round(plan.get("bed_lufs", -38.5) - VO_L, 1),
    alasan="bed ruang vinyl hangat konstan tanpa dengung mesin",
    dengar="warm turntable vinyl texture (Epidemic)",
))

# Dynamic speech-band VO clarity pocket (2-pass: music first, then targeted SFX speech-band pocket)
bp = ss.butter(4, [300, 4000], "band", fs=SR, output="sos")
sv = ss.sosfilt(bp, vo_mono)
vo_all_db = 10 * np.log10(np.mean(vo_mono ** 2) + 1e-14)
w500 = SR // 2
pocket_db = np.zeros(N)
mu_mono = stem_mu.mean(axis=0)
sx_mono = stem_sfx.mean(axis=0)
so = ss.sosfilt(bp, mu_mono + sx_mono)
for i in range(0, N - w500, w500):
    if 10 * np.log10(np.mean(vo_mono[i:i + w500] ** 2) + 1e-14) > vo_all_db - 12:
        snr = 10 * np.log10(np.mean(sv[i:i + w500] ** 2) + 1e-14) - 10 * np.log10(np.mean(so[i:i + w500] ** 2) + 1e-14)
        if snr < 9.5:
            dip = min(10.0, 10.2 - snr)
            pocket_db[i:i + w500] = np.minimum(pocket_db[i:i + w500], -dip)
pocket_env = db(uniform_filter1d(pocket_db, size=int(0.16 * SR)))
stem_mu *= pocket_env

# Pass 2: target active speech-band SFX transients overlapping VO (such as risers/clicks/typing bursts)
so2 = ss.sosfilt(bp, stem_mu.mean(axis=0) + sx_mono)
sfx_pocket_db = np.zeros(N)
for i in range(0, N - w500, w500):
    if 10 * np.log10(np.mean(vo_mono[i:i + w500] ** 2) + 1e-14) > vo_all_db - 12:
        snr2 = 10 * np.log10(np.mean(sv[i:i + w500] ** 2) + 1e-14) - 10 * np.log10(np.mean(so2[i:i + w500] ** 2) + 1e-14)
        if snr2 < 9.0:
            dip_sfx = min(10.0, 9.6 - snr2)
            sfx_pocket_db[i:i + w500] = np.minimum(sfx_pocket_db[i:i + w500], -dip_sfx)
sfx_pocket_env = db(uniform_filter1d(sfx_pocket_db, size=int(0.14 * SR)))
stem_sfx *= sfx_pocket_env

# Proteksi puncak hanya pada lapisan non-VO (VO tetap 1.0x utuh)
lim = db(-1.6)
other = stem_sfx + stem_mu
need = np.abs(stem_vo + other).max(axis=0)
oth = np.abs(other).max(axis=0) + 1e-9
g_env = np.where(need > lim, np.clip(1 - (need - lim) / oth, 0, 1), 1.0)
w20 = int(0.02 * SR)
g_env = uniform_filter1d(minimum_filter1d(g_env, w20), w20)
stem_sfx *= g_env
stem_mu *= g_env

mix = stem_vo + stem_sfx + stem_mu
pk = 20 * np.log10(np.abs(mix).max() + 1e-12)
print(f"VO {VO_L:.1f} LUFS · MU {lufs(stem_mu):.1f} LUFS · SFX {lufs(stem_sfx):.1f} LUFS · MIX {lufs(mix):.1f} LUFS · peak {pk:.1f} dBFS · cues {len(placed)}")

for name, st in (("stem_vo", stem_vo), ("stem_sfx", stem_sfx), ("stem_music", stem_mu), ("mix", mix)):
    sf.write(f"{OUT}/{name}.wav", st.T.astype(np.float32), SR, subtype="FLOAT")
json.dump({"fps": FPS, "vo_start_frame": 24, "vo_lufs": round(VO_L, 2), "cues": placed}, open(f"{OUT}/cues.json", "w"), indent=1)
