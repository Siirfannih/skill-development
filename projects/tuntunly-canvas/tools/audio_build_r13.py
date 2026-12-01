"""Tuntunly Canvas R13 · audible BGM (-24.3 LUFS), room-tone bersih, plus penebalan SFX event kinetik:
- V01 word-by-word 'Every / strong / idea' lebih terasa (tick + writing crisp)
- V06 'Result' bertenaga (verdict-hit bassdive) & 'AI slop' glitch tajam (glitch-hit + glitch-lag)
- V07 whip-pan sinematik (f672) & V08 N1 live sketch drawing (f770 ketik + f784 kertas-slide)
Pakai: /home/irfan/work/mg-venv/bin/python tools/audio_build_r13.py audio/mix_plan_r13.json
"""
import json, sys, os, numpy as np, soundfile as sf, pyloudnorm as pyln, librosa, scipy.signal as ss
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
FPS = 30
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOTAL_F = 2085
TOTAL = TOTAL_F / FPS
N = int(TOTAL * SR)
VO_FILE = f"{PROJ}/vo/tuntunly_canvas_vo_megan_v5.mp3"
VO_START = 24 / FPS
WORDS = json.load(open(f"{PROJ}/vo/words_v5.json"))["words"]
plan = json.load(open(sys.argv[1]))
OUT = f"{PROJ}/audio/render_r13"
os.makedirs(OUT, exist_ok=True)
meter = pyln.Meter(SR)

X_IRFAN = f"{PROJ}/audio/sfx_irfan/"
X_POOL = f"{PROJ}/audio/sfx/"
X_EPI = "/home/irfan/sfx/Epidemic/"
X_EL_JADI = "/home/irfan/work/skill-development/projects/jadisatu-60s/remotion/sfx-el/"


def load(p, start=0.0, dur=None, tail_ms=18):
    y, _ = librosa.load(p, sr=SR, mono=False, offset=start, duration=dur)
    if y.ndim == 1:
        y = np.stack([y, y]) * 0.70710678
    y = y[:2].copy()
    f0 = min(y.shape[1] // 4, int(0.008 * SR))
    ft = min(y.shape[1] // 3, int(tail_ms / 1000 * SR))
    if f0 > 0:
        y[:, :f0] *= np.linspace(0, 1, f0)
    if ft > 0:
        y[:, -ft:] *= np.cos(np.linspace(0, np.pi / 2, ft))
    return y


def db(g):
    return 10 ** (g / 20)


def lufs(y):
    if y.shape[1] < int(0.42 * SR):
        pad = np.zeros((2, int(0.45 * SR) - y.shape[1]))
        yp = np.concatenate([y, pad], axis=1)
        rms_db = 10 * np.log10(np.mean(y ** 2) + 1e-12) - 0.7
        return max(rms_db, meter.integrated_loudness(yp.T))
    return meter.integrated_loudness(y.T)


def peq(y, f0, gdb, q=1.0):
    w0 = 2 * np.pi * f0 / SR
    A = 10 ** (gdb / 40)
    al = np.sin(w0) / (2 * q)
    cw = np.cos(w0)
    b = [1 + al * A, -2 * cw, 1 - al * A]
    a = [1 + al / A, -2 * cw, 1 - al / A]
    return ss.lfilter(b, a, y, axis=1)


def hpf(y, fc=35.0, order=2):
    sos = ss.butter(order, fc, btype="highpass", fs=SR, output="sos")
    return ss.sosfilt(sos, y, axis=1)


def lpf(y, fc=6000.0, order=2):
    sos = ss.butter(order, fc, btype="lowpass", fs=SR, output="sos")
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

# STRICT 1 FILE -> 1 PILAR MAP:
R = {
    # --- pilar: tick ---
    "kata-tick": [
        (X_EPI + "mekanik/keyboard-apple-key-press-single-d58cda3c.wav", 0.0, 0.16, "single key press clean apple"),
        (X_EPI + "mekanik/led-plastic-button-press-single-ab33e364.wav", 0.0, 0.20, "soft plastic mechanical press"),
        (X_EPI + "mekanik/keyboard-laptop-key-press-single-f94a21b7.wav", 0.0, 0.18, "single laptop key press"),
    ],
    "mekanik-snap": (X_EPI + "mekanik/light-switch-flick-rounded-single-45b2f66a.wav", 0.0, 0.18, "crisp mechanical snap lock"),
    "knob-tick":    (X_EPI + "mekanik/button-tv-knob-channel-631334fa.wav", 0.0, 0.22, "tactile mode toggle tick"),
    "shutter-snap": (X_EPI + "mekanik/camera-sony-alpha-shutter-click-d8dd8d3d.wav", 0.0, 0.24, "magnetic port snap click"),
    "centang":      (X_EPI + "mekanik/camera-sony-alpha-shutter-click-d8dd8d3d.wav", 0.0, 0.22, "crisp single shutter tick"),
    "pop":          (X_POOL + "ui/ep-ui-pops-digital-cute-d04f7b98.wav", 0.0, None, "soft ui pop bubble click"),
    "klik": [
        (X_IRFAN + "enter.mp3", 0.0, None, "crisp UI enter key click"),
        (X_EPI + "mekanik/led-plastic-button-press-single-ab33e364.wav", 0.0, 0.20, "tactile UI button click"),
    ],
    "ketik":        (X_IRFAN + "typing.mp3", 0.42, 0.78, "keyboard typing sequence"),
    "konfirmasi":   (X_IRFAN + "confirm.mp3", 0.0, None, "soft UI confirm ding"),
    "menu":         (X_IRFAN + "menuopen.mp3", 0.0, None, "UI drawer/page open click"),
    "pesan":        (X_IRFAN + "message.mp3", 0.0, None, "UI message toast chime"),
    "notif":        (X_IRFAN + "notif.mp3", 0.0, None, "UI notification chime"),
    "label":        (X_IRFAN + "glasspop.mp3", 0.0, None, "clean glass label pop"),
    "ai-balas":     (X_IRFAN + "respon_ai.mp3", 0.0, 0.65, "kalimba AI response chime"),
    "ai-sukses":    (X_IRFAN + "popup_ai.mp3", 0.0, 0.85, "AI success chime"),

    # --- pilar: transisi ---
    "whoosh-soft":  (X_POOL + "air/designed-whoosh-soft-airy-073cf199_trim.wav", 0.0, 0.50, "soft airy whoosh transition"),
    "whoosh-mid":   (X_POOL + "air/whoosh-mids-16bb9f7c_trim.wav", 0.0, 0.58, "bold mid-presence whoosh transition"),
    "whoosh-wind":  (X_POOL + "air/ep-air-whoosh-wind-a951b5b5_trim.wav", 0.0, 0.52, "sweeping kinetic air whoosh"),
    "whoosh-light": (X_EPI + "air/swoosh-designed-light-c52cf22f.wav", 0.30, 0.52, "light sleek wire/camera swoosh"),
    "variasi":      (X_IRFAN + "variasi.mp3", 0.0, 0.28, "soft slot swap UI scroll"),
    "ting":         (X_IRFAN + "laser.mp3", 0.0, None, "clean glass transition ting"),

    # --- pilar: taktil ---
    "kertas-drop":  (X_EPI + "taktil/paper-letter-drop-on-table-02-cda39aae.wav", 0.04, 0.35, "paper card drop on table"),
    "kertas-slide": (X_POOL + "taktil/paper-sheet-laminated-slide-01-91b5b50b.wav", 0.0, 0.68, "pencil/sketch slide on paper"),
    "cut-kontras":  (X_IRFAN + "cutcontras.mp3", 0.0, None, "clean contrast cut click"),
    "ting-pluck":   (X_EPI + "stab/ping-string-pluck-02-203cc987.wav", 0.0, 0.36, "warm string pluck wire lock"),
    "flash-tone":   (X_EPI + "stab/glockenspiel-single-tone-c3-f93cc6c3.wav", 0.0, 0.55, "crystalline triad chime"),
    "garis-sorot":  (X_EL_JADI + "v17_glide_2.mp3", 0.0, 0.62, "clean tactile pen/highlighter glide"),

    # --- pilar: aksen ---
    "riser-build":  (X_POOL + "riser/ep-riser-short-fast-build-up-f49e5a72_trim.wav", 1.15, 0.85, "short fast suspense riser"),
    "riser-glass":  (X_EPI + "riser/riser-cinematic-reverse-glass-01-e53d5089.wav", 0.0, 0.72, "reverse glass light riser"),
    "render-swell": (X_EPI + "riser/pad-short-warm-low-deep-cc2269a9.wav", 0.30, 0.95, "warm deep progress swell"),
    "verdict-hit":  (X_IRFAN + "bassdive.mp3", 0.0, 0.42, "punchy low-end verdict hit on Result"),
    "slam":         (X_POOL + "impact/ep-impact-crunchy-hits-01-95b31582.wav", 0.0, 0.95, "punchy cinematic impact hit"),
    "glitch-hit":   (X_POOL + "glitch/ep-glitch-transition-glitch-01-11112a76.wav", 0.0, 0.56, "crisp digital glitch hit"),
    "glitch-lag":   (X_POOL + "glitch/ep-glitch-interface-lag-05-f37df555.wav", 0.0, 0.34, "micro UI glitch jitter"),
    "flash-shimmer":(X_EPI + "impact/stinger-aggressive-hard-impact-shimmer-7e9ac634.wav", 0.0, 0.65, "crystalline light flash shimmer burst"),
    "logo":         (X_EPI + "stab/stinger-bass-impact-musical-tone-09-9a006d86.wav", 0.0, 0.88, "warm bass musical tone stinger"),
    "cta-sparkle":  (X_IRFAN + "pembuka.mp3", 0.0, 0.50, "warm crystalline closing sparkle chime"),
}

C = []
def cue(f, peran, pilar, g, align, alasan, sampai_f=None, dur_override=None, tail_ms=80, rate_override=None, lpf_hz=None, speech_duck=None):
    C.append(dict(f=f, peran=peran, pilar=pilar, g=g, align=align, alasan=alasan,
                  sampai_f=sampai_f, dur_override=dur_override, tail_ms=tail_ms,
                  rate_override=rate_override, lpf_hz=lpf_hz, speech_duck=speech_duck))

def K(fs, why, g=-10.8, speech_duck=None):
    for f in fs:
        cue(f, "kata-tick", "tick", g, "onset", why, speech_duck=speech_duck)

# V01 (0-55) — word-by-word Every/strong/idea pen/writing ticks lebih tegas & jelas
cue(2, "mekanik-snap", "tick", -10.5, "onset", "pembuka: artboard FRAME 01 · CANVAS mengunci seketika")
cue(5, "whoosh-light", "transisi", -12.0, "peak", "kursor meluncur menuju titik ketik", sampai_f=19, dur_override=0.38)
cue(19, "klik", "tick", -9.5, "onset", "kursor klik menempatkan caret ketik aktif")
K([24, 33, 43], "kata Every / strong / idea ditulis word-by-word di onset VO", g=-5.8, speech_duck=-0.8)
cue(38, "pop", "tick", -8.0, "onset", "sticky note kuning muncul di huruf s", speech_duck=-1.5)
cue(50, "whoosh-mid", "transisi", -7.5, "peak", "kamera menyelam ke idea melintasi starts", sampai_f=70, dur_override=0.65)

# V02 (55-94)
cue(56, "kata-tick", "tick", -10.0, "onset", "kata starts mendarat di V02")
cue(68, "kata-tick", "tick", -10.0, "onset", "kata messy terungkap di V02")
cue(86, "ting", "transisi", -10.0, "onset", "titik messy membuka mask sketsa (X02)", sampai_f=96)

# V03 (85-178)
cue(91, "kertas-slide", "taktil", -10.5, "onset", "pensil menggambar sketsa cepat di artboard (kertas nyata)", sampai_f=110, dur_override=0.65)
cue(96, "kertas-drop", "taktil", -11.5, "onset", "judul A quick sketch mendarat")
cue(113, "whoosh-soft", "transisi", -7.5, "peak", "morph container F03a artboard ke F03b note", sampai_f=123, dur_override=0.46)
cue(120, "ketik", "tick", -6.5, "onset", "catatan A rough note diketik", sampai_f=138, dur_override=0.62)
cue(144, "whoosh-light", "transisi", -8.0, "peak", "morph container F03b dokumen ke F03c prompt pill", sampai_f=153, dur_override=0.42)
cue(147, "kata-tick", "tick", -10.5, "onset", "judul An empty prompt mendarat")
cue(151, "ketik", "tick", -6.5, "onset", "prompt Make me a launch video diketik", sampai_f=168, dur_override=0.58)
cue(169, "klik", "tick", -9.2, "onset", "tombol kirim prompt ditekan")
cue(176, "whoosh-mid", "transisi", -7.8, "peak", "selam lembut ke cahaya menuju V04", sampai_f=183, dur_override=0.44)

# V04 (178-281)
K([182, 193], "kata Then you / bounce masuk", g=-10.5)
cue(209, "whoosh-wind", "transisi", -7.5, "peak", "seam vertikal ke papan alat Figma", sampai_f=217, dur_override=0.45)
K([213, 219, 230], "kamera fokus five / different / tools", g=-10.2)
for f, why in ((236, "komentar Figma + chip warna muncul"), (248, "toolbar + menu export muncul")):
    cue(f, "pop", "tick", -10.8, "onset", why)
cue(255, "knob-tick", "tick", -10.8, "onset", "logo alat gelombang 1 masuk")
cue(265, "knob-tick", "tick", -10.8, "onset", "logo alat gelombang 2 masuk")
cue(276, "whoosh-mid", "transisi", -7.5, "peak", "pan ke kanvas gelap F06a", sampai_f=284, dur_override=0.48)

# V05 (281-495)
for f in (285, 307, 319):
    cue(f, "kertas-drop", "taktil", -10.5, "onset", "kartu sticky jatuh menumpuk (kertas nyata)")
cue(332, "pop", "tick", -10.8, "onset", "kartu samping masuk (1)")
cue(344, "pop", "tick", -10.8, "onset", "kartu samping masuk (2)")
K([338, 351, 371], "kata pile / disconnected / boxes muncul", g=-10.5)
cue(355, "cut-kontras", "taktil", -10.5, "onset", "konektor ditarik lalu terputus", sampai_f=368)
cue(393, "whoosh-soft", "transisi", -7.2, "peak", "whip tumpukan kartu ke Dark Mode Claude", sampai_f=401, dur_override=0.48)
cue(399, "pop", "tick", -10.8, "onset", "pesan user muncul di chat Claude")
cue(406, "ai-balas", "tick", -10.5, "onset", "balasan Claude muncul", sampai_f=425, dur_override=0.65)
cue(414, "ai-sukses", "tick", -10.8, "onset", "pratinjau video AI muncul", sampai_f=434, dur_override=0.68)
cue(437, "klik", "tick", -9.2, "onset", "kursor tekan tombol play video slop")
cue(490, "riser-build", "aksen", -8.8, "peak", "push-through menuju vonis Result", sampai_f=495, dur_override=0.72)

# V06 (495-618) — R13: Result verdict punch + glitch AI slop bertenaga!
cue(496, "verdict-hit", "aksen", -5.5, "onset", "vonis Result menghantam tegas", sampai_f=509, dur_override=0.42, tail_ms=110, lpf_hz=3200)
cue(511, "slam", "aksen", -6.5, "onset", "kata AI slop menghantam", sampai_f=540, dur_override=0.95, tail_ms=220)
cue(515, "glitch-hit", "aksen", -4.5, "onset", "glitch RGB split AI slop terasa kuat (tanpa lag ekstra agar <=5 non-tick/2s)", sampai_f=539, dur_override=0.68, lpf_hz=7400)
cue(533, "pop", "tick", -10.8, "onset", "kolase slop + stiker masuk (2)")
cue(545, "whoosh-mid", "transisi", -7.5, "peak", "dolly menuju Your tools don't speak the same language", sampai_f=554, dur_override=0.48)
K([558, 568, 575, 585, 592], "kalimat tools don't speak the same language sinkron", g=-10.8)
cue(597, "riser-glass", "aksen", -9.2, "peak", "reverse glass riser menuju merge kilat", sampai_f=613, dur_override=0.60, lpf_hz=5800)
cue(612, "flash-shimmer", "aksen", -8.2, "onset", "burst cahaya kilat bintang Figma x Video", sampai_f=626, dur_override=0.52, lpf_hz=4200, tail_ms=150)

# V07 (618-768) — R13: whip-pan sinematik (f672), klik Add a note (f724), buka halaman langsung (f729)
cue(621, "ketik", "tick", -6.5, "onset", "Meet Tuntunly Canvas diketik (local 3..27)", sampai_f=645, dur_override=0.82)
cue(628, "pop", "tick", -10.8, "onset", "Buddy muncul di lockup")
cue(658, "konfirmasi", "tick", -10.0, "onset", "kursor klik kata Canvas")
cue(672, "whoosh-soft", "transisi", -6.8, "peak", "whip-pan kamera sinematik ke shell UI Tuntunly (tanpa slide PPT/fade)", sampai_f=682, dur_override=0.44)
cue(724, "klik", "tick", -8.8, "onset", "klik taktil + Add a note (local 107)")
cue(729, "menu", "tick", -9.2, "onset", "halaman kanvas kosong baru terbuka langsung (local 110)")

# V08 (768-1526) — R13: progressive writing + sketch drawing pada N1 (f770 & f786), plus R12 fixes
cue(770, "ketik", "tick", -7.5, "onset", "Every strong idea ditulis progresif di node Sketch (local 2..24)", sampai_f=792, dur_override=0.72)
cue(786, "kertas-slide", "taktil", -9.2, "onset", "coretan pensil & garis sketsa digambar live di node Sketch (local 18..48)", sampai_f=816, dur_override=0.95)
cue(823, "shutter-snap", "tick", -9.2, "onset", "klik port keluar node Sketch")
cue(834, "whoosh-light", "transisi", -8.5, "peak", "kabel elastis ditarik ke node Design", sampai_f=843, dur_override=0.48)
cue(842, "ting-pluck", "taktil", -10.8, "onset", "node Design muncul & kabel terkunci (nada 1)", sampai_f=854, rate_override=0.98)
cue(872, "whoosh-light", "transisi", -8.5, "peak", "kabel elastis ditarik ke node Storyboard", sampai_f=881, dur_override=0.48)
cue(880, "ting-pluck", "taktil", -10.5, "onset", "node Storyboard muncul & kabel terkunci (nada 2)", sampai_f=892, rate_override=1.02)
cue(917, "whoosh-light", "transisi", -8.5, "peak", "kabel elastis ditarik ke node Video", sampai_f=926, dur_override=0.48)
cue(925, "ting-pluck", "taktil", -10.2, "onset", "node Video muncul & kabel terkunci (nada 3)", sampai_f=936, rate_override=1.05)
cue(930, "ai-sukses", "tick", -10.0, "onset", "render node Video 100% selesai", sampai_f=955, dur_override=0.84)
cue(962, "menu", "tick", -8.8, "onset", "drawer Connect AI / MCP terbuka")
cue(965, "whoosh-light", "transisi", -10.5, "peak", "kamera pan ke drawer Connect AI / MCP", sampai_f=982, dur_override=0.46)
cue(1010, "garis-sorot", "taktil", -7.5, "onset", "garis sorot lengkung SVG 'you already pay for' digores", sampai_f=1044, dur_override=0.60)
cue(1054, "klik", "tick", -9.0, "onset", "klik Connect Claude")
cue(1060, "flash-tone", "taktil", -13.2, "onset", "Claude terhubung (triad nada C)", sampai_f=1075, rate_override=0.98, tail_ms=100, lpf_hz=3000)
cue(1085, "klik", "tick", -9.0, "onset", "klik Connect ChatGPT")
cue(1091, "flash-tone", "taktil", -13.2, "onset", "ChatGPT terhubung (triad nada D)", sampai_f=1106, rate_override=1.015, tail_ms=100, lpf_hz=3000)
cue(1116, "klik", "tick", -9.0, "onset", "klik Connect coding agent")
cue(1122, "flash-tone", "taktil", -13.0, "onset", "coding agent terhubung (triad nada E)", sampai_f=1138, rate_override=1.05, tail_ms=100, lpf_hz=3000)
cue(1164, "notif", "tick", -9.8, "onset", "URL MCP menyala: 3 connected")
cue(1174, "whoosh-mid", "transisi", -7.8, "peak", "kamera pan keluar drawer menuju Storyboard Frame 01", sampai_f=1185, dur_override=0.48)
cue(1196, "klik", "tick", -8.8, "onset", "klik Copy as a prompt (local 428)")
cue(1200, "pesan", "tick", -10.0, "onset", "toast Prompt + 2 notes copied muncul")
cue(1226, "whoosh-soft", "transisi", -7.5, "peak", "kamera bergeser ke kiri menampakkan chat Claude (local 458)", sampai_f=1238, dur_override=0.50)
cue(1234, "pop", "tick", -10.5, "onset", "prompt ditempel ke composer claude.ai (local 466)")
cue(1240, "klik", "tick", -9.0, "onset", "kursor tekan tombol kirim Claude (local 472)")
cue(1254, "ai-balas", "tick", -10.0, "onset", "Claude memanggil tuntunly_mcp dan merevisi Frame 01", sampai_f=1274, dur_override=0.62)
cue(1260, "label", "tick", -10.0, "onset", "pill No extra AI subscription di papan Tuntunly")
cue(1310, "label", "tick", -10.0, "onset", "pill 0% token markup di papan Tuntunly")
cue(1352, "menu", "tick", -9.5, "onset", "panel Inspektor Design Rules & Taste Gates membuka")
for idx_r, f in enumerate((1363, 1372, 1381, 1390)):
    cue(f, "centang", "tick", -10.0, "onset", "aturan desain tercentang", rate_override=[0.96, 0.99, 1.02, 1.05][idx_r])
cue(1396, "klik", "tick", -9.0, "onset", "klik Review with AI")
for idx_g, f in enumerate((1414, 1423, 1432, 1444)):
    cue(f, "centang", "tick", -10.0, "onset", "taste gate tercentang", rate_override=[0.96, 0.99, 1.02, 1.05][idx_g])
cue(1454, "ai-sukses", "tick", -9.8, "onset", "Taste gates 12/12 PASS", sampai_f=1475, dur_override=0.70)
cue(1476, "whoosh-light", "transisi", -8.2, "peak", "kamera mundur mengungkap ruang kerja & You · director", sampai_f=1489, dur_override=0.52)
cue(1494, "klik", "tick", -9.0, "onset", "klik Approve")
cue(1502, "konfirmasi", "tick", -9.8, "onset", "status Approved (reward chime)")
cue(1522, "whoosh-wind", "transisi", -7.2, "peak", "whip ke Your process V09", sampai_f=1531, dur_override=0.48)

# V09 (1526-1756)
cue(1528, "kata-tick", "tick", -10.5, "onset", "Your process muncul")
cue(1568, "kata-tick", "tick", -10.5, "onset", "kata berganti Your iterations")
cue(1572, "klik", "tick", -8.8, "onset", "klik tepat tombol Semibold di Style widget")
cue(1576, "knob-tick", "tick", -10.5, "onset", "strip versi v1/v2 muncul")
cue(1583, "knob-tick", "tick", -10.5, "onset", "strip versi v3 aktif")
cue(1608, "klik", "tick", -8.8, "onset", "klik tepat pill Focus di Style widget")
cue(1612, "kata-tick", "tick", -10.5, "onset", "kata berganti Your control + kotak seleksi")
cue(1642, "klik", "tick", -8.8, "onset", "klik tepat toggle Export menuju workspace")
cue(1666, "whoosh-mid", "transisi", -7.6, "peak", "kamera mundur mengungkap 4 kartu workspace", sampai_f=1686, dur_override=0.62)
cue(1702, "klik", "tick", -8.8, "onset", "klik tombol Render")
cue(1706, "render-swell", "aksen", -9.0, "onset", "progres render berjalan 0->100%", sampai_f=1733, dur_override=0.92, tail_ms=130)
cue(1733, "ai-sukses", "tick", -9.8, "onset", "render selesai Ready", sampai_f=1749, dur_override=0.54)
cue(1748, "whoosh-soft", "transisi", -7.2, "peak", "push-through ke thumbnail render V10", sampai_f=1761, dur_override=0.50)

# V10 (1756-2085)
cue(1758, "kata-tick", "tick", -10.5, "onset", "A canvas for mendarat")
cue(1772, "variasi", "transisi", -11.2, "onset", "kolom kata persona membuka", sampai_f=1780, dur_override=0.28)
K([1780, 1800, 1835, 1849], "kata persona builders / educators / students / anyone", g=-10.5)
cue(1873, "logo", "aksen", -8.5, "onset", "Buddy + wordmark Tuntunly mendarat", sampai_f=1899, dur_override=0.86, tail_ms=240)
cue(1905, "variasi", "transisi", -12.0, "onset", "slot swap logo keluar -> tagline masuk", sampai_f=1914, dur_override=0.28)
K([1909, 1929, 1946, 1956], "tagline The / behind / best / work mengikuti VO", g=-10.8)
cue(1969, "variasi", "transisi", -11.5, "onset", "slot swap tagline keluar -> CTA masuk", sampai_f=1978, dur_override=0.28)
cue(1975, "pop", "tick", -10.8, "onset", "pil tuntunly.com muncul")
cue(2012, "klik", "tick", -8.8, "onset", "kursor klik tuntunly.com")
cue(2024, "cta-sparkle", "aksen", -9.0, "onset", "chime sparkle penutup setelah klik CTA", sampai_f=2040, dur_override=0.48, tail_ms=140)

PK_REL = {"tick": -6.0, "taktil": -6.0, "transisi": -5.5, "aksen": -3.5}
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

b26 = ss.butter(4, [2000, 6000], "band", fs=SR, output="sos")
vo_mono = stem_vo.mean(axis=0)
v26 = ss.sosfilt(b26, vo_mono)
w16 = int(0.16 * SR)
vref_26 = np.percentile([10 * np.log10(np.mean(v26[i:i + w16] ** 2) + 1e-14) for i in range(0, N - w16, w16)
                         if 10 * np.log10(np.mean(vo_mono[i:i + w16] ** 2) + 1e-14) > 10 * np.log10(np.mean(vo_mono ** 2) + 1e-14) - 12], 90)

stem_mu = np.zeros((2, N))
for i, m in enumerate(plan["music"]):
    y = load(m["file"])
    y = hpf(y, fc=35.0, order=2)
    for f0, gdb, q in m.get("eq", [[2400, -3.0, 1.0]]):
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
    corr = np.clip(target_rms / (rms_curve + 1e-9), db(-2.5), db(2.5))
    corr = uniform_filter1d(corr, size=int(1.0 * SR))
    seg *= corr

    seg = seg * db(VO_L + m.get("db", -6.2) - lufs(seg))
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
env = uniform_filter1d(np.where(gap_la, plan.get("duck_db", -3.5), 0.0), size=int(0.28 * SR))

swell_db = np.zeros(N)
for sw in plan.get("swells", []):
    i0 = int(sw["from"] * SR)
    ip = int(sw["peak"] * SR)
    i1 = min(N, int(sw["to"] * SR))
    b_db = sw["boost_db"]
    if ip > i0:
        swell_db[i0:ip] = np.maximum(swell_db[i0:ip], b_db * 0.5 * (1 - np.cos(np.linspace(0, np.pi, ip - i0))))
    if i1 > ip:
        swell_db[ip:i1] = np.maximum(swell_db[ip:i1], b_db * 0.5 * (1 + np.cos(np.linspace(0, np.pi, i1 - ip))))

stem_mu *= db(env + swell_db)
fo = int(1.0 * SR)
stem_mu[:, -fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))

hp_ph = ss.butter(4, 320, "high", fs=SR, output="sos")
lpf_ph = ss.butter(2, 11000, "low", fs=SR, output="sos")
ph = lambda x: ss.sosfilt(lpf_ph, ss.sosfilt(hp_ph, x))
pv_ph = ph(vo_mono)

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
    key = (fp, st, du, c["tail_ms"], c["lpf_hz"])
    if key not in POOL:
        y0 = load(fp, st, du, tail_ms=c["tail_ms"])
        if c["lpf_hz"] is not None:
            y0 = lpf(y0, fc=c["lpf_hz"], order=2)
        POOL[key] = y0
    y = POOL[key]

    rate = c["rate_override"] if c["rate_override"] is not None else ([1.0, 0.97, 1.03][k % 3] if c["pilar"] == "tick" else 1.0)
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
        sd = c["speech_duck"] if c["speech_duck"] is not None else plan.get("sfx_speech_db", -3.5)
        seg = seg * db(sd)

    if s0 < 0:
        seg = seg[:, -s0:]
        s0 = 0
    e0 = min(N, s0 + seg.shape[1])
    seg = seg[:, : e0 - s0]

    i_w = int(max(0, t - 0.02) * SR)
    j_w = min(N, i_w + w16)
    seg_m = seg.mean(axis=0)
    loc_buf = np.zeros(j_w - i_w)
    ov_a = max(s0, i_w); ov_b = min(e0, j_w)
    if ov_b > ov_a:
        loc_buf[ov_a - i_w:ov_b - i_w] = seg_m[ov_a - s0:ov_b - s0]
    seg_ph = ph(loc_buf)
    sfx_l = 10 * np.log10(np.mean(seg_ph ** 2) + 1e-14)
    vo_l = 10 * np.log10(np.mean(pv_ph[i_w:j_w] ** 2) + 1e-14)
    if sfx_l > vo_l - 3.0 and (ov_b - ov_a) > 0:
        seg = seg * db((vo_l - 3.0) - sfx_l)

    loc_chk = np.zeros(j_w - i_w)
    if ov_b > ov_a:
        loc_chk[ov_a - i_w:ov_b - i_w] = seg.mean(axis=0)[ov_a - s0:ov_b - s0]
    chk_26 = 10 * np.log10(np.mean(ss.sosfilt(b26, loc_chk) ** 2) + 1e-14)
    if chk_26 > vref_26 - 2.2:
        seg = seg * db((vref_26 - 2.2) - chk_26)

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

if plan.get("bed"):
    b = load(plan["bed"])
    b = hpf(b, fc=plan.get("bed_hp_hz", 160.0), order=2)
    b = lpf(b, fc=3500.0, order=2)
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
    bb *= db(plan.get("bed_lufs", -44.0) - lufs(bb))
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
        db_rel_vo=round(plan.get("bed_lufs", -44.0) - VO_L, 1),
        alasan="room tone studio ultra-halus tanpa crackle/mesin (Lantai 5 Pilar)",
        dengar="clean low-level studio room tone (Freesound 625771)",
    ))

bp = ss.butter(4, [300, 4000], "band", fs=SR, output="sos")
sv = ss.sosfilt(bp, vo_mono)
vo_all_db = 10 * np.log10(np.mean(vo_mono ** 2) + 1e-14)
w500 = SR // 2
pocket_db = np.zeros(N)
mu_mono = stem_mu.mean(axis=0)
sx_mono = stem_sfx.mean(axis=0)
so = ss.sosfilt(bp, mu_mono + sx_mono)
max_dip_mu = float(plan.get("max_music_pocket_dip_db", 1.5))
for i in range(0, N - w500, w500):
    if 10 * np.log10(np.mean(vo_mono[i:i + w500] ** 2) + 1e-14) > vo_all_db - 12:
        snr = 10 * np.log10(np.mean(sv[i:i + w500] ** 2) + 1e-14) - 10 * np.log10(np.mean(so[i:i + w500] ** 2) + 1e-14)
        if snr < 8.5:
            dip = min(max_dip_mu, 8.8 - snr)
            pocket_db[i:i + w500] = np.minimum(pocket_db[i:i + w500], -dip)
pocket_env = db(uniform_filter1d(pocket_db, size=int(0.22 * SR)))
stem_mu *= pocket_env

so2 = ss.sosfilt(bp, stem_mu.mean(axis=0) + sx_mono)
sfx_pocket_db = np.zeros(N)
for i in range(0, N - w500, w500):
    if 10 * np.log10(np.mean(vo_mono[i:i + w500] ** 2) + 1e-14) > vo_all_db - 12:
        snr2 = 10 * np.log10(np.mean(sv[i:i + w500] ** 2) + 1e-14) - 10 * np.log10(np.mean(so2[i:i + w500] ** 2) + 1e-14)
        if snr2 < 9.5:
            dip_sfx = min(6.0, 9.8 - snr2)
            sfx_pocket_db[i:i + w500] = np.minimum(sfx_pocket_db[i:i + w500], -dip_sfx)
sfx_pocket_env = db(uniform_filter1d(sfx_pocket_db, size=int(0.14 * SR)))
stem_sfx *= sfx_pocket_env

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
