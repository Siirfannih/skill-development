#!/usr/bin/env python3
"""Alat ukur gerak tanpa SFX: detik render yang bergeraknya terlihat tetapi tidak ada satu pun cue SFX.

Indera, bukan polisi. Prinsip pemilik (usulan KEPUTUSAN #23, "one frame, one shot"): gerak yang terlihat umumnya
terdengar; gerak yang bisu harus keputusan editor, bukan kebetulan pipeline. Meteran G1 hanya menghitung
event yang terekspor dari timeline; gerak di dalam klip pra-render (<video> MG yang animasinya ada di dalam MP4) tidak
pernah menjadi event, jadi tidak pernah diberi cue dan G1 tetap 100 %. Alat ini membaca MP4 FINAL (bukan kode engine)
dan membandingkan gerak yang terlihat dengan cues.json.

Cara ukur:
  energi gerak frame i = % piksel yang luma-nya berubah > --beda-px level dari frame i-1, pada skala --lebar px
                         (piksel kecil yang berubah besar = tepi objek yang berpindah; grain, kompresi, dan gerak bibir
                         kecil di wajah hanya mengubah sedikit piksel dengan beda kecil)
  gerak jendela        = persentil --persentil (60) energi frame dalam jendela --jendela dtk (bukan maksimum: satu frame
                         potong tidak dihitung gerak; bukan rata-rata: gerak yang mengisi > 40 % jendela tetap terhitung)
  cue jendela          = jumlah cue yang t_puncak-nya di dalam jendela [t0, t1), ditambah cue yang masih berbunyi
                         (t_mulai .. t_mulai + durasi) selama >= 50 % jendela: gerak bersambung yang ditutup satu
                         whoosh/riser panjang tidak dihitung bisu
  Jendela dengan gerak >= --ambang, 0 cue, dan tidak tertutup peta_beat.json `sunyi` = DI LUAR TARGET.
  Jendela berurutan digabung menjadi rentang. Rentang gerak yang hanya sebagian ber-cue tetap dilaporkan per jendela.

Titik awal dan sumbernya (bukan ambang wajib; dikalibrasi sendiri pada R14 Tuntunly, 1920x1080 24 fps, 108 dtk; skrip kalibrasi di laporan):
  --lebar 160 --beda-px 32 --persentil 60
                            dipilih dari 35 kombinasi (lebar 32/64/160; beda 16/24/32/48 level, dengan/tanpa kompensasi
                            geser kamera; rata-rata/median/p40/p60/p75/p90) sebagai pemisah terlebar (rasio 1,16) antara dua
                            kelompok berlabel tangan dari lembar 1 frame/dtk:
                            A = detik klip pra-render yang dikeluhkan Irfan (39-41, 47-50, 52, 70-77; 51 = diagram
                                diam dengan kursor kecil, 2,8 %, memang hampir tak bergerak),
                            B = 31 detik talking head murni (hanya bibir, tangan, kamera genggam, drift/push kamera).
  --ambang 9.6              A minimum 10,4 % (52 dtk), B maksimum 8,9 % (81 dtk); 9,6 = tengahnya. Kompensasi geser kamera
                            (phase correlation) tidak memperlebar pemisah, jadi tidak dipakai.
                            Hasil pada R14: tepat 15 detik ditandai (39-41, 47-50, 52, 70-73, 75-77), tidak satu pun
                            detik talking head. ASUMSI satu proyek; kalibrasi ulang bila ada keluhan/penerimaan baru.
  --jendela 1.0             resolusi keluhan pemilik ("detik 39-41 tanpa SFX").
Onset per objek (indera kedua, tidak mengubah putusan): energi per detik buta terhadap BANYAK objek kecil yang muncul
beruntun. R15 38-41 dtk: puluhan kartu grid produksi muncul, gerak_sfx lolos karena 5 cue menutup tiap detik. Maka tiap
frame juga dihitung "kemunculan lokal": petak kisi (--onset-kisi 32 kolom pada 320 px) yang diam >= 3 frame (< 1 % piksel
berubah > 24 level), lalu aktif (>= 10 %) dan isinya berganti tetap (rata-rata luma petak 3 frame kemudian beda >= 8 level),
digabung per gumpalan petak bertetangga (>= 2 petak). Detik dengan >= --onset-rapat kemunculan = rentang RAPAT; laporan
mencetak rasio kemunculan : cue di rentang itu. Rasio tinggi bukan berarti harus 1 bunyi per kartu: kartu yang muncul
beruntun bisa diberi pop/pluk beruntun (events_klip.py --beruntun), permukaan yang bergeser (pan, dinding fisheye) cukup
satu bunyi gerak. Itu keputusan editor; alat hanya menunjukkan di mana banyak hal muncul sementara bunyinya sedikit.
  Titik awal --onset-rapat 30/dtk: R15 talking head 20-30 dtk = 9-27/dtk (bibir, tangan, grain), grid produksi
  39,5-40,5 dtk = 51/dtk, klip sumber produksi.mp4 0,5-2,0 dtk = 16-58/dtk. ASUMSI satu proyek.
Gerak yang memang disengaja tanpa bunyi (mis. drift latar yang disetujui) ditulis di peta_beat.json
`sunyi`: [{"t0", "t1", "alasan"}]; jendela yang >= 50 % tertutup entri beralasan dicatat sebagai beralasan.

Pakai:  python3 gerak_sfx.py render.mp4 --cues cues.json [--peta-beat peta_beat.json] [--ambang 8.6] [--json out.json]
                                         [--strip dir] [--onset-rapat 30] [--tanpa-onset]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET (angka ukur, sama seperti frame_statis/kedip; serah_gate hanya melampirkan,
        tidak memblokir) · 2 alat/masukan tidak ada.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, frame_di, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

LEBAR, BEDA_PX, AMBANG, JENDELA, PERSENTIL = 160, 32, 9.6, 1.0, 60.0
ONSET_LEBAR, ONSET_KISI, ONSET_BEDA, ONSET_AKTIF, ONSET_TENANG, ONSET_DIAM, ONSET_TETAP, ONSET_MIN_PETAK = 320, 32, 24, 10.0, 1.0, 3, 8.0, 2
ONSET_RAPAT = 30.0


def energi_per_frame(mp4, lebar=LEBAR, beda_px=BEDA_PX):
    """Daftar energi (%) per frame; energi[0] = 0 (tidak ada frame sebelumnya). Panjang = jumlah frame terbaca."""
    (np,) = wajib_alat("numpy")
    out, prev = [], None
    for f in baca_frame(mp4, lebar):
        g = f.astype(np.int16)
        out.append(0.0 if prev is None else float((np.abs(g - prev) > beda_px).mean() * 100.0))
        prev = g
    return out


def _gumpalan(m, min_petak):
    """jumlah gumpalan (tetangga 4 arah) di matriks boolean m dengan >= min_petak petak."""
    h, w = m.shape; lihat = set(); n = 0
    for y in range(h):
        for x in range(w):
            if not m[y, x] or (y, x) in lihat:
                continue
            tumpuk, ukuran = [(y, x)], 0; lihat.add((y, x))
            while tumpuk:
                cy, cx = tumpuk.pop(); ukuran += 1
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and (ny, nx) not in lihat:
                        lihat.add((ny, nx)); tumpuk.append((ny, nx))
            n += ukuran >= min_petak
    return n


def onset_lokal(mp4, lebar=ONSET_LEBAR, kisi=ONSET_KISI, beda=ONSET_BEDA, aktif=ONSET_AKTIF, tenang=ONSET_TENANG,
                diam=ONSET_DIAM, tetap=ONSET_TETAP, min_petak=ONSET_MIN_PETAK, frames=None):
    """Jumlah kemunculan lokal per frame (indeks = frame tempat isi baru terlihat). frames = iterable frame gray (uji)."""
    (np,) = wajib_alat("numpy")
    L, T, out, prev = [], [], [], None  # L[i] rata-rata luma petak frame i; T[i] % piksel berubah petak, frame i -> i+1
    for f in (frames if frames is not None else baca_frame(mp4, lebar)):
        g = f.astype(np.int16); h, w = g.shape
        ty = max(1, int(round(kisi * h / w))); th, tw = h // ty, w // kisi
        L.append(g[:th * ty, :tw * kisi].reshape(ty, th, kisi, tw).mean(axis=(1, 3)))
        if prev is not None:
            d = (np.abs(g - prev)[:th * ty, :tw * kisi] > beda).reshape(ty, th, kisi, tw).mean(axis=(1, 3)) * 100.0
            T.append(d)
        prev = g; out.append(0)
    n = len(L)
    for i in range(diam, n - 4):
        m = np.all(np.stack(T[i - diam:i]) < tenang, axis=0) & (T[i] >= aktif) & (np.abs(L[i + 3] - L[i]) >= tetap)
        if m.any():
            out[i + 1] = _gumpalan(m, min_petak)
    return out


def baca_cues(path):
    """(t_puncak, t_mulai, t_akhir) tiap cue (cues.json turunkan_cue: {"cues": [...]}; daftar polos juga diterima;
    kunci 't' sebagai cadangan; tanpa t_mulai/durasi rentang bunyi = titik puncak)."""
    d = json.load(open(path, encoding="utf-8"))
    cs = d.get("cues", []) if isinstance(d, dict) else d
    ts = []
    for c in cs:
        t = c.get("t_puncak", c.get("t"))
        if isinstance(t, (int, float)):
            m = c.get("t_mulai"); d = c.get("durasi")
            if isinstance(m, (int, float)) and isinstance(d, (int, float)):
                ts.append((float(t), float(m), float(m) + float(d) / (c.get("pitch") or 1.0)))
            else:
                ts.append((float(t), float(t), float(t)))
    return sorted(ts)


def sunyi_dari(peta):
    return [(float(e["t0"]), float(e["t1"]), e.get("alasan")) for e in (peta or {}).get("sunyi", [])
            if isinstance(e, dict) and "t0" in e and "t1" in e]


def jendela_ukur(energi, fps, cues, sunyi, ambang=AMBANG, jendela=JENDELA, persentil=PERSENTIL, onset=None, onset_rapat=ONSET_RAPAT):
    """Satu baris per jendela: {t0, t1, gerak, cue, bergerak, alasan_sunyi, luar[, onset, rapat]}."""
    (np,) = wajib_alat("numpy")
    n = max(1, int(round(jendela * fps)))
    rows = []
    for k in range(0, len(energi), n):
        seg = energi[max(1, k):k + n]  # energi[0] bukan beda frame
        if not seg:
            continue
        med = float(np.percentile(seg, persentil))
        t0, t1 = k / fps, min(len(energi), k + n) / fps
        nc = sum(1 for c in cues if (t0 - 1e-9 <= c[0] < t1 - 1e-9) or
                 min(t1, c[2]) - max(t0, c[1]) >= 0.5 * (t1 - t0) - 1e-9)
        alasan = None
        for a, b, al in sunyi:
            if al and min(t1, b) - max(t0, a) >= 0.5 * (t1 - t0) - 1e-9:
                alasan = al; break
        gerak = med >= ambang
        r = {"t0": round(t0, 3), "t1": round(t1, 3), "gerak": round(med, 2), "cue": nc, "bergerak": gerak,
             "alasan_sunyi": alasan, "luar": bool(gerak and nc == 0 and not alasan)}
        if onset is not None:
            no = int(sum(onset[k:k + n])); r["onset"] = no
            r["cue_titik"] = sum(1 for c in cues if t0 - 1e-9 <= c[0] < t1 - 1e-9)
            r["rapat"] = bool(no >= onset_rapat * (t1 - t0) - 1e-9)
        rows.append(r)
    return rows


def rentang_rapat(rows):
    """rentang jendela RAPAT berurutan: {t0, t1, onset, cue (t_puncak di dalam), rasio onset per cue}."""
    out = []
    for r in rows:
        if not r.get("rapat"):
            continue
        if out and abs(out[-1]["t1"] - r["t0"]) < 1e-6:
            out[-1]["t1"] = r["t1"]; out[-1]["onset"] += r["onset"]; out[-1]["cue"] += r["cue_titik"]
        else:
            out.append({"t0": r["t0"], "t1": r["t1"], "onset": r["onset"], "cue": r["cue_titik"]})
    for x in out:
        x["rasio"] = round(x["onset"] / max(1, x["cue"]), 1)
    return out


def gabung(rows, kunci="luar"):
    out = []
    for r in rows:
        if not r[kunci]:
            continue
        if out and abs(out[-1]["t1"] - r["t0"]) < 1e-6:
            out[-1]["t1"] = r["t1"]; out[-1]["gerak"].append(r["gerak"]); out[-1]["cue"] += r["cue"]
        else:
            out.append({"t0": r["t0"], "t1": r["t1"], "gerak": [r["gerak"]], "cue": r["cue"]})
    for x in out:
        x["gerak_maks"] = max(x["gerak"]); x["gerak_med"] = sorted(x["gerak"])[len(x["gerak"]) // 2]; del x["gerak"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--cues", required=True, help="cues.json (turunkan_cue.py); t_puncak tiap cue")
    ap.add_argument("--peta-beat")
    ap.add_argument("--ambang", type=float, default=AMBANG, help="%% piksel berubah (persentil per jendela; kalibrasi R14)")
    ap.add_argument("--persentil", type=float, default=PERSENTIL)
    ap.add_argument("--beda-px", type=int, default=BEDA_PX)
    ap.add_argument("--lebar", type=int, default=LEBAR)
    ap.add_argument("--jendela", type=float, default=JENDELA)
    ap.add_argument("--json")
    ap.add_argument("--strip", help="folder: lembar frame tiap rentang di luar target")
    ap.add_argument("--onset-rapat", type=float, default=ONSET_RAPAT, help="kemunculan lokal per dtk untuk rentang RAPAT")
    ap.add_argument("--tanpa-onset", action="store_true", help="lewati indera onset per objek")
    a = ap.parse_args()
    for p in (a.mp4, a.cues):
        if not os.path.isfile(p):
            print(f"GAGAL: {p} tidak ada"); sys.exit(2)
    peta = json.load(open(a.peta_beat, encoding="utf-8")) if a.peta_beat else None
    info = probe(a.mp4); fps = info["fps"]
    cues = baca_cues(a.cues)
    e = energi_per_frame(a.mp4, a.lebar, a.beda_px)
    if len(e) < 2:
        print(f"GAGAL: {a.mp4} hanya {len(e)} frame terbaca"); sys.exit(2)
    on = None if a.tanpa_onset else onset_lokal(a.mp4)
    rows = jendela_ukur(e, fps, cues, sunyi_dari(peta), a.ambang, a.jendela, a.persentil, on, a.onset_rapat)
    rapat = rentang_rapat(rows)
    luar = gabung(rows, "luar")
    gerak_rentang = gabung(rows, "bergerak")
    nb = sum(r["bergerak"] for r in rows); nl = sum(r["luar"] for r in rows)
    baris = [f"gerak_sfx {a.mp4}",
             f"  fps {fps:g} (ffprobe) · {len(e)} frame · {info['durasi']:.2f} dtk · {len(cues)} cue · skala {a.lebar} px · "
             f"beda > {a.beda_px} level · ambang {a.ambang:g} % (persentil {a.persentil:g} per {a.jendela:g} dtk)",
             f"  jendela bergerak: {nb} · bergerak tanpa cue: {nl} · beralasan sunyi: "
             f"{sum(1 for r in rows if r['bergerak'] and not r['cue'] and r['alasan_sunyi'])}"]
    for g in gerak_rentang:
        isi = [r for r in rows if g["t0"] - 1e-6 <= r["t0"] < g["t1"] - 1e-6]
        bisu = sum(r["luar"] for r in isi)
        baris.append(f"    gerak {fmt_t(g['t0'])}-{fmt_t(g['t1'])}: gerak {g['gerak_med']:.1f} % (maks {g['gerak_maks']:.1f}) · "
                     f"{g['cue']} cue · {bisu}/{len(isi)} jendela tanpa cue" + ("  DI LUAR TARGET" if bisu else ""))
    if on is not None:
        baris.append(f"  onset per objek: {sum(on)} kemunculan lokal · rentang RAPAT (>= {a.onset_rapat:g}/dtk): {len(rapat)}")
        for x in rapat:
            baris.append(f"    rapat {fmt_t(x['t0'])}-{fmt_t(x['t1'])}: {x['onset']} kemunculan · {x['cue']} cue · "
                         f"{x['rasio']:g} kemunculan per cue")
    saran = []
    for x in rapat:
        if x["rasio"] >= 4:
            saran.append(f"{fmt_t(x['t0'])}-{fmt_t(x['t1'])}: {x['onset']} kemunculan terlihat, {x['cue']} cue. Lihat rentang ini: bila "
                         "kartu/objek muncul beruntun, bunyi pop/pluk beruntun yang mengikuti kemunculannya (events_klip.py "
                         "--beruntun untuk klip pra-render) terdengar jujur; bila permukaan yang bergeser (pan, dinding), satu "
                         "bunyi gerak sudah cukup dan rasio ini boleh dibiarkan")
    for x in luar:
        saran.append(f"{fmt_t(x['t0'])}-{fmt_t(x['t1'])}: gerak terlihat ({x['gerak_med']:.1f} %, maks {x['gerak_maks']:.1f} %) "
                     "tanpa SFX. Bila gerak ini dari klip pra-render (<video>), turunkan event dari isi klip "
                     "(adaptor/hyperframes/events_klip.py) lalu turunkan ulang cue; bila dari timeline, beri data-mg-kelas. "
                     "Bila memang sengaja sunyi, tulis di peta_beat.json `sunyi` beserta alasannya.")
        if a.strip:
            os.makedirs(a.strip, exist_ok=True)
            ts = [x["t0"] + (i + 0.5) * a.jendela for i in range(int(round((x["t1"] - x["t0"]) / a.jendela)))][:8]
            p = os.path.join(a.strip, f"gerak_sfx_{x['t0']:07.3f}.jpg")
            tulis_lembar([frame_di(a.mp4, t, 480) for t in ts], [fmt_t(t) for t in ts], p, kolom=min(4, len(ts)))
            x["strip"] = p; saran.append(f"  lihat {p}")
    sys.exit(putusan("gerak_sfx", not luar, baris, saran, a.json,
                     {"mp4": a.mp4, "cues": a.cues, "fps": fps, "ambang": a.ambang, "beda_px": a.beda_px, "lebar": a.lebar,
                      "jendela": a.jendela, "persentil": a.persentil, "rentang_luar": luar, "rentang_gerak": gerak_rentang,
                      "onset_rapat": a.onset_rapat, "rentang_rapat": rapat, "per_jendela": rows}))


if __name__ == "__main__":
    main()
