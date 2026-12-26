# Skill sebagai alat penghemat token untuk model kuat, dan penuntun untuk model kecil
Masalah: pemilik melaporkan pemakaian model + skill sekitar 2x token dibanding tanpa skill dengan mutu mirip. Data mentah uji itu belum ditemukan, jadi penyebabnya belum bisa ditunjuk.
Bukti dari satu film 90 detik yang dibuat tanpa membaca SKILL.md: agen editor 326 giliran, konteks rata-rata 518 ribu token per giliran (maks 965 ribu), 442 gambar dibuka. Bila konteks tiap giliran dijaga di bawah 150 ribu, bacaannya 48 juta, bukan 169 juta (hitungan ideal, tanpa biaya memulai sesi baru). Seluruh `references/` + SKILL.md + AGENTS.md hanya 183 KB. Kesimpulan sementara: sesi yang terlalu panjang jauh lebih mahal daripada instruksi, dan "tanpa skill" tidak otomatis hemat.

## Bagian A · diterapkan (alat dan daftar kesalahan, atas permintaan pemilik)
- `adaptor/html-seek/render_cepat.mjs`: render ulang sebagian + uji sisa adegan.
- `scripts/gerbang/cek_revisi.py`: pembanding revisi, termasuk ujung bunyi lembut. `scripts/audio/sfx_vet.py` yang lama hanya menggagalkan 1 dari 4 rekaman napas yang dikeluhkan.
- `hooks/penjaga_kirim.py`: opsional, tidak terpasang.
- Tabel kesalahan revisi di `guide/hindari/GUIDE.md`, dan penunjuk di `SKILL.md`, `references/build-engines.md`, `references/delivery-gate.md`.

## Bagian B · usulan, belum diterapkan
1. **Dua pintu di SKILL.md.** Model kuat menerima tujuan, brief, keputusan terkunci, hal yang ditolak, dan daftar alat; tidak diarahkan membaca `guide/` atau `cookbook/`. Model kecil masuk lewat jalur langkah demi langkah, preset, dan contoh jadi (seperti `EASY.md` di vox-vector-draw).
2. **Satu sesi pekerja per adegan atau per putaran.** Keadaan dibawa oleh berkas (keputusan, momen terkunci, gerbang.json), bukan oleh riwayat percakapan. Mulai sesi baru saat konteks melewati sekitar 150 ribu token.
3. **Skrip melaporkan yang salah saja.** Gambar dibuka hanya untuk bagian yang berubah atau ditandai; lembar penuh sekali sebelum serah.
4. **Tiap instruksi harus lulus uji tanpa.** Bila model kuat menghasilkan mutu sama tanpa instruksi itu, instruksinya pindah ke jalur model kecil atau dihapus.

## Cara membuktikan B
Satu brief pendek (15 detik), empat kombinasi: model kuat dan model kecil, masing-masing dengan pintu barunya dan tanpa skill. Dicatat: token masuk, token keluar, giliran, menit, jumlah putaran sampai diterima. Pemilik menilai tanpa label. Target: model kuat memakai token lebih sedikit daripada tanpa skill dengan nilai setara; model kecil naik nilainya.
Belum terpecahkan dan belum ada buktinya: model kecil menghasilkan video yang lebih baik dengan skill.

Hasil cek: lihat pesan commit. Bagian B belum diuji.
Dampak: A menambah pilihan alat; alur lama tidak berubah. B mengubah cara semua sesi video mulai.
Level: Behavior
Persetujuan: A ya, permintaan langsung untuk digabung ke main (2026-12-26); B menunggu
