#!/usr/bin/env python3
"""events_klip.py: event dari gerak DI DALAM klip pra-render (<video>) komposisi HyperFrames -> ditambahkan ke events.json.

Kenapa: events_export.js hanya melihat tween GSAP dan clip ber-data-mg-kelas. Klip MG yang dirender dulu jadi MP4
(R14 Tuntunly: assets/clips/produksi.mp4, workflow.mp4, dinding.mp4 di 38,4-42,4 / 46,4-54,6 / 69,5-78,3 dtk) membawa gerak
kartunya di dalam MP4, sehingga nol event, nol cue, dan G1 tetap 100 %. Aturan pemilik (KEPUTUSAN #23, "one frame,
one shot"): setiap gerak terlihat diberi SFX, termasuk gerak di dalam klip.

Klip yang dibaca:
  - <video data-mg-klip ...>: nilai atribut boleh kosong, "1", atau nama kelas event onset (mis. "transisi.gerak");
    data-mg-klip-kelas juga diterima;
  - --semua-video: semua <video> kecuali id di --kecuali (a-roll, matte, klip talking head; tulis eksplisit).
  Klip kembar (src + data-start + data-media-start sama, mis. lapisan blur-fill di belakang klip yang sama) dihitung sekali.
Deteksi (beda frame klip SUMBER, metrik yang sama dengan scripts/gerbang/gerak_sfx.py: % piksel berubah > 32 level @160 px):
  - potong : satu frame >= --potong % dan > 2x kedua tetangganya -> kelas --kelas-potong (bawaan transisi.cut_keras);
  - onset  : energi naik >= --naik poin dari lembah terakhir dan >= --ambang % -> kelas onset (bawaan objek.muncul).
             Sesudah satu onset, onset berikut baru dicari setelah energi turun >= --naik poin dari puncaknya (satu
             gundukan gerak = satu event) dan berjarak >= --jarak-min dtk. v_max_frame = puncak gundukan,
             durasi_gerak = lama gundukan di atas --ambang.
  Ambang bawaan (dikalibrasi pada klip R14 yang sama, 24 fps 1080p; lihat laporan review-r14):
    --ambang 4   lantai gerak di klip MG polos (tanpa derau kamera): jeda diam antar-kartu di workflow.mp4 = 0-4 %.
    --naik 6     gundukan kartu di workflow.mp4 naik 9-40 poin dari lembah; fluktuasi pan dinding.mp4 1-5 poin.
    --potong 40  potong keras = > 40 % piksel berubah dalam satu frame (gerak tercepat di klip R14: 44 %, tersebar
                 di beberapa frame, jadi syarat "> 2x tetangga" yang memisahkan potong dari gerak).
    --ulang 1.0  gerak bersambung lebih lama dari 1 dtk (R14 produksi.mp4: terbang menembus kartu 2,7 dtk tanpa lembah;
                 dinding.mp4: pan 4,6 dtk) diberi event "lanjut" tiap 1 dtk = resolusi meteran gerak_sfx.py. 0 = mati.
    --jarak-min 0.2  ASUMSI: dua bunyi < 0,2 dtk terdengar satu (bukan batas kepadatan; gerak sedekat itu satu gundukan).
Kemunculan beruntun (opsional, per klip; keputusan editor): --beruntun ID[,ID] atau atribut data-mg-klip-beruntun.
  Satu gundukan energi bisa berisi puluhan kartu kecil yang muncul berselang 1-3 frame (R15 produksi.mp4: grid kartu
  0,45-2,0 dtk = satu gundukan yang naik terus, 5 cue untuk puluhan kartu). Dengan --beruntun, kemunculan lokal per frame
  (indera onset per objek scripts/gerbang/gerak_sfx.py onset_lokal: petak diam lalu isinya berganti tetap) menjadi event
  "beruntun" berjarak >= --jarak-beruntun dtk (bawaan 0,08 = 2 frame @24 fps: pop/pluk beruntun tetap terdengar sebagai
  rentetan, bukan satu dengung). Event beruntun yang jatuh < --jarak-beruntun dari event gundukan/lanjut/potong tidak
  ditambah. Jangan dipakai untuk permukaan yang bergeser (pan, dinding fisheye): di sana satu bunyi gerak cukup.
Waktu komposisi = data-start + (t_klip - data-media-start); event di luar [data-start, data-start + data-duration) dibuang.
Event baru: id "klip-NNN", wajib_bunyi true (gerak terlihat = wajib bunyi, KEPUTUSAN #23), sumber "klip #id src@t".
Event klip lama (id klip-*) dihapus dulu, jadi alat ini aman dijalankan ulang. Event klip yang jatuh <= --jarak-ada dtk
dari event timeline yang sudah ada tidak ditambahkan (sudah berbunyi) dan dicatat di catatan_ekspor.

Pakai:
  python3 adaptor/hyperframes/events_klip.py <proyek>/index.html --events events.json [--out events.json]
          [--semua-video --kecuali a-roll,matte-a] [--kelas objek.muncul] [--beruntun produksi-v] [--jarak-beruntun 0.08]
Keluar 0 = ditulis; 1 = masukan tidak sah (kelas tak dikenal/tak berbunyi, klip tidak ada); 2 = alat tidak ada.
"""
import argparse, json, os, sys
from html.parser import HTMLParser

AKAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(AKAR, "scripts", "gerbang"))
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
from _indera_umum import probe  # noqa: E402
from gerak_sfx import energi_per_frame, onset_lokal  # noqa: E402

AMBANG, NAIK, POTONG, JARAK_MIN, JARAK_ADA, ULANG = 4.0, 6.0, 40.0, 0.2, 0.1, 1.0
JARAK_BERUNTUN = 0.08


class _Video(HTMLParser):
    def __init__(self):
        super().__init__(); self.v = []

    def handle_starttag(self, tag, attrs):
        if tag == "video":
            self.v.append(dict(attrs))


def video_di(html):
    p = _Video(); p.feed(open(html, encoding="utf-8").read()); return p.v


def angka(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def deteksi(e, fps, ambang=AMBANG, naik=NAIK, potong=POTONG, jarak_min=JARAK_MIN, ulang=ULANG):
    """e = energi per frame (e[0] = 0). -> daftar {f, jenis: potong|onset|lanjut, f_puncak, n_f}."""
    out, n = [], len(e)
    pot = set()
    for i in range(1, n):
        kiri = e[i - 1] if i > 1 else 0.0
        kanan = e[i + 1] if i + 1 < n else 0.0
        if e[i] >= potong and e[i] > 2 * max(kiri, kanan):
            pot.add(i); out.append({"f": i, "jenis": "potong", "f_puncak": i, "n_f": 1})
    siap, lembah, puncak, akhir, cur = True, 0.0, 0.0, -10 ** 9, None  # sebelum frame 1 klip belum tampil
    for i in range(1, n):
        x = e[i]
        if i in pot:
            continue
        if siap:
            lembah = min(lembah, x)
            if x >= ambang and x - lembah >= naik and (i - akhir) >= jarak_min * fps - 1e-9:
                cur = {"f": i, "jenis": "onset", "f_puncak": i, "n_f": 1}
                out.append(cur); siap, puncak, akhir = False, x, i
        else:
            if x > puncak:
                puncak, cur["f_puncak"] = x, i
            if puncak - x >= naik:
                siap, lembah = True, x
    for o in out:  # lama gundukan: frame berurutan dari onset yang energinya >= ambang
        j = o["f"]
        while j + 1 < n and e[j + 1] >= ambang and j + 1 not in pot:
            j += 1
        o["n_f"] = j - o["f"] + 1
    lanjut = []
    if ulang and ulang > 0:  # gerak bersambung > ulang dtk (pan dinding, terbang menembus kartu): satu event tiap ulang dtk
        step = max(1, int(round(ulang * fps)))
        for o in [x for x in out if x["jenis"] == "onset"]:
            for f in range(o["f"] + step, o["f"] + o["n_f"], step):
                if not any(abs(f - x["f"]) < jarak_min * fps for x in out):
                    fp = max(range(f, min(f + step, o["f"] + o["n_f"])), key=lambda q: e[q])
                    lanjut.append({"f": f, "jenis": "lanjut", "f_puncak": fp, "n_f": min(step, o["f"] + o["n_f"] - f)})
    out += lanjut
    return sorted(out, key=lambda o: o["f"])


def beruntun(onset, fps, ada, jarak=JARAK_BERUNTUN):
    """onset = kemunculan lokal per frame; ada = event deteksi() klip yang sama. -> event {f, jenis: beruntun, n} berjarak
    >= jarak dtk satu sama lain dan dari event yang ada (n = jumlah kemunculan yang diwakili)."""
    out, f_ada = [], [o["f"] for o in ada]
    for f, n in enumerate(onset):
        if n <= 0:
            continue
        if out and (f - out[-1]["f"]) < jarak * fps - 1e-9:
            out[-1]["n"] += n; continue
        if any(abs(f - g) < jarak * fps - 1e-9 for g in f_ada):
            continue
        out.append({"f": f, "jenis": "beruntun", "f_puncak": f, "n_f": 1, "n": n})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("html")
    ap.add_argument("--events", required=True, help="events.json dari events_export.js")
    ap.add_argument("--out", help="bawaan: timpa --events")
    ap.add_argument("--semua-video", action="store_true")
    ap.add_argument("--kecuali", default="", help="id <video> yang dilewati (koma), mis. a-roll")
    ap.add_argument("--kelas", default="objek.muncul", help="kelas event onset bawaan")
    ap.add_argument("--kelas-potong", default="transisi.cut_keras")
    ap.add_argument("--ambang", type=float, default=AMBANG); ap.add_argument("--naik", type=float, default=NAIK)
    ap.add_argument("--potong", type=float, default=POTONG); ap.add_argument("--jarak-min", type=float, default=JARAK_MIN)
    ap.add_argument("--jarak-ada", type=float, default=JARAK_ADA)
    ap.add_argument("--ulang", type=float, default=ULANG, help="dtk; event lanjut di gerak bersambung (0 = mati)")
    ap.add_argument("--beruntun", default="", help="id <video> (koma) yang kemunculan beruntunnya dijadikan event; 'semua' = semua klip")
    ap.add_argument("--jarak-beruntun", type=float, default=JARAK_BERUNTUN)
    a = ap.parse_args(argv)
    import turunkan_cue as tc
    spec = tc.muat_kelas()
    ev = json.load(open(a.events, encoding="utf-8"))
    fps = float(ev["fps"])
    kecuali = {x.strip() for x in a.kecuali.split(",") if x.strip()}
    dasar = os.path.dirname(os.path.abspath(a.html))

    def cek_kelas(k):
        kk = tc.kanonik(spec, k)
        if not kk:
            print(f"TOLAK: kelas '{k}' tidak ada di spec/sfx-kelas.json"); sys.exit(1)
        if not spec["kelas_event"][kk].get("berbunyi"):
            print(f"TOLAK: kelas '{k}' tidak berbunyi; gerak di klip wajib berbunyi (KEPUTUSAN #23)"); sys.exit(1)
        return k
    cek_kelas(a.kelas); cek_kelas(a.kelas_potong)
    lama = [e for e in ev["events"] if not str(e.get("id", "")).startswith("klip-")]
    t_ada = sorted(e["t"] for e in lama)
    catatan = [c for c in ev.get("catatan_ekspor", []) if not str(c).startswith("events_klip:")]
    baru, dilihat, laporan = [], set(), []
    for v in video_di(a.html):
        vid = v.get("id", "")
        tanda = "data-mg-klip" in v or "data-mg-klip-kelas" in v
        if not (tanda or (a.semua_video and vid not in kecuali)) or vid in kecuali:
            continue
        src = v.get("src")
        if not src:
            continue
        mulai, dur, ms = angka(v.get("data-start")), angka(v.get("data-duration"), float("inf")), angka(v.get("data-media-start"))
        kunci = (src, round(mulai, 4), round(ms, 4))
        if kunci in dilihat:
            laporan.append(f"  #{vid}: kembar {src}@{mulai:g} (sudah dihitung)"); continue
        dilihat.add(kunci)
        path = os.path.join(dasar, src)
        if not os.path.isfile(path):
            print(f"TOLAK: klip #{vid} {path} tidak ada"); return 1
        kls = v.get("data-mg-klip-kelas") or (v.get("data-mg-klip") if "." in (v.get("data-mg-klip") or "") else a.kelas)
        cek_kelas(kls)
        fps_k = probe(path)["fps"]
        e = energi_per_frame(path)
        n0 = len(baru)
        det = deteksi(e, fps_k, a.ambang, a.naik, a.potong, a.jarak_min, a.ulang)
        pilih_b = {x.strip() for x in a.beruntun.split(",") if x.strip()}
        if "data-mg-klip-beruntun" in v or "semua" in pilih_b or vid in pilih_b:
            det = sorted(det + beruntun(onset_lokal(path), fps_k, det, a.jarak_beruntun), key=lambda o: o["f"])
        for o in det:
            ts = o["f"] / fps_k
            if not (ms - 1e-9 <= ts < ms + dur):
                continue
            tk = mulai + ts - ms; fr = int(round(tk * fps))
            if any(abs(t - fr / fps) <= a.jarak_ada + 1e-9 for t in t_ada):
                catatan.append(f"events_klip: #{vid} {src}@{ts:.3f} dekat event timeline yang ada (<= {a.jarak_ada} dtk): tidak ditambah")
                continue
            k = a.kelas_potong if o["jenis"] == "potong" else kls
            x = {"frame": fr, "t": fr / fps, "kelas": k, "lapis": spec["kelas_event"][tc.kanonik(spec, k)]["lapis"],
                 "v_max_frame": int(round((mulai + o["f_puncak"] / fps_k - ms) * fps)), "durasi_gerak": round(o["n_f"] / fps_k, 4),
                 "wajib_bunyi": True, "sumber": f"klip #{vid} {src}@{ts:.3f} ({o['jenis']}"
                                                   + (f", {o['n']} kemunculan" if o["jenis"] == "beruntun" else "") + ")"}
            baru.append(x)
        nb = sum(1 for x in baru[n0:] if "(beruntun" in x["sumber"])
        laporan.append(f"  #{vid} {src}: {len(baru) - n0} event{f' ({nb} beruntun)' if nb else ''} (komposisi {mulai:g}-{mulai + dur:g} dtk, media-start {ms:g})")
    baru.sort(key=lambda x: (x["t"], x["kelas"]))
    for i, x in enumerate(baru):
        x["id"] = f"klip-{i + 1:03d}"
    ev["events"] = sorted(lama + baru, key=lambda x: (x["t"], x["id"]))
    catatan.append(f"events_klip: {len(baru)} event dari gerak di dalam klip pra-render (adaptor/hyperframes/events_klip.py)")
    ev["catatan_ekspor"] = catatan
    out = a.out or a.events
    json.dump(ev, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"events_klip: {len(baru)} event klip ditambahkan -> {out}")
    for b in laporan:
        print(b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
