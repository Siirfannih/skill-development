#!/usr/bin/env python3
"""Alat ukur sambungan SFX: di mana bunyi bertumpuk, dan apakah tumpukan itu tersambung atau bertabrakan.

Indera, bukan polisi (KEPUTUSAN #9: editor dulu, alat kedua). Pengganti angka "maks N cue per detik" (usulan
KEPUTUSAN #23): SFX terasa spam bukan karena jumlahnya, tetapi karena (1) dua bunyi di pita yang sama bertumpuk tanpa
masuk/keluar, (2) bunyi berurutan di posisi dan level yang sama. Alat ini melaporkan fakta per pasangan dan saran;
keputusan sambungan tetap milik editor (cue `sambung` / mix_cues.py --sambung). Prinsipnya: references/audio-editor.md
"Memahami bunyi".

Data:
  cues.json            t_mulai, durasi, onset_ms/puncak_ms, pitch, pan, level/gain (turunkan_cue.py / editor)
  sfx_katalog.json     ekor_ms (sampai -40 dB dari puncak), kepala/ekor {pusat_hz, pita rendah <400 / tengah / tinggi >3000}
                       (katalog_sfx.py; katalog lama tanpa data ini diukur ulang dari berkasnya)
  --log-sambung        opsional: JSON keputusan sambungan mix_cues.py --log-sambung (fade yang benar-benar dipakai).
                       Tanpa log, diasumsikan TANPA fade (mixer lama / NLE lain).

Temuan:
  tabrakan    pasangan yang ekor A masih berbunyi >= --tumpang-min-ms setelah onset B, pita ekor A = pita kepala B,
              dan tanpa fade-out ekor A (log: fade_out_ms 0 / mati, atau tanpa log). Dua bunyi di pita sama saling
              menutupi: telinga mendengar gumpalan, bukan dua gerak.
  tumpang     pasangan bertumpuk lain (pita beda, atau sudah di-fade): dicetak sebagai informasi.
  seragam     >= 3 cue berurutan berjarak < 0,5 dtk dengan berkas kelas sama, pan sama, dan level/gain sama:
              "posisi sama, volume sama" (keluhan R14). Informasi + saran selang level/pan.
Titik awal --tumpang-min-ms 30: arahan pemilik review R14 (fade ekor selesai +-10-30 ms setelah onset berikutnya); tumpang
lebih pendek dari itu tidak terdengar sebagai dua bunyi. Ubah bila telinga editor berkata lain.

Pakai:  python3 sambung_sfx.py cues.json [--katalog sfx_katalog.json] [--log-sambung sambung.json] [--json out.json]
Keluar: 0 DALAM TARGET (tanpa tabrakan) · 1 DI LUAR TARGET (ada tabrakan; angka ukur, serah_gate hanya melampirkan)
        · 2 masukan tidak ada.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio"))
from _indera_umum import fmt_t, putusan  # noqa: E402


def data_berkas(m, cache):
    if all(k in m for k in ("ekor_ms", "kepala", "ekor")):
        return m["ekor_ms"], m["kepala"], m["ekor"]
    p = m.get("path")
    if p not in cache:
        import katalog_sfx as ks, soundfile as sf
        x, sr = sf.read(p, always_2d=True)
        cache[p] = ks.kepala_ekor(x.mean(1), sr, m.get("onset_ms"))
    return cache[p]


def pasangan(cues, kat, log, tumpang_min_ms):
    cache = {}; item = []
    for c in sorted(cues, key=lambda c: c["t_mulai"]):
        m = kat.get(c.get("berkas"))
        if not m:
            continue
        pit = c.get("pitch", 1.0) or 1.0
        em, kep, ek = data_berkas(m, cache)
        dalam = c.get("mulai_dalam_berkas", 0.0)
        t_on = c["t_mulai"] + max(0.0, c.get("onset_ms", c.get("puncak_ms", 0)) / 1000 / pit - dalam)
        t_ekor = c["t_mulai"] + min(c.get("durasi", 1e9), max(0.0, em / 1000 / pit - dalam))
        item.append({"c": c, "t_on": t_on, "t_ekor": t_ekor, "kepala": kep, "ekor": ek, "kelas": m.get("kelas")})
    item.sort(key=lambda z: z["t_on"])
    keputusan = {(p["a"], p["b"]): p for p in (log or {}).get("pasangan", [])}
    hasil = []
    for k in range(1, len(item)):
        B = item[k]; A = None
        for q in range(k - 1, -1, -1):
            if item[q]["t_ekor"] > B["t_on"] + 1e-4 and item[q]["t_on"] < B["t_on"]:
                A = item[q]; break
        if A is None:
            continue
        tum = (A["t_ekor"] - B["t_on"]) * 1000
        sama = A["ekor"].get("pita") == B["kepala"].get("pita")
        kp = keputusan.get((A["c"]["id"], B["c"]["id"]))
        fo = (kp or {}).get("fade_out_ms", 0.0) or 0.0
        jenis = "tabrakan" if (sama and tum >= tumpang_min_ms and fo <= 0) else "tumpang"
        hasil.append({"a": A["c"]["id"], "b": B["c"]["id"], "t": round(B["t_on"], 3), "tumpang_ms": round(tum),
                      "pita_ekor_a": A["ekor"].get("pita"), "pusat_ekor_a_hz": A["ekor"].get("pusat_hz"),
                      "pita_kepala_b": B["kepala"].get("pita"), "pusat_kepala_b_hz": B["kepala"].get("pusat_hz"),
                      "pita_sama": sama, "fade_out_ms": fo, "fade_in_ms": (kp or {}).get("fade_in_ms", 0.0),
                      "sumber_fade": "log mixer" if kp else ("log mixer: tidak ada pasangan ini" if log else "tanpa log (diasumsikan tanpa fade)"),
                      "jenis": jenis})
    return hasil, item


def seragam(item, jarak=0.5, n_min=3):
    out = []; run = [item[0]] if item else []
    def lvl(c):
        return round(c.get("gain_db", c.get("level_target_db_vs_vo", 0.0)), 1)
    for z in item[1:]:
        p = run[-1]
        if (z["t_on"] - p["t_on"] < jarak and z["kelas"] == p["kelas"] and z["c"].get("pan") == p["c"].get("pan")
                and lvl(z["c"]) == lvl(p["c"])):
            run.append(z)
        else:
            if len(run) >= n_min:
                out.append(run)
            run = [z]
    if len(run) >= n_min:
        out.append(run)
    return [{"t0": round(r[0]["t_on"], 3), "t1": round(r[-1]["t_on"], 3), "n": len(r), "kelas": r[0]["kelas"],
             "cue": [z["c"]["id"] for z in r]} for r in out]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cues"); ap.add_argument("--katalog"); ap.add_argument("--log-sambung")
    ap.add_argument("--tumpang-min-ms", type=float, default=30.0); ap.add_argument("--json")
    a = ap.parse_args(argv)
    if not os.path.exists(a.cues):
        print(f"tidak ada: {a.cues}"); return 2
    doc = json.load(open(a.cues)); cues = doc.get("cues", doc) if isinstance(doc, dict) else doc
    kp = a.katalog or (doc.get("sumber") or {}).get("katalog") if isinstance(doc, dict) else a.katalog
    if not kp or not os.path.exists(kp):
        print(f"katalog SFX tidak ada ({kp}); beri --katalog"); return 2
    kat = json.load(open(kp))["berkas"]
    log = json.load(open(a.log_sambung)) if a.log_sambung else None
    ps, item = pasangan(cues, kat, log, a.tumpang_min_ms)
    tab = [p for p in ps if p["jenis"] == "tabrakan"]; sg = seragam(item)
    baris = [f"cue {len(item)}; pasangan bertumpuk {len(ps)} (tabrakan {len(tab)}, tersambung/beda pita {len(ps) - len(tab)}); "
             f"deret seragam {len(sg)}" + ("" if log else "; tanpa --log-sambung: fade diasumsikan tidak ada")]
    for p in ps:
        baris.append(f"  {fmt_t(p['t'])} {p['a']} -> {p['b']}: ekor {p['pita_ekor_a']} {p['pusat_ekor_a_hz']:.0f} Hz / kepala "
                     f"{p['pita_kepala_b']} {p['pusat_kepala_b_hz']:.0f} Hz, tumpang {p['tumpang_ms']} ms, fade-out {p['fade_out_ms']:g} ms"
                     f" [{p['jenis'].upper() if p['jenis'] == 'tabrakan' else p['jenis']}]")
    for r in sg:
        baris.append(f"  seragam {fmt_t(r['t0'])}-{fmt_t(r['t1'])}: {r['n']} cue {r['kelas']} pan & level sama ({', '.join(r['cue'])})")
    saran = []
    if tab:
        saran.append(f"{len(tab)} tabrakan: ekor dan kepala di pita yang sama tanpa fade. Biarkan mix_cues.py menyambung (bawaan) "
                     "atau tulis `sambung` di cue B (fade_out_ms pendek 10-20 ms bila pita sama); bila tabrakan itu disengaja "
                     "(gumpalan sebagai aksen), catat alasannya. Jangan buang gerak/cue demi angka.")
    if sg:
        saran.append("deret seragam: berselang-selingkan level (aksen vs pengiring, -2 dB tiap cue kedua) atau pan, atau "
                     "pilih varian berbeda; jumlah cue tidak perlu dikurangi")
    return putusan("sambung_sfx", not tab, baris, saran, a.json,
                   {"pasangan": ps, "tabrakan": tab, "seragam": sg, "log_sambung": a.log_sambung,
                    "tumpang_min_ms": a.tumpang_min_ms})


if __name__ == "__main__":
    sys.exit(main())
