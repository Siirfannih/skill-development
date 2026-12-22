# DESIGN-CORE: pintu sesi produksi desain statis

Urutan menang: instruksiku di sesi → `projects/<proyek>/` (BRIEF, RESEP, DECISIONS) → profil merek (folder data `merek/<slug>/BRAND.md` + `DESIGN.md` bila ada; `projects/<proyek>/DESIGN.md` menimpa) → kartu cookbook yang dipilih → `guide/` → file ini. `LANTAI.md` tidak dikalahkan kartu atau gaya.

## 1. Mulai dari pesan

Baca permintaan terbaru, salinan final dan acuan visual yang dipilih. Untuk revisi, ubah bagian yang diminta saja. Untuk desain baru, pesan atau naskah pemilik yang sudah jelas cukup sebagai brief. Pada proyek panjang, simpan keputusan dan sumber di `BRIEF.md`.

Pisahkan teks yang akan dibaca penonton dari catatan tim. Saat salinan dikunci, periksa kata tambahan maupun yang hilang. Jika tugasnya juga menulis, pilih bagian relevan di `../script-workshop/SKILL.md`. Pilih komposisi sendiri. Saat perlu alternatif, buka kartu terkait di `cookbook/INDEX.md`. Sketsa dan `templates/RESEP.md` berguna untuk membandingkan arah yang berbeda.

Buka hasil ekspor pada ukuran pemakaian. Apa yang terbaca dulu? Dapatkah penonton melakukan tindakan yang dijanjikan? Pada seri, periksa apakah benda, warna penanda dan isi yang perlu diingat konsisten dari awal sampai akhir. Bila sumber diedit pemilik di tempat lain, gunakan versi terakhir. Simpan sumber yang dapat diedit bersama ekspor proyek.

Untuk proyek berseri yang perlu catatan dan contoh perintah tambahan, lihat `PRODUKSI-SERI.md`.

Bila gambar hanya mengulang judul, coba tunjukkan hal yang mengubah keputusan pembaca. Pilih medium yang paling jelas. Untuk foto, cari di koleksi proyek atau gunakan unggahan. Cek hasil potongan, konteks dan izin. Lihat `../../tools/ASSET-RESOLVER.md` bila perlu.

## 2. Pertimbangan yang paling sering menentukan (P; isi lengkap di `guide/`)
- **Satu fokus per slide**, urutan baca render = urutan BRIEF (HRK-01, HRK-02).
- **Maksimal 2 keluarga huruf**, masing-masing punya peran tertulis di RESEP; serif tidak diselipkan di antara sans tebal tanpa peran (TIP-01).
- **Elemen sekunder** berguna bila memberi konteks tanpa bersaing dengan pesan. Coba hilangkan label atau panel yang hanya mengulangnya (KMP-01, KMP-02).
- **Ruang kosong** dapat mengatur tempo dan arah baca. Pertahankan bila membuat objek atau jeda lebih terasa (KMP-04).
- **Teks lurus** kecuali lengkungnya mengikuti objek yang memberi alasan (TIP-03).
- **Pesan diperas sampai akar**; visual membuktikan akar itu (PSN-01). Tidak menambah copy di luar BRIEF, apalagi yang membocorkan punchline (PSN-02).
- **Karakter hanya bila berfungsi**: muncul di slide yang butuh, dengan kata kerja yang terbaca; pose yang terbaca aneh diganti (KRK-01). Bila ada, ia berbagi panggung dengan teks utama (besar, terpotong tepi, terhubung ke kata kunci), tidak dikecilkan ke pojok (KRK-03, KMP-05).
- **Emosi dari kedalaman, bukan tanda**: puncak/penutup dibangun dari pose yang membawa pesan, cahaya di dalam adegan, gradasi bentuk, lapisan jarak, dan crop (ILS-05). Garis aksi pendek (pop, kilatan, sparkle di sekitar tangan/kepala/kata) dilarang (HND-02).
- **Detail selesai sebelum kirim**: satu arah cahaya per adegan, bayangan dari bentuk bendanya, tumpukan sewarna dipisah bayangan bukan kontur warna latar, wajah dan tangan utuh, sambungan tanpa patahan (ILS-01…04).

## 3. Periksa sesuai hasil yang diminta

Untuk ekspor final, cek teks, kontras, aset, dan tepi potongan pada gambar sebenarnya (`juri/README.md`, `LANTAI.md`). Baca ulang tanpa judul internal atau penjelasan pembuat. Periksa detail ilustrasi dengan zoom bila perlu. Sandingkan halaman jika berurutan. Catat cacat yang memengaruhi pemakaian dan periksa ulang setelah diperbaiki. Jika alat tidak tersedia, laporkan apa yang benar-benar diperiksa dan apa yang belum. Untuk ide atau kritik, jawab pada tahap itu.

Bila juri menandai masalah, periksa ekspor dan dampaknya bagi pembaca sebelum mengubah desain. Lihat `../../tools/QC-RECOVERY.md` untuk membuka arsip atau menyanggah putusan.

## 4. Batas mutlak
- Mengaku ekspor siap pakai sebelum melihat hasilnya.
- Meniru maskot atau logo pihak lain, atau menggunakan aset di luar izinnya (KRK-02).
- Font emoji berwarna di render headless (tidak ter-render); ikon emoji digambar sebagai SVG.
- Menulis ulang slide dari nol saat aku hanya merevisi sebagian.
