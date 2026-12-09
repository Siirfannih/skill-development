#!/usr/bin/env python3
"""Bandingkan rentang buang rough cut skrip vs rough cut pembanding (mis. r7 buatan editor). Bukan gerbang.

  python3 banding_edl.py DIR/peta_waktu.json PEMBANDING.json [--json out.json]

PEMBANDING = JSON dengan `segments` [{src_in, src_out}] (format edl_r7*.json) atau `klip` [{in, out}] (edl.schema.json),
atau peta_waktu.json lain (`removed`). Durasi sumber diambil dari peta_waktu (dur_old).
Keluar: detik buang masing-masing, irisan, presisi = irisan/buang_skrip, recall = irisan/buang_pembanding, IoU, dan
recall per ukuran rentang pembanding (<= 1,5 dtk ~ jeda/filler; > 1,5 dtk ~ take/konten). Pembanding juga bukan kebenaran
mutlak: rentang besar r7 sebagian adalah keputusan isi, yang memang tidak dikerjakan skrip.
"""
import argparse, json


def buang_dari(d, dur):
    if "removed" in d:
        return [tuple(r[:2]) for r in d["removed"]]
    seg = d.get("segments") or d.get("klip")
    keep = sorted((s.get("src_in_snap", s.get("src_in", s.get("in"))), s.get("src_out_snap", s.get("src_out", s.get("out")))) for s in seg)
    out, cur = [], 0.0
    for a, b in keep:
        if a > cur + 1e-6: out.append((cur, a))
        cur = max(cur, b)
    if dur > cur + 1e-6: out.append((cur, dur))
    return out


def irisan(A, B):
    return sum(max(0.0, min(b, d) - max(a, c)) for a, b in A for c, d in B)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("peta"); ap.add_argument("pembanding"); ap.add_argument("--json")
    a = ap.parse_args()
    p = json.load(open(a.peta)); dur = p["dur_old"]
    S = buang_dari(p, dur); R = buang_dari(json.load(open(a.pembanding)), dur)
    ls, lr, li = sum(b - a for a, b in S), sum(b - a for a, b in R), irisan(S, R)
    kecil = [r for r in R if r[1] - r[0] <= 1.5]; besar = [r for r in R if r[1] - r[0] > 1.5]
    hasil = {"durasi_sumber": round(dur, 3), "buang_skrip_dtk": round(ls, 3), "buang_pembanding_dtk": round(lr, 3),
             "hasil_skrip_dtk": round(dur - ls, 3), "hasil_pembanding_dtk": round(dur - lr, 3),
             "irisan_dtk": round(li, 3), "presisi": round(li / ls, 3) if ls else None, "recall": round(li / lr, 3) if lr else None,
             "iou": round(li / (ls + lr - li), 3) if ls + lr - li else None,
             "recall_rentang_kecil": round(irisan(S, kecil) / sum(b - a for a, b in kecil), 3) if kecil else None,
             "recall_rentang_besar": round(irisan(S, besar) / sum(b - a for a, b in besar), 3) if besar else None,
             "rentang_pembanding": [{"mulai": round(a_, 3), "akhir": round(b_, 3), "dur": round(b_ - a_, 3),
                                     "tertangkap": round(irisan(S, [(a_, b_)]) / (b_ - a_), 2)} for a_, b_ in R],
             "rentang_skrip": [{"mulai": round(a_, 3), "akhir": round(b_, 3), "dur": round(b_ - a_, 3),
                                "juga_di_pembanding": round(irisan(R, [(a_, b_)]) / (b_ - a_), 2)} for a_, b_ in S]}
    txt = json.dumps(hasil, indent=1)
    open(a.json, "w").write(txt) if a.json else None
    print({k: v for k, v in hasil.items() if not k.startswith("rentang_")})


if __name__ == "__main__":
    main()
