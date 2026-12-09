#!/usr/bin/env python3
"""Render rough cut dari daftar klip sumber (detik, sudah di batas frame) + ukur setiap sambungan.

Dipakai oleh `roughcut.py`. Tidak ada fps yang ditulis mati: fps pecahan (num/den) dibaca dari sumber lewat ffprobe.

Audio : klip disambung dengan crossfade equal-power (cos/sin) sepanjang `xfade_ms` (bawaan 30 ms = `xfade_ms` r7,
        `tuntunly-3-bulan-hf/r7/edl_r7.json`). Crossfade memakai "handle" sumber di luar titik potong (bagian yang
        dibuang, sunyi), jadi panjang hasil = jumlah panjang klip, persis, dan video tetap sinkron.
Video : satu pass ffmpeg `select` per nomor frame sumber (eksak, tanpa pembulatan fps), libx264.
Ukur  : beda visual frame terakhir klip vs frame pertama klip berikut (abu-abu 64x36), loncatan level ucapan
        (150 ms sebelum keluar vs 150 ms setelah masuk), dan syarat sunyi `recut.endpoint_quiet` di tiap titik potong.
        Pencilan ditandai dengan aturan robust median + 3*MAD atas sambungan rekaman itu sendiri (bukan angka mutlak).
"""
import json, subprocess
import numpy as np


def sampel(t, sr):
    return int(round(t * sr))


def render_audio(x, sr, klip, xfade_ms=30.0):
    """x mono float32 sumber; klip [(in, out)] detik. Kembalikan (y, posisi_sambungan_sampel)."""
    parts, pos, juncs = [], 0, []
    for a, b in klip:
        seg = x[sampel(a, sr):sampel(b, sr)].astype(np.float32).copy()
        parts.append(seg)
        pos += len(seg)
        juncs.append(pos)
    y = np.concatenate(parts) if parts else np.zeros(0, np.float32)
    juncs = juncs[:-1]
    h = int(round(xfade_ms / 2000.0 * sr))
    if h > 0:
        th = (np.arange(2 * h) + 0.5) / (2 * h) * (np.pi / 2)
        g_out, g_in = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)
        for k, P in enumerate(juncs):
            sb, sa = sampel(klip[k][1], sr), sampel(klip[k + 1][0], sr)
            lo = max(0, P - h, P - (sb - 0), P - (sa - 0))
            hi = min(len(y), P + h, P + (len(x) - sb), P + (len(x) - sa))
            if hi - lo < 2:
                continue
            n = np.arange(lo - P, hi - P)
            w = (n + h)
            y[lo:hi] = x[sb + n] * g_out[w] + x[sa + n] * g_in[w]
    return y, juncs


def render_video(mentah, frame_klip, fps_num, fps_den, vo_wav, out_mp4, w=None, h=None):
    """frame_klip [(f_in, f_out_eksklusif)] nomor frame sumber."""
    expr = "+".join(f"between(n\\,{a}\\,{b - 1})" for a, b in frame_klip)
    vf = f"select='{expr}',setpts=N/({fps_num}/{fps_den})/TB"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mentah), "-i", str(vo_wav), "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", vf, "-fps_mode", "cfr", "-r", f"{fps_num}/{fps_den}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_mp4)], check=True)
    n = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                                     "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(out_mp4)],
                                    text=True).strip().split(",")[0])
    return n


def frame_kecil(video, nomor, w=64, h=36):
    """Frame abu-abu kecil untuk daftar nomor frame (urut). Satu pass decode."""
    nomor = sorted(set(nomor))
    if not nomor:
        return {}
    expr = "+".join(f"eq(n\\,{k})" for k in nomor)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0",
                          "-vf", f"select='{expr}',scale={w}:{h},format=gray", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    return {k: arr[i] for i, k in enumerate(nomor[:len(arr)])}


def pencilan(v):
    """Indeks nilai > median + 3*MAD (MAD diskalakan 1,4826). Aturan robust standar, bukan ambang karangan."""
    v = np.asarray(v, float)
    if len(v) < 4:
        return set(), None
    med = float(np.median(v)); mad = float(np.median(np.abs(v - med))) * 1.4826
    lim = med + 3 * max(mad, 1e-6)
    return {i for i, z in enumerate(v) if z > lim}, lim


def ukur_sambungan(mentah, x, sr, klip, frame_klip, endpoint_quiet):
    """Metrik per sambungan k (klip k -> k+1)."""
    n_sb = len(klip) - 1
    nomor = []
    for k in range(n_sb):
        nomor += [frame_klip[k][1] - 1, frame_klip[k + 1][0]]
    # dasar gerak alami: beda frame berurutan di dalam klip (sampel di tengah klip)
    alami_n = []
    for a, b in frame_klip:
        if b - a > 4:
            m = (a + b) // 2
            alami_n += [m, m + 1]
    fr = frame_kecil(mentah, nomor + alami_n)   # satu pass decode sumber
    fa = fr
    alami = [float(np.mean(np.abs(fa[m] - fa[m + 1]))) for m in alami_n[::2] if m in fa and m + 1 in fa]
    hasil = []
    mono = x.astype(np.float32)
    for k in range(n_sb):
        f0, f1 = frame_klip[k][1] - 1, frame_klip[k + 1][0]
        vis = float(np.mean(np.abs(fr[f0] - fr[f1]))) if f0 in fr and f1 in fr else None
        out_t, in_t = klip[k][1], klip[k + 1][0]

        def lvl(a, b):
            seg = mono[max(0, sampel(a, sr)):sampel(b, sr)]
            return float(20 * np.log10(np.sqrt(np.mean(seg.astype(np.float64) ** 2)) + 1e-9)) if len(seg) else -120.0
        # level ucapan terdekat: jendela 150 ms terkeras dalam 0,6 dtk sebelum keluar / setelah masuk
        def puncak(a, b):
            st = [lvl(t, t + 0.15) for t in np.arange(a, max(a + 0.01, b - 0.15), 0.05)]
            return max(st) if st else -120.0
        l_out, l_in = puncak(out_t - 0.6, out_t), puncak(in_t, in_t + 0.6)
        ok_out, info_out = endpoint_quiet(mono, sr, out_t, "ujung")
        ok_in, info_in = endpoint_quiet(mono, sr, in_t, "awal")
        hasil.append({"sambungan": k + 1, "src_keluar": round(out_t, 4), "src_masuk": round(in_t, 4),
                      "beda_visual": None if vis is None else round(vis, 2),
                      "level_keluar_db": round(l_out, 1), "level_masuk_db": round(l_in, 1),
                      "loncat_level_db": round(abs(l_out - l_in), 1),
                      "sunyi_keluar": bool(ok_out), "sunyi_masuk": bool(ok_in),
                      "info_sunyi": "" if (ok_out and ok_in) else "; ".join(i for o, i in ((ok_out, info_out), (ok_in, info_in)) if not o)})
    vis_v = [h["beda_visual"] or 0.0 for h in hasil]
    lv_v = [h["loncat_level_db"] for h in hasil]
    pv, lim_v = pencilan(vis_v)
    pl, lim_l = pencilan(lv_v)
    for i, h in enumerate(hasil):
        h["loncat_visual"] = i in pv
        h["loncat_energi"] = i in pl
    return hasil, {"beda_visual_alami_median": round(float(np.median(alami)), 2) if alami else None,
                   "batas_pencilan_visual": None if lim_v is None else round(lim_v, 2),
                   "batas_pencilan_level_db": None if lim_l is None else round(lim_l, 1)}


def potong_klip(video, t0, t1, out, lebar=640):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t0):.3f}", "-i", str(video), "-t", f"{t1 - max(0.0, t0):.3f}",
                    "-vf", f"scale={lebar}:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
                    "-c:a", "aac", "-b:a", "96k", str(out)], check=True)


def frame_jpg(video, nomor, lebar=480):
    """Frame berwarna (PIL Image) untuk daftar nomor frame dari video hasil."""
    from PIL import Image
    nomor = sorted(set(nomor))
    if not nomor:
        return {}
    pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                             "stream=width,height", "-of", "json", str(video)], text=True))["streams"][0]
    hgt = int(round(pr["height"] * lebar / pr["width"] / 2) * 2)
    expr = "+".join(f"eq(n\\,{k})" for k in nomor)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0", "-vf",
                          f"select='{expr}',scale={lebar}:{hgt},format=rgb24", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, hgt, lebar, 3)
    return {k: Image.fromarray(arr[i]) for i, k in enumerate(nomor[:len(arr)])}


def contact_sheet(video, pasangan, label, out_jpg, lebar=360, fr=None):
    """pasangan [(frame_sebelum, frame_sesudah)] di video hasil -> satu JPG: baris = sambungan.
    fr = dict frame yang sudah di-decode (frame_jpg) supaya video tidak di-decode ulang per lembar."""
    from PIL import Image, ImageDraw
    fr = fr if fr is not None else frame_jpg(video, [f for p in pasangan for f in p], lebar)
    if not fr:
        return None
    w, h = next(iter(fr.values())).size
    pad = 22
    kol = 2 if len(pasangan) <= 12 else 4  # 4 kolom = dua sambungan per baris
    per_baris = kol // 2
    baris = (len(pasangan) + per_baris - 1) // per_baris
    img = Image.new("RGB", (kol * w + (kol - 1) * 4, baris * (h + pad)), (20, 20, 20))
    d = ImageDraw.Draw(img)
    for i, ((a, b), lab) in enumerate(zip(pasangan, label)):
        r, c = divmod(i, per_baris)
        x0, y0 = c * 2 * (w + 4), r * (h + pad)
        d.text((x0 + 4, y0 + 4), lab, fill=(255, 230, 0))
        if a in fr: img.paste(fr[a], (x0, y0 + pad))
        if b in fr: img.paste(fr[b], (x0 + w + 4, y0 + pad))
    img.save(out_jpg, quality=85)
    return out_jpg
