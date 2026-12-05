#!/usr/bin/env python3
"""Peta musik (spotting map) dari stem musik + stem suara. Baca-saja; keluaran JSON + ringkasan teks.

Mengukur apakah musik DITATA mengikuti cerita, bukan dipasang sebagai satu bed statis:
  level      : level musik per 1 dtk (median frame 100 ms dalam jendela, agar transien SFX tidak dominan)
  rentang    : p10–p90 level musik; jarak musik di bawah suara saat suara aktif (p10/p50/p90)
  cue        : batas bagian musik dari novelty chroma+MFCC (checkerboard), panjang tiap bagian
  loop       : bagian yang berulang (kemiripan chroma tinggi pada lag ≥ 20 dtk)
  drop-out   : musik ≥ 15 dB di bawah median-nya selama ≥ 0,5 dtk
  swell      : kenaikan ≥ 4 dB dalam ≤ 3 dtk yang bertahan ≥ 2 dtk
  selaras    : persen batas visual (potongan layar penuh) yang punya peristiwa musik (cue/drop/swell) dalam ±1 dtk

Pakai: python music_map.py --music M.wav [--vo V.wav] [--cuts cuts.txt] [--sampai DTK] --label X --out out.json
Alat ukur (disalin dari audit case01, 6 Des 2026); gerbang final memakai peta() untuk cek 4b. Angka di sini adalah
definisi peristiwa (drop-out/swell), bukan target: target musik datang dari peta_beat.json proyek (references/peta-beat.md).
"""
import argparse, json, numpy as np, librosa
from scipy.ndimage import median_filter


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-9))


def peta(music, vo=None, cuts=None, sampai=None, label=''):
    """-> dict peta musik (lihat docstring modul). Juga 'level_1dtk' (dB per 100 ms, median 1 dtk) untuk arah cue."""
    from types import SimpleNamespace
    a = SimpleNamespace(music=music, vo=vo, cuts=cuts, sampai=sampai, label=label)
    sr = 22050
    y, _ = librosa.load(a.music, sr=sr, mono=True, duration=a.sampai)
    dur = len(y) / sr
    hop = int(0.1 * sr)
    rms = librosa.feature.rms(y=y, frame_length=hop * 2, hop_length=hop)[0]
    lv100 = db(rms)
    lv = median_filter(lv100, size=10)  # 1 dtk median
    t100 = np.arange(len(lv)) * 0.1
    med = float(np.median(lv))
    out = {'label': a.label, 'durasi': round(dur, 1)}
    out['level_p10_p50_p90'] = [round(float(np.percentile(lv, q)), 1) for q in (10, 50, 90)]
    out['level_rentang_p10_p90'] = round(out['level_p10_p50_p90'][2] - out['level_p10_p50_p90'][0], 1)

    if a.vo:
        v, _ = librosa.load(a.vo, sr=sr, mono=True, duration=a.sampai)
        vr = db(librosa.feature.rms(y=v, frame_length=hop * 2, hop_length=hop)[0])
        n = min(len(vr), len(lv100))
        aktif = vr[:n] > (np.percentile(vr[:n], 95) - 20)
        gap = (vr[:n] - lv100[:n])[aktif]
        out['musik_di_bawah_suara_p10_p50_p90'] = [round(float(np.percentile(gap, q)), 1) for q in (10, 50, 90)]
        out['suara_aktif_pct'] = round(100 * float(aktif.mean()), 1)

    # cue boundaries: novelty dari matriks kemiripan chroma+mfcc (frame 0,5 dtk)
    h2 = int(0.5 * sr)
    ch = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=h2 - h2 % 512 or 512)
    mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, hop_length=h2 - h2 % 512 or 512)
    fps2 = sr / (h2 - h2 % 512 or 512)
    F = np.vstack([librosa.util.normalize(ch, axis=0), librosa.util.normalize(mf, axis=0)])
    F = median_filter(F, size=(1, 5))
    S = np.dot(F.T, F) / F.shape[0]
    L = int(8 * fps2)  # kernel checkerboard ±8 dtk
    g = np.outer(np.hanning(2 * L), np.hanning(2 * L)); k = g * np.outer(np.r_[-np.ones(L), np.ones(L)], np.r_[-np.ones(L), np.ones(L)])
    nov = np.zeros(S.shape[0])
    for i in range(L, S.shape[0] - L):
        nov[i] = np.sum(S[i - L:i + L, i - L:i + L] * k)
    nov = np.maximum(nov, 0); nov /= (nov.max() or 1)
    pk = librosa.util.peak_pick(nov, pre_max=int(6 * fps2), post_max=int(6 * fps2), pre_avg=int(10 * fps2), post_avg=int(10 * fps2), delta=0.08, wait=int(6 * fps2))
    cues = [round(float(p / fps2), 1) for p in pk]
    bounds = [0.0] + cues + [round(dur, 1)]
    seg = np.diff(bounds)
    out['cue_batas'] = cues
    out['cue_jumlah_bagian'] = len(seg)
    out['cue_panjang_median_maks'] = [round(float(np.median(seg)), 1), round(float(seg.max()), 1)]

    # loop: kemiripan chroma pada lag >= 20 dtk, jendela 8 dtk
    C = librosa.util.normalize(median_filter(ch, size=(1, 3)), axis=0)
    w = int(8 * fps2); lagmin = int(20 * fps2); loops = []
    for i in range(0, C.shape[1] - w, w):
        best, bj = 0, None
        for j in range(i + lagmin, C.shape[1] - w, max(1, int(fps2))):
            s = float(np.mean(np.sum(C[:, i:i + w] * C[:, j:j + w], axis=0)))
            if s > best: best, bj = s, j
        if best > 0.95 and bj is not None:
            loops.append([round(i / fps2, 1), round(bj / fps2, 1), round(best, 3)])
    out['loop_pasangan_8dtk_sim>0.95'] = len(loops)
    out['loop_contoh'] = loops[:6]

    # drop-out & swell (resolusi 100 ms)
    lo = lv < med - 15
    drops, i = [], 0
    while i < len(lo):
        if lo[i]:
            j = i
            while j < len(lo) and lo[j]: j += 1
            if (j - i) * 0.1 >= 0.5: drops.append([round(t100[i], 1), round((j - i) * 0.1, 1)])
            i = j
        else: i += 1
    sw = []
    for i in range(30, len(lv) - 20):
        if lv[i] - lv[i - 30:i].min() >= 4 and lv[i:i + 20].min() >= lv[i - 30:i].min() + 3:
            if not sw or t100[i] - sw[-1] > 5: sw.append(round(float(t100[i]), 1))
    out['dropout'] = drops; out['dropout_jumlah'] = len(drops)
    out['swell'] = sw; out['swell_jumlah'] = len(sw)
    per_menit = 60.0 / dur
    out['peristiwa_musik_per_menit'] = round((len(cues) + len(drops) + len(sw)) * per_menit, 2)

    if a.cuts:
        cuts = [float(x) for x in open(a.cuts).read().split() if x.strip()]
        cuts = [c for c in cuts if 1.0 < c < dur - 1.0]
        ev = np.array(cues + [d[0] for d in drops] + [d[0] + d[1] for d in drops] + sw)
        hit = [c for c in cuts if ev.size and np.min(np.abs(ev - c)) <= 1.0]
        out['potongan_visual'] = len(cuts)
        out['selaras_pct'] = round(100 * len(hit) / max(1, len(cuts)), 1)
    out['_level'] = lv
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--music', required=True); ap.add_argument('--vo'); ap.add_argument('--cuts')
    ap.add_argument('--sampai', type=float); ap.add_argument('--label', default=''); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = peta(a.music, a.vo, a.cuts, a.sampai, a.label); out.pop('_level')
    json.dump(out, open(a.out, 'w'), indent=1)
    keys = [k for k in out if not k.endswith('contoh') and k not in ('swell', 'dropout', 'cue_batas')]
    print(a.label, {k: out[k] for k in keys})


if __name__ == '__main__':
    main()
