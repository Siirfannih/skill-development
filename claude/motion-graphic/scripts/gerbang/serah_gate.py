#!/usr/bin/env python3
"""serah_gate: SATU-SATUNYA pemblokir sebelum render diserahkan. Editor dulu, alat kedua.

Batas teknis untuk md5 render ini. Status tidak menjamin review independen atau izin pemilik.
  (a) TONTON + DENGAR: ada lembar kontak/strip render ini, lembar kontak skala HP (keterbacaan_hp.py), laporan audio,
      dan catatan tonton yang ditulis editor sendiri (baris `MD5_RENDER:`, observasi di luar templat,
      >= 2 timestamp m:ss yang ditonton). Setiap bukti tercatat dengan md5_render yang sama, berkasnya ada, dibuat
      setelah render (mtime), dan bila berupa teks tidak menyebut md5 render lain.
      Video tanpa trek perlu acuan brief di dengar.tanpa_trek dan laporan_audio kosong.
      Laporan audio wajib TERIKAT isinya ke render ini: JSON g01_g10_audio.py --json punya kunci "render_md5" = md5
      render ini; laporan teks lain (.md/.txt/.log) menyebut md5 render ini. Stempel md5_render di manifest saja tidak
      cukup (F002 audit agy 10 Des: laporan render lama tanpa md5 sempat lolos).
  (b) KELUHAN: setiap timestamp di keluhan.json punya VERDICT g12 dengan MD5_RENDER render ini dan baris PUTUSAN, DAN
      strip frame-nya dari render ini: strip.jpg ada, JPEG, > 0 frame, tidak lebih tua dari render, dan strip.json
      (ditulis g12_regresi_keluhan.py) memuat render_md5 = md5 render ini dan strip_md5 = md5 strip.jpg. VERDICT tulisan
      tangan tanpa strip, atau strip render lama, ditolak (temuan A2/B2 F001 putaran 2).
      Putusan BELUM TERATASI tidak memblokir (itu keputusan editor) tetapi dicetak di depan.
  (c) TONTON PENUH: tonton.lembar_tonton menunjuk manifest lembar_tonton.py untuk render ini: md5 render cocok, fps >= 4,
      lebar sel >= 960 px, cakupan dari awal sampai akhir durasi render (toleransi 2 sampel), berkas lembar ada dan md5-nya
      cocok. Lembar 2 fps di 480 px atau hanya rentang yang berubah = DITOLAK.
  (d) SKILL DIMUAT: blok `skill: {commit, dimuat}` dari brief scripts/ops/brief_pekerja.py; commit = sha git, dimuat
      memuat bacaan sesuai mode full, focused-v1 atau focused-v2.
  (e) PENONTON != PEMBANGUN: `pembangun.sesi` dan `penonton.sesi` terisi dan berbeda, dan catatan tonton ditulis penonton
      (baris `PENULIS: <id sesi penonton>`). Pembangun yang menonton karyanya sendiri bukan bukti tonton.
  (f) PROYEK (dengan --proyek DIR): DECISIONS.md dan kunci taste ada (proyek warisan diisi fase 1-2 dulu). Rantai tambalan
      skrip render > 1 lapis dicetak sebagai PERINGATAN (rantai_tambal.py), tidak menolak.
Angka alat ukur (frame_statis termasuk jeda mati, kedip, gerak_sfx, sambung_sfx, G1-G12, keterbacaan_hp) TIDAK wajib dalam target; dilampirkan dari `ukur` manifest
dan dicetak apa adanya, termasuk yang di luar target, supaya keputusan editor terlihat. Lampiran boleh JSON
(`ukur_*.json`, keluaran --json alat ukur) atau JSON Lines (`ukur_*.jsonl`, catatan render.sh: satu butir per baris);
lampiran yang tidak terbaca dicetak "tidak terbaca" dan tidak memblokir.

Manifest: spec/schema/bukti-indera.schema.json. Kerangka: `serah_gate.py render.mp4 --buat [--proyek dir]`.

Pakai:  python3 serah_gate.py render.mp4 [--manifest qc/bukti-indera.json] [--buat] [--proyek dir]
        (--proyek tanpa --buat = periksa syarat proyek (f); dengan --buat = folder yang dicari bukti)
Keluar: 0 SERAH: DITERIMA · 1 SERAH: DITOLAK · 2 masukan tidak ada / manifest rusak.
"""
import argparse, glob, json, os, re, sys
import io
import sqlite3
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from qc_recovery import record, follow

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _bukti_media import gambar, media, cek_audio, cek_sel
from _indera_umum import md5  # noqa: E402
from g12_regresi_keluhan import baca_keluhan, status_verdict  # noqa: E402
from _proyek import cek_blok_skill, commit_skill, syarat_proyek  # noqa: E402
from lembar_tonton import FPS_MIN, LEBAR_MIN  # noqa: E402

RE_MD5 = re.compile(r"\b[0-9a-f]{32}\b")
RE_TS = re.compile(r"\b\d{1,2}:\d{2}(?:[.,]\d+)?\b")
TEKS = (".md", ".txt", ".json", ".log", ".csv", ".yaml", ".yml")
TEMPLAT_CATATAN = """# Catatan tonton editor
MD5_RENDER: {md5}
RENDER: {mp4}
PENULIS: ISI-id-sesi-penonton

Ditulis PENONTON (bukan pembangun). Buka semua lembar_tonton.py (seluruh durasi, 4 fps, 960 px) + crop 100 %, lembar skala
HP, dan dengarkan. Tulis dengan kata sendiri apa yang terlihat dan terdengar, sebut timestamp (m:ss). Hapus petunjuk ini.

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
    if nama.startswith("tonton."):
        m += gambar(p, nama)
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
            if v != h:
                return f"render_md5 {v} bukan md5 render ini ({h})"
            hasil = j.get("hasil")
            if not isinstance(hasil, dict) or not any(isinstance(row, dict) and
                    (row.get("angka") or row.get("data")) for row in hasil.values()):
                return "hasil pengukuran audio kosong, sertakan hasil g01_g10_audio atau catatan dengar .md"
            return None
        return ("tidak terikat md5 render ini: tidak ada kunci \"render_md5\" (jalankan ulang g01_g10_audio.py --json "
                "pada render ini)")
    if h not in teks:
        return f"tidak terikat md5 render ini: md5 {h} tidak disebut di isi laporan (tulis baris `MD5_RENDER: {h}`)"
    isi = re.sub(r"(?im)^\s*(?:#|MD5_RENDER:|RENDER:|PENULIS:).*", "", teks.replace(h, ""))
    if not any(c.isalpha() for c in isi) or isi.strip().lower() in ("render", "not run", "belum diperiksa"):
        return "laporan tanpa pengukuran atau catatan dengar"
    return None


def cek_strip(vk, h, t_render, nama, t_keluhan=None):
    """Strip keluhan (folder VERDICT) harus bukti frame render ini. -> daftar masalah (kosong = sah)."""
    sp, sj = os.path.join(vk, "strip.jpg"), os.path.join(vk, "strip.json")
    saran = "jalankan g12_regresi_keluhan.py pada render ini lalu tonton strip-nya"
    if not os.path.exists(sp) or os.path.getsize(sp) == 0:
        return [f"{nama}: strip.jpg tidak ada di {vk} ({saran})"]
    m = gambar(sp, nama)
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


def cek_catatan(dasar, c, h, mp4, dur):
    p = os.path.join(dasar, c.get("path", ""))
    if not c.get("path") or not os.path.isfile(p):
        return [f"catatan_editor: berkas {c.get('path')!r} tidak ada"], {}
    teks = open(p, encoding="utf-8", errors="replace").read()
    m = []
    mm = re.search(r"^MD5_RENDER:\s*([0-9a-f]{32})", teks, re.M)
    if not mm or mm.group(1) != h:
        m.append(f"catatan_editor: baris MD5_RENDER {'tidak ada' if not mm else mm.group(1)} (render ini {h})")
    templat = set(l.strip() for l in TEMPLAT_CATATAN.format(md5=h, mp4=mp4).splitlines() if l.strip())
    isi = [l for l in teks.splitlines() if l.strip() and l.strip() not in templat
           and not re.match(r"^(#|MD5_RENDER:|RENDER:|PENULIS:)", l.strip())]
    kata = len(" ".join(isi).split())
    ts = set(RE_TS.findall(" ".join(isi)))
    if not any(c.isalpha() for c in RE_TS.sub("", " ".join(isi))):
        m.append("catatan_editor: observasi tidak ada")
    waktu = set()
    for waktu_teks in ts:
        menit, detik = waktu_teks.replace(",", ".").split(":")
        pos = 60 * int(menit) + float(detik)
        if float(detik) >= 60 or dur is None or pos >= dur:
            m.append(f"catatan_editor: {waktu_teks} di luar durasi atau format salah")
        waktu.add(pos)
    if len(waktu) < 2:
        m.append(f"catatan_editor: {len(ts)} timestamp (minimal 2 momen yang ditonton, format m:ss)")
    return m, {"kata": kata, "timestamp": sorted(ts)}


def durasi_render(mp4):
    """Durasi render (dtk) dari ffprobe; None bila tidak terbaca (ffprobe tidak ada = pasang ffmpeg; bukan render)."""
    import shutil, subprocess
    if not shutil.which("ffprobe"):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", mp4],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def cek_lembar_tonton(dasar, ref, h, mp4, info, dur):
    """(c) tonton penuh: manifest lembar_tonton.py untuk render ini. -> (masalah, ringkasan)."""
    saran = f"jalankan lembar_tonton.py {os.path.basename(mp4)} --out <qc>/lembar_tonton lalu tonton semua lembarnya"
    if not isinstance(ref, dict) or not ref.get("path"):
        return [f"tonton.lembar_tonton: tidak ada (definisi tonton penuh; {saran})"], {}
    p = os.path.join(dasar, ref["path"])
    if not os.path.isfile(p):
        return [f"tonton.lembar_tonton: {ref['path']} tidak ada ({saran})"], {}
    try:
        j = json.load(open(p, encoding="utf-8"))
        if not isinstance(j, dict):
            raise ValueError("bukan objek")
    except (ValueError, json.JSONDecodeError) as e:
        return [f"tonton.lembar_tonton: {ref['path']} rusak ({e})"], {}
    m = []
    if (j.get("render") or {}).get("md5") != h:
        m.append(f"tonton.lembar_tonton: dibuat dari md5 {(j.get('render') or {}).get('md5')}, render ini {h} ({saran})")
    fps, lebar = j.get("fps"), j.get("lebar_sel")
    if not isinstance(fps, (int, float)) or fps < FPS_MIN:
        m.append(f"tonton.lembar_tonton: {fps} fps (minimal {FPS_MIN:g}; cacat 0,3 dtk lolos di sampel jarang)")
    if not isinstance(lebar, (int, float)) or lebar < LEBAR_MIN:
        m.append(f"tonton.lembar_tonton: sel {lebar} px (minimal {LEBAR_MIN}; sorot meleset beberapa piksel tidak terlihat)")
    c = j.get("cakupan") or {}
    awal, akhir, n = c.get("awal"), c.get("akhir"), c.get("frame")
    if dur is None:
        m.append("tonton.lembar_tonton: durasi render tidak terbaca (ffprobe tidak ada atau render bukan video), cakupan "
                 "tidak bisa dibuktikan")
    elif not all(isinstance(x, (int, float)) for x in (awal, akhir, n)) or not isinstance(fps, (int, float)) or fps <= 0:
        m.append("tonton.lembar_tonton: cakupan awal/akhir/frame tidak ada")
    else:
        tol = 2.0 / fps
        if abs(awal) > tol or abs(akhir - dur) > tol or abs(n - dur * fps) > 2:
            m.append(f"tonton.lembar_tonton: cakupan {awal:.2f}-{akhir:.2f} dtk, {n} frame; render {dur:.2f} dtk "
                     f"(tonton penuh = seluruh durasi, bukan rentang yang berubah)")
    ls = j.get("lembar") or []
    if not ls:
        m.append("tonton.lembar_tonton: daftar lembar kosong")
    total = 0
    for i, x in enumerate(ls):
        q = os.path.join(os.path.dirname(p), str(x.get("path", "")))
        if not os.path.isfile(q):
            m.append(f"tonton.lembar_tonton: lembar {x.get('path')} tidak ada"); break
        if x.get("md5") and md5(q) != x["md5"]:
            m.append(f"tonton.lembar_tonton: lembar {x.get('path')} diganti sesudah dibuat (md5 tidak cocok)"); break
        if not x.get("md5"):
            m.append("tonton.lembar_tonton: md5 lembar tidak ada")
        if not m:
            m += cek_sel(mp4, info, q, lebar, fps, x.get("sel"), i == 0)
            if not m:
                total += x["sel"]
    if not m and total != n:
        m.append("tonton.lembar_tonton: jumlah sel berbeda dari cakupan")
    return m, {"fps": fps, "lebar": lebar, "lembar": len(ls), "crop": len(j.get("crop") or []), "cakupan": c}


def cek_sesi(d, dasar):
    """(e) penonton != pembangun, catatan ditulis penonton. -> daftar masalah."""
    m = []
    pb = str((d.get("pembangun") or {}).get("sesi") or "").strip()
    pn = str((d.get("penonton") or {}).get("sesi") or "").strip()
    isi = lambda v: v and not v.upper().startswith("ISI")
    if not isi(pb):
        m.append("pembangun.sesi: kosong (id sesi/agen yang membangun render ini)")
    if not isi(pn):
        m.append("penonton.sesi: kosong (id sesi/agen penonton steril yang menonton render ini)")
    if isi(pb) and isi(pn) and pb == pn:
        m.append(f"penonton.sesi = pembangun.sesi ({pn}): pembangun tidak menonton karyanya sendiri sebagai bukti; "
                 "jalankan penonton steril di sesi lain")
    c = (d.get("tonton") or {}).get("catatan_editor") or {}
    p = os.path.join(dasar, c.get("path", "")) if c.get("path") else None
    if p and os.path.isfile(p) and isi(pn):
        mm = re.search(r"^PENULIS:\s*(\S+)", open(p, encoding="utf-8", errors="replace").read(), re.M)
        if not mm or mm.group(1) != pn:
            m.append(f"catatan tonton: PENULIS {mm.group(1) if mm else 'tidak ada'}, bukan penonton.sesi {pn} "
                     "(catatan ditulis penonton steril)")
    return m


def cek_proyek(proyek):
    """(f) -> (masalah, peringatan)."""
    tolak = syarat_proyek(proyek)
    warn = []
    try:
        from rantai_tambal import lapisan, skrip_render
        for sk in skrip_render(proyek):
            ls = lapisan(sk, proyek)
            if len(ls) > 1:
                warn.append(f"rantai tambalan {os.path.relpath(sk, proyek)}: {len(ls)} lapis "
                            f"({' -> '.join(x for x, _ in ls)}); konsolidasikan ke sumber (revisi-orkestrasi.md §3)")
    except Exception as e:  # meteran pendukung, tidak memblokir
        warn.append(f"rantai_tambal tidak terbaca ({str(e)[:80]})")
    return tolak, warn


def buat(mp4, manifest, proyek, h):
    dasar = os.path.dirname(os.path.abspath(manifest))
    rel = lambda p: os.path.relpath(p, dasar)
    cari = lambda pola: sorted(glob.glob(os.path.join(proyek, "**", pola), recursive=True), key=os.path.getmtime)
    kontak = [p for p in cari("SELURUH.jpg") + cari("strip*.jpg") + cari("statis_*.jpg") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    hp = [p for p in cari("*.hp.jpg") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    audio_baru = [p for p in cari("*audio*.md") + cari("*audio*.json") + cari("*earshot*") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    audio = [p for p in audio_baru if ikatan_audio(p, h) is None]
    lepas = [(p, ikatan_audio(p, h)) for p in audio_baru if p not in audio]
    lt = [p for p in cari("lembar_tonton.json") if os.path.getmtime(p) >= os.path.getmtime(mp4)]
    ukur = cari("ukur_*.json")
    ukur += [p for p in cari("ukur_*.jsonl") if p[:-1] not in ukur]  # catatan render.sh; .json sejenis didahulukan
    keluhan = (cari("keluhan.json") or [os.path.join(proyek, "keluhan.json")])[-1]
    catatan = os.path.join(dasar, "catatan_tonton.md")
    if not os.path.exists(catatan):
        open(catatan, "w", encoding="utf-8").write(TEMPLAT_CATATAN.format(md5=h, mp4=os.path.basename(mp4)))
    d = {"versi": 1, "render": {"path": rel(mp4), "md5": h},
         "skill": {"commit": commit_skill() or "ISI: commit skill dari brief", "dimuat": ["ISI: salin dari brief pekerja"]},
         "pembangun": {"sesi": "ISI: id sesi pembangun"}, "penonton": {"sesi": "ISI: id sesi penonton steril"},
         "tonton": {"lembar_tonton": {"path": rel(lt[-1]) if lt else "ISI: jalankan lembar_tonton.py"},
                    "lembar_kontak": [{"path": rel(p), "md5_render": h} for p in kontak[-3:]],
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


def check(a, manifest, raw, h):
    d = json.loads(raw)
    for k in ("render", "tonton", "dengar", "keluhan"):
        if not isinstance(d.get(k), dict):
            raise ValueError(f"kunci {k} salah (lihat spec/schema/bukti-indera.schema.json)")
    dasar = os.path.dirname(os.path.abspath(manifest)); t_render = os.path.getmtime(a.mp4)
    tolak, info, peringatan = [], [], []
    print(f"serah_gate {a.mp4}\n  md5 render {h}\n  manifest {manifest}")
    # (d) skill dimuat, (e) penonton != pembangun
    tolak += cek_blok_skill(d.get("skill"))
    tolak += cek_sesi(d, dasar)
    # (f) syarat proyek
    if a.proyek:
        tp, peringatan = cek_proyek(a.proyek)
        tolak += tp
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
    trek, dur = media(a.mp4), durasi_render(a.mp4)
    m, ci = cek_catatan(dasar, t.get("catatan_editor") or {}, h, os.path.basename(a.mp4), dur)
    tolak += m
    ml, lti = cek_lembar_tonton(dasar, t.get("lembar_tonton"), h, a.mp4, trek, dur)
    tolak += ml
    la = (d["dengar"] or {}).get("laporan_audio") or []
    tolak += cek_audio(a.mp4, trek, d["dengar"] or {})
    for i, b in enumerate(la):
        tolak += cek_bukti(dasar, b, h, t_render, f"dengar.laporan_audio[{i}]")
        p = os.path.join(dasar, b.get("path", ""))
        if b.get("path") and os.path.isfile(p):
            ik = ikatan_audio(p, h)
            if ik:
                tolak.append(f"dengar.laporan_audio[{i}]: {b['path']} {ik}")
    print(f"  TONTON: lembar kontak {len(lk)} · lembar HP {'ada' if t.get('lembar_hp') else 'tidak ada'} · catatan "
          f"{ci.get('kata', 0)} kata, timestamp {', '.join(ci.get('timestamp', [])) or '-'}")
    print(f"  TONTON PENUH: " + (f"{lti.get('lembar')} lembar @ {lti.get('fps')} fps, sel {lti.get('lebar')} px, "
                                 f"{lti.get('crop')} crop, cakupan {(lti.get('cakupan') or {}).get('awal')}-"
                                 f"{(lti.get('cakupan') or {}).get('akhir')} dtk" if lti else "tidak ada"))
    print(f"  SESI: pembangun {(d.get('pembangun') or {}).get('sesi')} · penonton {(d.get('penonton') or {}).get('sesi')} · "
          f"skill {str((d.get('skill') or {}).get('commit'))[:12]}")
    print("  DENGAR: tanpa trek sesuai pernyataan brief" if trek and not trek[2] and not la and (d["dengar"] or {}).get("tanpa_trek")
          else f"  DENGAR: laporan audio {len(la)}")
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
    for w in peringatan:
        print(f"  PERINGATAN (tidak menolak): {w}")
    return dict(tolak=tolak, belum_teratasi=belum, peringatan=peringatan, ukur=lampiran, catatan=ci)


def assess(a, manifest, raw, h):
    if not h:
        return {"tolak": [f"render {a.mp4} tidak ada"]}, 2
    if raw is None:
        return {"tolak": [f"manifest {manifest} tidak ada. Buat kerangkanya dengan --buat"]}, 1
    try:
        result = check(a, str(manifest), raw, h)
        if md5(a.mp4) != h or manifest.read_bytes() != raw:
            result["tolak"].append("berkas berubah selama pemeriksaan")
        return result, int(bool(result["tolak"]))
    except (ValueError, TypeError, AttributeError, KeyError, IndexError, OSError, OverflowError) as exc:
        return {"tolak": [f"manifest atau bukti tidak dapat diperiksa: {exc}"]}, 2


def kind_of(reasons):
    # Triage evidence conflicts. This label is never an inference of intent.
    conflict = ("bukan md5", "render lain", "berubah selama", "lebih tua dari render",
                "diganti sesudah", "bukan penonton", "penonton.sesi = pembangun.sesi",
                "tidak cocok", "dibuat dari md5", "di luar durasi", "bukan gambar",
                "bukti milik render lain", "gambar gagal didekode")
    if any(word in reason for word in conflict for reason in reasons):
        return "integrity"
    return "missing"


def archive(a, manifest, raw, h, result):
    from _pulih import recover, _eligible
    root = Path(a.mp4).absolute().parent / "qc" / ".qc-recovery"
    key = "video:" + Path(a.mp4).name
    reasons = result["tolak"]
    reviewers = []
    try:
        obj = json.loads(raw or b"{}")
        for role in ("pembangun", "penonton"):
            name = obj.get(role, {}).get("sesi")
            if isinstance(name, str) and name.strip():
                reviewers.append(name.strip())
    except (ValueError, AttributeError, TypeError):
        pass
    event = record(root, key, kind_of(reasons), list(reasons), raw, h, passed=not reasons,
                   meta={"reviewers": reviewers, "case_file": str(Path(a.mp4).absolute())})
    if not event:
        return
    if event["state"] == "verify" and _eligible(reasons):
        attempt = recover(Path(a.mp4), manifest, root, reasons)
        candidate = attempt["manifest"]
        if candidate:
            new = Path(candidate)
            # A candidate is never a new reviewer attestation.
            with redirect_stdout(io.StringIO()):
                retry, rc = assess(a, new, new.read_bytes(), h)
            attempt.update(recheck=retry, technical_ok=rc == 0)
        event = follow(root, event, "rebuild", "independent" if candidate else "verify",
                       recovery=attempt, reasons=reasons)
        if candidate:
            print("Kandidat:", candidate, "· cek teknis:", "sesuai" if rc == 0 else "gagal")
        print(*attempt["actions"])
    result["recovery"] = dict(event, root=str(root))
    print(f"Arsip {root} · #{event['id']} · {event['state']} · {event['action']}")
    if event["state"] in ("independent","owner") and not reasons:
        result["tolak"].append("Sengketa bukti masih terbuka. Tinjau secara independen sebelum uji ulang.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--manifest", help="bawaan: <folder mp4>/qc/bukti-indera.json")
    ap.add_argument("--buat", action="store_true", help="tulis kerangka manifest + templat catatan tonton")
    ap.add_argument("--proyek", help="folder proyek untuk --buat (bawaan: folder induk mp4)")
    ap.add_argument("--json", help="tulis hasil serah_gate (termasuk angka ukur terlampir)")
    a = ap.parse_args()
    manifest = Path(a.manifest) if a.manifest else Path(a.mp4).absolute().parent / "qc/bukti-indera.json"
    h = md5(a.mp4) if Path(a.mp4).is_file() else None
    if a.buat:
        if not h:
            ap.error("render tidak ada")
        manifest.parent.mkdir(parents=True, exist_ok=True)
        buat(a.mp4, str(manifest), a.proyek or str(Path(a.mp4).absolute().parent.parent), h)
        return
    if a.json and Path(a.json).resolve() in (Path(a.mp4).resolve(), manifest.resolve()):
        ap.error("tujuan laporan menimpa sumber")
    try:
        raw = manifest.read_bytes() if manifest.is_file() else None
        result, rc = assess(a, manifest, raw, h)
    except OSError as exc:
        raw = None
        result, rc = {"tolak": [f"manifest tidak dapat dibaca: {exc}"]}, 2
    try:
        archive(a, manifest, raw, h, result)
    except (OSError, ValueError, sqlite3.Error) as exc:
        result["tolak"].append(f"Arsip pemulihan belum tersimpan: {exc}")
        rc = 2
    result.update(mp4=a.mp4, md5=h, diterima=not result["tolak"], cakupan="bukti_teknis",
                  review_independen="tidak_diverifikasi", persetujuan_pemilik="tidak_diverifikasi")
    if a.json:
        Path(a.json).write_text(json.dumps(result, ensure_ascii=False, indent=1))
    if result["tolak"]:
        print("Alasan ditolak:")
        for x in result["tolak"]:
            print(f"  - {x}")
        print("SERAH: DITOLAK")
        sys.exit(rc or 1)
    print("SERAH: DITERIMA (bukti teknis saja). Review independen dan izin pemilik tidak diverifikasi.")


if __name__ == "__main__":
    main()
