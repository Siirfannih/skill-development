"""v16 audio QA: does every SFX survive a phone speaker at 20 / 50 / 100 % volume, is the VO always clear,
is any SFX harsh (2–6 kHz), AND is musical BGM genuinely audible (not buried, muted, sub-only, noise-only, or quieter than SFX)?
Uses render/mix.wav + stems + render/cues.json.

Phone model: mono, 4th-order HPF 320 Hz (small speakers reproduce almost nothing below), LPF 11 kHz.
Volume: 100 % = 0 dB, 50 % = −12 dB, 20 % = −26 dB (typical phone volume curve). Calibration: a −14 LUFS film at 100 %
≈ 78 dB SPL at 30 cm → SPL ≈ LUFS + 92 + gain.
An SFX cue counts as audible when, in its 160 ms window on the phone model,
  (a) it is no more than 6 dB under the music and 15 dB under a word at that moment (masking), and
  (b) its own level is ≥ 30 dB SPL (quiet-room threshold for a short mid-band sound).
Usage: python3 audio_phone.py --root <folder> [--list] [--fix] [--gate] [--tanpa-musik]
  --gate: keluar 1 bila ada SFX harsh (> 0), median VO clarity < 8 dB, atau BGM hilang/tenggelam/kalah oleh SFX
          (dipanggil render.sh final / gerbang_produksi.sh). Tanpa --gate hanya laporan.
  --tanpa-musik: lewati cek keberadaan BGM untuk proyek yang memang sengaja tanpa musik.
  <folder> berisi stem_vo.wav, stem_music.wav, stem_sfx.wav, mix.wav, cues.json (list {t, peran|kind, alasan|visual}).
  Tanpa --root: $MG_ROOT/render (cara lama)."""
import json, os as _os, sys, numpy as np, soundfile as sf, scipy.signal as ss

try:
    import pyloudnorm as pyln
except Exception:
    pyln = None

args = sys.argv[1:]
TANPA_MUSIK = '--tanpa-musik' in args
if '--root' in args:
    ROOT = args[args.index('--root') + 1]
elif _os.environ.get('MG_ROOT'):
    ROOT = _os.environ['MG_ROOT'] + '/render'
else:
    raise SystemExit("FAIL: beri --root <folder> (berisi stem_vo.wav, stem_music.wav, stem_sfx.wav, mix.wav, cues.json) atau set MG_ROOT")

_need = [f for f in ('stem_vo.wav', 'stem_music.wav', 'stem_sfx.wav', 'mix.wav', 'cues.json') if not _os.path.exists(f'{ROOT}/{f}')]
if _need:
    raise SystemExit(f"FAIL: file tidak ada di {ROOT}: {', '.join(_need)} (tulis stem terpisah saat mix)")

SR = 48000
def mono(x): return x.mean(1) if x.ndim > 1 else x
vo = mono(sf.read(f'{ROOT}/stem_vo.wav')[0])
mu = mono(sf.read(f'{ROOT}/stem_music.wav')[0])
fx = mono(sf.read(f'{ROOT}/stem_sfx.wav')[0])
mix = mono(sf.read(f'{ROOT}/mix.wav')[0])
n = min(len(vo), len(mu), len(fx), len(mix))
vo, mu, fx, mix = vo[:n], mu[:n], fx[:n], mix[:n]

# stems are pre-master: find the master gain that maps stems to the delivered mix
g = np.sqrt(np.mean(mix ** 2)) / np.sqrt(np.mean((vo + mu + fx) ** 2) + 1e-12)
vo, mu, fx = vo * g, mu * g, fx * g

hp = ss.butter(4, 320, 'high', fs=SR, output='sos')
lpf = ss.butter(2, 11000, 'low', fs=SR, output='sos')
ph = lambda x: ss.sosfilt(lpf, ss.sosfilt(hp, x))
pv, pm, pf = ph(vo), ph(mu), ph(fx)

db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-14)

def measure_lufs(x):
    if pyln is not None and len(x) >= int(0.45 * SR):
        try:
            v = float(pyln.Meter(SR).integrated_loudness(x.astype(np.float64)))
            if np.isfinite(v):
                return v
        except Exception:
            pass
    return float(db(x))

def spectral_flatness_med(x):
    if np.sqrt(np.mean(x ** 2)) < 1e-6 or len(x) < 2048:
        return 0.0
    _, _, Zxx = ss.stft(x, fs=SR, nperseg=2048, noverlap=1024)
    P = np.abs(Zxx) ** 2 + 1e-20
    frame_e = P.sum(axis=0)
    act = frame_e > np.max(frame_e) * 1e-3
    if not np.any(act):
        return 0.0
    P_act = P[:, act]
    gmean = np.exp(np.mean(np.log(P_act), axis=0))
    amean = np.mean(P_act, axis=0)
    return float(np.median(gmean / (amean + 1e-20)))

with open(f'{ROOT}/cues.json', encoding='utf-8') as fh:
    cues = json.load(fh)
cues = cues.get('cues') or cues.get('placed') or [] if isinstance(cues, dict) else cues
for c in cues:
    c.setdefault('kind', c.get('peran', '?'))
    c.setdefault('visual', c.get('alasan', ''))

VOL = {'100%': 0, '50%': -12, '20%': -26}
res = {v: [] for v in VOL}
for c in cues:
    i = int(max(0, c['t'] - 0.02) * SR)
    j = min(n, i + int(0.16 * SR))
    if j <= i:
        continue
    sfx_l = db(pf[i:j]); mask = db(pm[i:j]); mvo = db(pv[i:j])
    for v, gdb in VOL.items():
        spl = sfx_l + 92 + gdb + (-14 - db(mix))
        ok = (sfx_l - mask >= -6) and (sfx_l - mvo >= -15) and (spl >= 30)
        res[v].append((ok, round(sfx_l - mask, 1), round(spl, 1), c))

fixf = f'{ROOT}/cue_gain.json' if '--root' in args else f'{ROOT}/../tools/cue_gain.json'
fix = json.load(open(fixf)) if _os.path.exists(fixf) else {}
if '--fix' in args:
    for ok, d, spl, c in res['20%']:
        if not ok:
            key = f"{c['t']:.4f}|{c['kind']}"
            need = max(30 - spl, -6 - d, 0) + 1.5
            fix[key] = round(min(8.0, fix.get(key, 0) + min(need, 4.0)), 1)
    json.dump(fix, open(fixf, 'w'), indent=0)
    print('cue gain fixes:', len(fix))

for v in VOL:
    bad = [r for r in res[v] if not r[0]]
    print(f'{v:>4}: {len(res[v]) - len(bad)}/{len(res[v])} SFX audible on a phone speaker')
    if '--list' in args and v == '20%':
        for ok, d, spl, c in bad:
            print(f'     {c["t"]:6.2f}s {c["kind"]:9} {d:+5.1f} dB vs bed, {spl:4.1f} dB SPL  {c["visual"][:60]}')

# VO clarity: speech band 300–4 kHz, VO vs everything else, 0.5 s windows where VO is talking
bp = ss.butter(4, [300, 4000], 'band', fs=SR, output='sos')
sv, so = ss.sosfilt(bp, vo), ss.sosfilt(bp, mu + fx)
w = SR // 2; snr = []
for i in range(0, n - w, w):
    if db(vo[i:i + w]) > db(vo) - 12:
        snr.append((i / SR, db(sv[i:i + w]) - db(so[i:i + w])))
s_ = np.array([x[1] for x in snr])
if not len(s_):
    print('VO clarity: tidak ada jendela bicara di stem_vo.wav (stem kosong atau terlalu pendek)')
    if '--gate' in args:
        print('GERBANG audio_phone: GAGAL (VO tidak terukur)')
        sys.exit(1)
    sys.exit(0)

print(f'VO clarity (speech band, VO vs bed while talking): median {np.median(s_):.1f} dB, worst {s_.min():.1f} dB at {snr[int(np.argmin(s_))][0]:.1f}s, windows < 8 dB: {(s_ < 8).sum()}')
if '--list' in args:
    for t, v_ in snr:
        if v_ < 8:
            print(f'     {t:6.1f}s VO only {v_:+.1f} dB above bed')

# harshness: per SFX cue, share of 2–6 kHz energy and its level against the mix
b26 = ss.butter(4, [2000, 6000], 'band', fs=SR, output='sos')
f26 = ss.sosfilt(b26, fx); v26 = ss.sosfilt(b26, vo); w16 = int(0.16 * SR)
vref_list = [db(v26[i:i + w16]) for i in range(0, max(1, n - w16), w16) if db(vo[i:i + w16]) > db(vo) - 12]
vref = np.percentile(vref_list, 90) if vref_list else -99.0
harsh = []
for c in cues:
    i = int(max(0, c['t'] - 0.02) * SR)
    j = min(n, i + w16)
    if j <= i:
        continue
    over = db(f26[i:j]) - vref
    if over > 0:
        harsh.append((c['t'], c['kind'], round(over, 1), c['visual'][:50]))
print(f'harsh SFX (louder in 2–6 kHz than the voice\'s own 90th-percentile presence): {len(harsh)}')
for h in harsh:
    print('    ', h)

# BGM presence & balance (integrated loudness normalized to -14.9 LUFS speech reference + phone band + active windows)
vo_lufs = measure_lufs(vo)
mu_lufs = measure_lufs(mu)
fx_lufs = measure_lufs(fx)
vo_norm_shift = -14.9 - vo_lufs
mu_norm = mu_lufs + vo_norm_shift
fx_norm = fx_lufs + vo_norm_shift
mu_rel_vo = mu_lufs - vo_lufs
sfx_vs_mu = fx_lufs - mu_lufs
phone_mu_vs_vo = db(pm) - db(pv)
mu_flat = spectral_flatness_med(mu)

w1s = SR
act_mu_diffs = []
for i in range(0, n - w1s + 1, w1s):
    if db(vo[i:i + w1s]) > db(vo) - 14:
        act_mu_diffs.append(db(mu[i:i + w1s]) - db(vo[i:i + w1s]))
silent_mu_win = sum(1 for d_m in act_mu_diffs if d_m < -20.0)
silent_mu_pct = (100.0 * silent_mu_win / len(act_mu_diffs)) if act_mu_diffs else 0.0

print(
    f'BGM presence: stem_music {mu_norm:.1f} LUFS ({mu_rel_vo:+.1f} dB rel VO), '
    f'stem_sfx {fx_norm:.1f} LUFS (sfx-mu {sfx_vs_mu:+.1f} LU), '
    f'phone_mu_vs_vo {phone_mu_vs_vo:+.1f} dB, '
    f'silent_win {silent_mu_win}/{len(act_mu_diffs)} ({silent_mu_pct:.0f}%), '
    f'flatness {mu_flat:.4f}'
)

if '--gate' in args:
    med = float(np.median(s_))
    alasan = []
    if harsh:
        alasan.append(f'{len(harsh)} SFX harsh (harus 0)')
    if med < 8:
        alasan.append(f'median VO clarity {med:.1f} dB (minimal 8)')
    if not TANPA_MUSIK:
        if mu_norm < -28.0 or mu_rel_vo < -13.0:
            alasan.append(f'BGM hilang/terlalu pelan ({mu_norm:.1f} LUFS / {mu_rel_vo:+.1f} dB rel VO; minimal -28.0 LUFS & >= -13.0 dB rel VO)')
        if sfx_vs_mu > 0.5:
            alasan.append(f'SFX lebih keras dari musik ({fx_norm:.1f} vs {mu_norm:.1f} LUFS; sfx-mu {sfx_vs_mu:+.1f} LU > +0.5)')
        if phone_mu_vs_vo < -22.0:
            alasan.append(f'BGM mati di pita speaker HP 320-11kHz ({phone_mu_vs_vo:+.1f} dB rel VO < -22.0 dB)')
        if act_mu_diffs and silent_mu_pct > 25.0:
            alasan.append(f'BGM bolong di {silent_mu_win}/{len(act_mu_diffs)} jendela bicara ({silent_mu_pct:.0f}% > 25%)')
        if np.sqrt(np.mean(mu ** 2)) > 1e-6 and mu_flat > 0.25:
            alasan.append(f'isi stem_music menyerupai bising datar (flatness {mu_flat:.3f} > 0.25)')
    print('GERBANG audio_phone: ' + ('GAGAL: ' + '; '.join(alasan) if alasan else f'LULUS (harsh 0, median VO clarity {med:.1f} dB, BGM {mu_norm:.1f} LUFS, sfx-mu {sfx_vs_mu:+.1f} LU)'))
    sys.exit(1 if alasan else 0)
