# asal aset di assets/ui tidak dicek alat
Origin: [S] session finding via audit sela (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: pekerja subagen a1 mengambil frame dari reel Instagram pihak ketiga (folder referensi unduhan sesi v3: @minions, @figma, @speedy_devv) ke `assets/ui/` dan memberinya label "… dengan Claude". Tidak ada alat yang menolak; ditangkap audit sela. Diganti tile kode (D-07).
Evidence: DECISIONS.md D-07; `assets/ui/_tidak_dipakai/`.
Suggested lesson: `assets/ui/SUMBER.md` wajib satu baris per berkas (asal, pengambil, disetujui oleh), dicek negatif_cek/gerbang; brief pekerja menyebut "referensi ≠ aset tayang".
