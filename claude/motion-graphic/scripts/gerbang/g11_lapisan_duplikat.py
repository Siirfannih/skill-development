#!/usr/bin/env python3
"""PINDAH: G11 lapisan duplikat sekarang lint adaptor HyperFrames: adaptor/hyperframes/lint/g11_lapisan_duplikat.py.

scripts/gerbang/ hanya membaca MP4/WAV/manifest netral (R-ENG-02, F006 audit agy 10 Des). Berkas ini hanya penunjuk:
tidak mengukur apa pun dan selalu keluar 2.
"""
import os, sys

BARU = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "adaptor", "hyperframes", "lint",
                                     "g11_lapisan_duplikat.py"))
print(f"PINDAH: G11 = lint adaptor HyperFrames. Jalankan: python3 {BARU} <index.html>")
sys.exit(2)
