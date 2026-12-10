#!/usr/bin/env python3
"""serah_gate: SATU-SATUNYA pemblokir sebelum render diserahkan. Editor dulu, alat kedua.

Render boleh diserahkan bila dua syarat terpenuhi untuk md5 render INI:
  (a) TONTON + DENGAR: ada lembar kontak/strip render ini, lembar kontak skala HP (keterbacaan_hp.py), laporan audio,
      dan catatan tonton yang ditulis editor sendiri (baris `MD5_RENDER:`, >= 30 kata di luar templat,
      >= 2 timestamp m:ss yang ditonton). Setiap bukti tercatat dengan md5_render yang sama, berkasnya ada, dibuat
      setelah render (mtime), dan bila berupa teks tidak menyebut md5 render lain.
      Laporan audio wajib TERIKAT isinya ke render ini: JSON g01_g10_audio.py --json punya kunci "render_md5" = md5
      render ini; laporan teks lain (.md/.txt/.log) menyebut md5 render ini. Stempel md5_render di manifest saja tidak
      cukup (F002 audit agy 10 Des: laporan render lama tanpa md5 sempat lolos).
  (b) KELUHAN: setiap timestamp di keluhan.json punya VERDICT g12 dengan MD5_RENDER render ini dan baris PUTUSAN, DAN
      strip frame-nya dari render ini: strip.jpg ada, JPEG, > 0 frame, tidak lebih tua dari render, dan strip.json
      (ditulis g12_regresi_keluhan.py) memuat render_md5 = md5 render ini dan strip_md5 = md5 strip.jpg. VERDICT tulisan
      tangan tanpa strip, atau strip render lama, ditolak (temuan A2/B2 F001 putaran 2).
      Putusan BELUM TERATASI tidak memblokir (itu keputusan editor) tetapi dicetak di depan.
Angka alat ukur (frame_statis termasuk jeda mati, kedip, gerak_sfx, sambung_sfx, G1-G12, keterbacaan_hp) TIDAK wajib dalam target; dilampirkan dari `ukur` manifest
dan dicetak apa adanya, termasuk yang di luar target, supaya keputusan editor terlihat. Lampiran boleh JSON
(`ukur_*.json`, keluaran --json alat ukur) atau JSON Lines (`ukur_*.jsonl`, catatan render.sh: satu butir per baris);
lampiran yang tidak terbaca dicetak "tidak terbaca" dan tidak memblokir.

Manifest: spec/schema/bukti-indera.schema.json. Kerangka: `serah_gate.py render.mp4 --buat [--proyek dir]`.

Pakai:  python3 serah_gate.py render.mp4 [--manifest qc/bukti-indera.json] [--buat] [--proyek dir]
Keluar: 0 SERAH: DITERIMA · 1 SERAH: DITOLAK · 2 masukan tidak ada / manifest rusak.
"""
import argparse, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import md5  # noqa: E402
from g12_regresi_keluhan import baca_keluhan, status_verdict  # noqa: E402

RE_MD5 = re.compile(r"\b[0-9a-f]{32}\b")
RE_TS = re.compile(r"\b\d{1,2}:\d{2}(?:[.,]\d+)?\b")
TEKS = (".md", ".txt", ".json", ".log", ".csv", ".yaml", ".yml")
TEMPLAT_CATATAN = """# Catatan tonton editor
MD5_RENDER: {md5}
RENDER: {mp4}

Tonton render ini utuh sekali di layar besar dan sekali di HP (lembar skala HP sebagai panduan), dengan suara.
Tulis dengan kata sendiri apa yang terlihat dan terdengar, sebut timestamp (m:ss). Hapus paragraf petunjuk ini.

- 0:00 ...
"""


GAMBAR = {".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".png": b"\x89PNG"}


def cek_bukti(dasar, b, h, t_render, nama):
    """Mengembalikan daftar masalah untuk satu bukti (kosong = sah)."""
    m = []
    p = os.path.join(dasar, b.get("path", ""))
    if not b.get("path") or not os.path.exists(p):
        return [f"{nama}: berkas {b.get('path')!r} tidak ada"]
    if not os.path.isfile(p):
        return [f"{nama}: {b['path']!r} bukan berkas (direktori?)"]
    if os.path.getsize(p) == 0:
        return [f"{nama}: {b['path']} 0 byte (kosong, tidak ada yang ditonton/didengar)"]
    tanda = GAMBAR.get(os.path.splitext(p)[1].lower())
    if tanda:
        with open(p, "rb") as f:
            if not f.read(len(tanda)) == tanda:
                return [f"{nama}: {b['path']} bukan gambar {os.path.splitext(p)[1]} (isi tidak dikenali)"]
    if b.get("md5_render") != h:
        m.append(f"{nama}: md5_render {b.get('md5_render')} bukan md5 render ini ({h})")
    if os.path.getmtime(p) + 1 < t_render:
        m.append(f"{nama}: {b['path']} lebih tua dari render (dibuat untuk render sebelumnya)")
    if p.endswith(TEKS):
        lain = set(RE_MD5.findall(open(p, encoding="utf-8", errors="replace").read())) - {h}
        if lain:
            m.append(f"{nama}: {b['path']} menyebut md5 render lain ({', '.join(sorted(lain))[:80]})")
    return m


def ikatan_audio(p, h):
    """Masalah ikatan isi laporan audio ke md5 render h (None = terikat)."""
    if not p.endswith(TEKS):
        return "bukan berkas teks, isinya tidak bisa diikat ke md5 render (pakai g01_g10_audio.py --json atau laporan .md)"
    teks = open(p, encoding="utf-8", errors="replace").read()
    if p.endswith(".json"):
        try:
            j = json.loads(teks)
        except json.JSONDecodeError as e:
            return f"JSON rusak ({e})"
        if isinstance(j, dict) and ("render_md5" in j or "md5_render" in j):
            v = j.get("render_md5", j.get("md5_render"))
            return None if v == h else f"render_md5 {v} bukan md5 render ini ({h})"
        return ("tidak terikat md5 render ini: tidak ada kunci \"render_md5\" (jalankan ulang g01_g10_audio.py --json "
                "pada render ini)")
    if h not in teks:
        return f"tidak terikat md5 render ini: md5 {h} tidak disebut di isi laporan (tulis baris `MD5_RENDER: {h}`)"
    return None


def cek_strip(vk, h, t_render, nama, t_keluhan=None):
    """Strip keluhan (folder VERDICT) harus bukti frame render ini. -> daftar masalah (kosong = sah)."""
    sp, sj = os.path.join(vk, "strip.jpg"), os.path.join(vk, "strip.json")
    saran = "jalankan g12_regresi_keluhan.py pada render ini lalu tonton strip-nya"
    if not os.path.exists(sp) or os.path.getsize(sp) == 0:
        return [f"{nama}: strip.jpg tidak ada di {vk} ({saran})"]
    m = []
    with open(sp, "rb") as f:
        if f.read(3) != b"\xff\xd8\xff":
            m.append(f"{nama}: strip.jpg bukan JPEG ({sp})")
    if os.path.getmtime(sp) + 1 < t_render:
        m.append(f"{nama}: strip.jpg lebih tua dari render (strip render sebelumnya; {saran})")
    if not os.path.exists(sj):
        return m + [f"{nama}: strip.json tidak ada: strip tidak terikat md5 render ({saran})"]
    try:
        j = json.load(open(sj, encoding="utf-8"))
        if not isinstance(j, dict):
            raise ValueError("bukan objek")
    except (ValueError, json.JSONDecodeError) as e:
        return m + [f"{nama}: strip.json rusak ({e})"]
    if j.get("render_md5") != h:
        m.append(f"{nama}: strip render_md5 {j.get('render_md5')} bukan md5 render ini ({h}; {saran})")
    if j.get("strip_md5") != md5(sp):
        m.append(f"{nama}: strip_md5 di strip.json tidak cocok dengan strip.jpg (strip diganti di luar g12; {saran})")
    t0, t1 = j.get("t0"), j.get("t1")
    if t_keluhan is not None:
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (t0, t1)):
            m.append(f"{nama}: strip.json tanpa rentang t0/t1 (tidak terbukti strip menonton momen keluhan; {saran})")
        else:
            tol = 1.0 / float(j.get("fps") or 24)
            if not (t0 - tol <= t_keluhan <= t1 + tol):
                m.append(f"{nama}: strip {t0:.2f}-{t1:.2f} dtk tidak mencakup t keluhan {t_keluhan:.2f} dtk ({saran})")
    fr = j.get("frame")
    if not isinstance(fr, int) or isinstance(fr, bool) or fr <= 0:
        m.append(f"{nama}: strip {fr!r} frame (0 frame = tidak ada yang ditonton)")
    return m


def baca_ukur(p):
    """Lampiran ukur: JSON satu objek, atau JSON Lines (satu butir per baris). -> (dalam_target, n_butir) atau galat."""
    teks = open(p, encoding="utf-8", errors="replace").read()
    if not p.endswith(".jsonl"):
        try:
            j = json.loads(teks)
            if isinstance(j, dict):
                if "dalam_target" not in j and isinstance(j.get("hasil"), dict):  # bentuk g01_g10_audio.py --json lama
                    hs = j["hasil"]
                    return (bool(hs) and all(v.get("dalam_target") for v in hs.values()) and not j.get("tidak_terukur"),
                            len(hs) or None)
                return bool(j.get("dalam_target")), len(j.get("butir") or []) or None
        except json.JSONDecodeError:
            pass
    baris = [l for l in teks.splitlines() if l.strip()]
    js = [json.loads(l) for l in baris]  # JSONDecodeError diteruskan ke pemanggil
    if not js or not all(isinstance(x, dict) for x in js):
        raise ValueError("bukan objek JSON / JSON Lines berisi objek")
    return all(x.get("dalam_target") for x in js), len(js)


def cek_catatan(dasar, c, h, mp4):
    p = os.path.join(dasar, c.get("path", ""))
    if not c.get("path") or not os.path.exists(p):
        return [f"catatan_editor: berkas {c.get('path')!r} tidak ada"], {}
    teks = open(p, encoding="utf-8", errors="replace").read()
    m = []
    mm = re.search(r"^MD5_RENDER:\s*([0-9a-f]{32})", teks, re.M)
    if not mm or mm.group(1) != h:
        m.append(f"catatan_editor: baris MD5_RENDER {'tidak ada' if not mm else mm.group(1)} (render ini {h})")
    templat = set(l.strip() for l in TEMPLAT_CATATAN.format(md5=h, mp4=mp4).splitlines() if l.strip())
    isi = [l for l in teks.splitlines() if l.strip() and l.strip() not in templat
           and not re.match(r"^(#|MD5_RENDER:|RENDER:)", l.strip())]
    kata = len(" ".join(isi).split())
    ts = set(RE_TS.findall(" ".join(isi)))
    if kata < 30:
        m.append(f"catatan_editor: {kata} kata di luar templat (minimal 30, tulis apa yang terlihat dan terdengar)")
    if len(ts) < 2:
        m.append(f"catatan_editor: {len(ts)} timestamp (minimal 2 momen yang ditonton, format m:ss)")
    return m, {"kata": kata, "timestamp": sorted(ts)}


def buat(mp4, manifest, proyek, h):
    dasar = os.path.dirname(os.path.abspath(manifest))
    rel = lambda p: os.path.relpath(p, dasar)
    cari = lambda pola: sorted(glob.glob(os.path.join(proyek, "**", pola), recursive=True), key=os.path.getmtime)
    kontak = [p for p in cari("SELURUH.jpg") + cari("strip*.jpg") + cari("statis_*.jpg") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    hp = [p for p in cari("*.hp.jpg") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    audio_baru = [p for p in cari("*audio*.md") + cari("*audio*.json") + cari("*earshot*") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    audio = [p for p in audio_baru if ikatan_audio(p, h) is None]
    lepas = [(p, ikatan_audio(p, h)) for p in audio_baru if p not in audio]
    ukur = cari("ukur_*.json")
    ukur += [p for p in cari("ukur_*.jsonl") if p[:-1] not in ukur]  # catatan render.sh; .json sejenis didahulukan
    keluhan = (cari("keluhan.json") or [os.path.join(proyek, "keluhan.json")])[-1]
    catatan = os.path.join(dasar, "catatan_tonton.md")
    if not os.path.exists(catatan):
        open(catatan, "w", encoding="utf-8").write(TEMPLAT_CATATAN.format(md5=h, mp4=os.path.basename(mp4)))
    d = {"versi": 1, "render": {"path": rel(mp4), "md5": h},
         "tonton": {"lembar_kontak": [{"path": rel(p), "md5_render": h} for p in kontak[-3:]],
                    "lembar_hp": {"path": rel(hp[-1]) if hp else "ISI: jalankan keterbacaan_hp.py --lembar", "md5_render": h},
                    "catatan_editor": {"path": rel(catatan)}},
         "dengar": {"laporan_audio": [{"path": rel(p), "md5_render": h} for p in audio[-2:]]},
         "keluhan": {"path": rel(keluhan)},
         "ukur": [{"alat": os.path.splitext(os.path.basename(p))[0][5:], "json": rel(p)} for p in ukur]}
    json.dump(d, open(manifest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"kerangka manifest ditulis: {manifest}")
    print("  Periksa isinya: entri ditemukan otomatis hanya dari berkas yang lebih baru dari render. md5_render ditulis")
    print("  oleh alat ini; mengisinya berarti editor menyatakan bukti itu memang untuk render ini.")
    for p, alasan in lepas:
        print(f"  laporan audio DILEWATI (tidak dilampirkan): {rel(p)}: {alasan}")
    print(f"  Tulis catatan tonton di {catatan}, lalu jalankan serah_gate tanpa --buat.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--manifest", help="bawaan: <folder mp4>/qc/bukti-indera.json")
    ap.add_argument("--buat", action="store_true", help="tulis kerangka manifest + templat catatan tonton")
    ap.add_argument("--proyek", help="folder proyek untuk --buat (bawaan: folder induk mp4)")
    ap.add_argument("--json", help="tulis hasil serah_gate (termasuk angka ukur terlampir)")
    a = ap.parse_args()
    if not os.path.exists(a.mp4):
        print(f"GAGAL: {a.mp4} tidak ada"); sys.exit(2)
    manifest = a.manifest or os.path.join(os.path.dirname(os.path.abspath(a.mp4)), "qc", "bukti-indera.json")
    h = md5(a.mp4)
    if a.buat:
        os.makedirs(os.path.dirname(os.path.abspath(manifest)), exist_ok=True)
        buat(a.mp4, manifest, a.proyek or os.path.dirname(os.path.dirname(os.path.abspath(a.mp4))), h)
        sys.exit(0)
    if not os.path.exists(manifest):
        print(f"SERAH: DITOLAK  manifest {manifest} tidak ada. Buat kerangkanya: serah_gate.py {a.mp4} --buat")
        sys.exit(1)
    try:
        d = json.load(open(manifest, encoding="utf-8"))
        for k in ("render", "tonton", "dengar", "keluhan"):
            if k not in d:
                raise ValueError(f"kunci {k} tidak ada (lihat spec/schema/bukti-indera.schema.json)")
    except (ValueError, json.JSONDecodeError) as e:
        print(f"GAGAL: manifest {manifest} rusak: {e}"); sys.exit(2)
    dasar = os.path.dirname(os.path.abspath(manifest)); t_render = os.path.getmtime(a.mp4)
    tolak, info = [], []
    print(f"serah_gate {a.mp4}\n  md5 render {h}\n  manifest {manifest}")
    # render yang dimaksud manifest = render ini?
    if d["render"].get("md5") != h:
        tolak.append(f"render: manifest untuk md5 {d['render'].get('md5')}, render ini {h} (bukti milik render lain)")
    # (a) TONTON + DENGAR
    t = d["tonton"]
    lk = t.get("lembar_kontak") or []
    if not lk:
        tolak.append("tonton.lembar_kontak: kosong (lembar kontak/strip render ini, mis. frame_audit SELURUH.jpg)")
    for i, b in enumerate(lk):
        tolak += cek_bukti(dasar, b, h, t_render, f"tonton.lembar_kontak[{i}]")
    if not t.get("lembar_hp"):
        tolak.append("tonton.lembar_hp: tidak ada (jalankan keterbacaan_hp.py --lembar)")
    else:
        tolak += cek_bukti(dasar, t["lembar_hp"], h, t_render, "tonton.lembar_hp")
    m, ci = cek_catatan(dasar, t.get("catatan_editor") or {}, h, os.path.basename(a.mp4))
    tolak += m
    la = (d["dengar"] or {}).get("laporan_audio") or []
    if not la:
        tolak.append("dengar.laporan_audio: kosong (laporan audio render ini)")
    for i, b in enumerate(la):
        tolak += cek_bukti(dasar, b, h, t_render, f"dengar.laporan_audio[{i}]")
        p = os.path.join(dasar, b.get("path", ""))
        if b.get("path") and os.path.exists(p):
            ik = ikatan_audio(p, h)
            if ik:
                tolak.append(f"dengar.laporan_audio[{i}]: {b['path']} {ik}")
    print(f"  TONTON: lembar kontak {len(lk)} · lembar HP {'ada' if t.get('lembar_hp') else 'tidak ada'} · catatan "
          f"{ci.get('kata', 0)} kata, timestamp {', '.join(ci.get('timestamp', [])) or '-'}")
    print(f"  DENGAR: laporan audio {len(la)}")
    # (b) KELUHAN
    kp = os.path.join(dasar, d["keluhan"].get("path", ""))
    belum = []
    if not d["keluhan"].get("path") or not os.path.isfile(kp):
        tolak.append(f"keluhan: {d['keluhan'].get('path')!r} tidak ada/bukan berkas (tulis {{\"versi\": 1, \"keluhan\": []}} bila memang tidak ada)")
    else:
        try:
            ks = baca_keluhan(kp)
        except (ValueError, json.JSONDecodeError) as e:
            ks = []; tolak.append(f"keluhan: {kp} rusak: {e}")
        vd = os.path.join(dasar, d["keluhan"]["verdict_dir"]) if d["keluhan"].get("verdict_dir") else \
            os.path.join(os.path.dirname(kp), "qc", "keluhan")
        for k in ks:
            vp = os.path.join(vd, f"{k['id']}_{k['t']:07.2f}s", "VERDICT.md")
            st, pt, cat = status_verdict(vp, h)
            if st != "diputus":
                tolak.append(f"keluhan {k['id']} @ {k['t']:.2f} dtk: VERDICT {st} untuk render ini ({vp}); jalankan g12_regresi_keluhan.py dan isi")
                continue
            ms = cek_strip(os.path.dirname(vp), h, t_render, f"keluhan {k['id']} @ {k['t']:.2f} dtk", k["t"])
            tolak += ms
            if not cat:
                tolak.append(f"keluhan {k['id']}: PUTUSAN tanpa catatan tonton ({vp})")
            elif pt == "BELUM TERATASI" and not ms:
                belum.append(f"{k['id']} @ {k['t']:.2f} dtk \"{k['teks'][:50]}\"")
        print(f"  KELUHAN: {len(ks)} · diserahkan dengan putusan BELUM TERATASI: {len(belum)}")
    for b in belum:
        print(f"    KEPUTUSAN EDITOR: diserahkan walau BELUM TERATASI: {b}")
    # angka ukur terlampir (bukan syarat)
    lampiran = []
    for u in d.get("ukur") or []:
        p = os.path.join(dasar, u.get("json", ""))
        if not os.path.exists(p):
            print(f"  ukur {u.get('alat')}: {u.get('json')} tidak ada (tidak memblokir)"); continue
        try:
            dalam, n = baca_ukur(p)
        except (ValueError, json.JSONDecodeError) as e:
            print(f"  ukur {u.get('alat')}: {u.get('json')} tidak terbaca ({str(e)[:80]}; tidak memblokir)"); continue
        tua = " · LEBIH TUA DARI RENDER" if os.path.getmtime(p) + 1 < t_render else ""
        st = "DALAM TARGET" if dalam else "DI LUAR TARGET"
        lampiran.append({"alat": u.get("alat"), "json": u.get("json"), "dalam_target": dalam, "butir": n, "basi": bool(tua)})
        print(f"  ukur {u.get('alat')}: {st}{tua}{f' · {n} butir' if n else ''} ({u.get('json')})")
    luar = [x["alat"] for x in lampiran if not x["dalam_target"]]
    if luar:
        print(f"  angka di luar target yang diserahkan sebagai keputusan editor: {', '.join(luar)}")
    if a.json:
        json.dump({"mp4": a.mp4, "md5": h, "diterima": not tolak, "tolak": tolak, "belum_teratasi": belum,
                   "ukur": lampiran, "catatan": ci}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if tolak:
        print("Alasan ditolak:")
        for x in tolak:
            print(f"  - {x}")
        print("SERAH: DITOLAK")
        sys.exit(1)
    print("SERAH: DITERIMA")
    sys.exit(0)


if __name__ == "__main__":
    main()
