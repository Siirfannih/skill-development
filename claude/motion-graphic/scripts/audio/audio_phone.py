"""DEPRECATED (references/audio-editor.md §5; KEPUTUSAN #10: audio tidak diuji di HP; pakai scripts/gerbang/g01_g10_audio.py). v16 audio QA: does every SFX survive a phone speaker at 20 / 50 / 100 % volume, is the VO always clear,
and is any SFX harsh (2–6 kHz)?  Uses render/mix.wav + stems + render/cues.json.

Phone model: mono, 4th-order HPF 320 Hz (small speakers reproduce almost nothing below), LPF 11 kHz.
Volume: 100 % = 0 dB, 50 % = −12 dB, 20 % = −26 dB (typical phone volume curve). Calibration: a −14 LUFS film at 100 %
≈ 78 dB SPL at 30 cm → SPL ≈ LUFS + 92 + gain.
An SFX cue counts as audible when, in its 160 ms window on the phone model,
  (a) it is no more than 6 dB under the music and 15 dB under a word at that moment (masking), and
  (b) its own level is ≥ 30 dB SPL (quiet-room threshold for a short mid-band sound).
Usage: python3 audio_phone.py --root <folder> [--list] [--fix] [--gate]
  --gate: keluar 1 bila ada SFX harsh (> 0), median VO clarity < 8 dB, atau mix_check.py gagal (musik tak terdengar, lantai bising VO,
          bed tanpa izin, whoosh mendadak/terlalu keras; tambah --izinkan-bed bila pemilik memintanya). Dipanggil render.sh final. Tanpa --gate hanya laporan.
  <folder> berisi stem_vo.wav, stem_music.wav, stem_sfx.wav, mix.wav, cues.json (list {t, peran|kind, alasan|visual}).
  Tanpa --root: $MG_ROOT/render (cara lama)."""
import json, sys, numpy as np, soundfile as sf, scipy.signal as ss

import os as _os
if '--root' in sys.argv:
    ROOT = sys.argv[sys.argv.index('--root') + 1]
elif _os.environ.get('MG_ROOT'):
    ROOT = _os.environ['MG_ROOT'] + '/render'
else:
    raise SystemExit("FAIL: beri --root <folder> (berisi stem_vo.wav, stem_music.wav, stem_sfx.wav, mix.wav, cues.json) atau set MG_ROOT")
_need = [f for f in ('stem_vo.wav', 'stem_music.wav', 'stem_sfx.wav', 'mix.wav', 'cues.json') if not _os.path.exists(f'{ROOT}/{f}')]
if _need:
    raise SystemExit(f"FAIL: file tidak ada di {ROOT}: {', '.join(_need)} (tulis stem terpisah saat mix)")
SR = 48000
def mono(x): return x.mean(1) if x.ndim > 1 else x
vo = mono(sf.read(f'{ROOT}/stem_vo.wav')[0]); mu = mono(sf.read(f'{ROOT}/stem_music.wav')[0]); fx = mono(sf.read(f'{ROOT}/stem_sfx.wav')[0])
mix = mono(sf.read(f'{ROOT}/mix.wav')[0])
n = min(len(vo), len(mu), len(fx), len(mix)); vo, mu, fx, mix = vo[:n], mu[:n], fx[:n], mix[:n]
# stems are pre-master: find the master gain that maps stems to the delivered mix
g = np.sqrt(np.mean(mix ** 2)) / np.sqrt(np.mean((vo + mu + fx) ** 2) + 1e-12)
vo, mu, fx = vo * g, mu * g, fx * g * 1.0
hp = ss.butter(4, 320, 'high', fs=SR, output='sos'); lpf = ss.butter(2, 11000, 'low', fs=SR, output='sos')
ph = lambda x: ss.sosfilt(lpf, ss.sosfilt(hp, x))
pv, pm, pf = ph(vo), ph(mu), ph(fx)
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-14)
# K-weighting-ish offset: −14 LUFS mix ≈ −14 dBFS RMS-equivalent here; good enough for a relative check
CAL = 92 - 14 - db(mix) - 14  # maps full-scale RMS of this mix to its LUFS-ish level
cues = json.load(open(f'{ROOT}/cues.json'))
cues = cues.get('cues') or cues.get('placed') or [] if isinstance(cues, dict) else cues
# cue tanpa 't' angka tidak bisa diukur di sini; mix_check.py (jalur --gate) melaporkannya dengan pesan rapi
cues = [c for c in cues if isinstance(c, dict) and isinstance(c.get('t'), (int, float)) and not isinstance(c.get('t'), bool) and np.isfinite(c['t'])]
for c in cues:
    c.setdefault('kind', c.get('peran', '?')); c.setdefault('visual', c.get('alasan', ''))
VOL = {'100%': 0, '50%': -12, '20%': -26}
res = {v: [] for v in VOL}
for c in cues:
    i = int(max(0, c['t'] - 0.02) * SR); j = i + int(0.16 * SR)
    sfx_l = db(pf[i:j]); mask = db(pm[i:j]); mvo = db(pv[i:j])
    for v, gdb in VOL.items():
        spl = sfx_l + 92 + gdb + (-14 - db(mix))   # level relative to the −14 LUFS master
        # audible: within 6 dB of the music, not buried >15 dB under a word, and ≥ 30 dB SPL
        ok = (sfx_l - mask >= -6) and (sfx_l - mvo >= -15) and (spl >= 30)
        res[v].append((ok, round(sfx_l - mask, 1), round(spl, 1), c))
import os
fixf = f'{ROOT}/cue_gain.json' if '--root' in sys.argv else f'{ROOT}/../tools/cue_gain.json'
fix = json.load(open(fixf)) if os.path.exists(fixf) else {}
if '--fix' in sys.argv:
    for ok, d, spl, c in res['20%']:
        if not ok:
            key = f"{c['t']:.4f}|{c['kind']}"
            need = max(30 - spl, -6 - d, 0) + 1.5
            fix[key] = round(min(8.0, fix.get(key, 0) + min(need, 4.0)), 1)
    json.dump(fix, open(fixf, 'w'), indent=0)
    print('cue gain fixes:', len(fix))
for v in VOL:
    bad = [r for r in res[v] if not r[0]]
    print(f'{v:>4}: {len(cues) - len(bad)}/{len(cues)} SFX audible on a phone speaker')
    if '--list' in sys.argv and v == '20%':
        for ok, d, spl, c in bad: print(f'     {c["t"]:6.2f}s {c["kind"]:9} {d:+5.1f} dB vs bed, {spl:4.1f} dB SPL  {c["visual"][:60]}')
# VO clarity: speech band 300–4 kHz, VO vs everything else, 0.5 s windows where VO is talking
bp = ss.butter(4, [300, 4000], 'band', fs=SR, output='sos')
sv, so = ss.sosfilt(bp, vo), ss.sosfilt(bp, mu + fx)
vo_db = db(vo)
w = SR // 2; snr = []
for i in range(0, n - w, w):
    if db(vo[i:i + w]) > vo_db - 12:
        snr.append((i / SR, db(sv[i:i + w]) - db(so[i:i + w])))
s_ = np.array([x[1] for x in snr])
if not len(s_):
    print('VO clarity: tidak ada jendela bicara di stem_vo.wav (stem kosong atau terlalu pendek)')
    if '--gate' in sys.argv:
        print('GERBANG audio_phone: GAGAL (VO tidak terukur)'); sys.exit(1)
    sys.exit(0)
print(f'VO clarity (speech band, VO vs bed while talking): median {np.median(s_):.1f} dB, worst {s_.min():.1f} dB at {snr[int(np.argmin(s_))][0]:.1f}s, windows < 8 dB: {(s_ < 8).sum()}')
if '--list' in sys.argv:
    for t, v_ in snr:
        if v_ < 8: print(f'     {t:6.1f}s VO only {v_:+.1f} dB above bed')
# harshness: per SFX cue, share of 2–6 kHz energy and its level against the mix
b26 = ss.butter(4, [2000, 6000], 'band', fs=SR, output='sos'); f26 = ss.sosfilt(b26, fx); m26 = ss.sosfilt(b26, mix)
# reference = the voice's own 2–6 kHz presence (sibilance, consonants): the ear accepts that level all film long.
v26 = ss.sosfilt(b26, vo); w16 = int(0.16 * SR)
vref = np.percentile([db(v26[i:i + w16]) for i in range(0, n - w16, w16) if db(vo[i:i + w16]) > vo_db - 12], 90)
harsh = []
for c in cues:
    i = int(max(0, c['t'] - 0.02) * SR); j = i + w16
    over = db(f26[i:j]) - vref
    if over > 0:
        harsh.append((c['t'], c['kind'], round(over, 1), c['visual'][:50]))
print(f'harsh SFX (louder in 2–6 kHz than the voice\'s own 90th-percentile presence): {len(harsh)}')
for h in harsh: print('    ', h)
if '--gate' in sys.argv:
    med = float(np.median(s_)); alasan = []
    if harsh: alasan.append(f'{len(harsh)} SFX harsh (harus 0)')
    if med < 8: alasan.append(f'median VO clarity {med:.1f} dB (minimal 8)')
    import subprocess
    mc = subprocess.run([sys.executable, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'mix_check.py'), '--root', ROOT]
                        + (['--izinkan-bed'] if '--izinkan-bed' in sys.argv else []), capture_output=True, text=True)
    print(mc.stdout.strip() or mc.stderr.strip()[-300:])
    if mc.returncode: alasan.append('mix_check gagal (rincian di atas)')
    print('GERBANG audio_phone: ' + ('GAGAL: ' + '; '.join(alasan) if alasan else f'LULUS (harsh 0, median VO clarity {med:.1f} dB, mix_check lulus)'))
    sys.exit(1 if alasan else 0)
