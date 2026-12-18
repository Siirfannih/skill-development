# PRD · Kurikulum agen kreatif P0–P3

18 Desember 2026 · pemilik Irfan · sumber awal main 98a83779 · target integrasi Skill Development dan paket portabel untuk Seira

## Hasil yang harus dirasakan

Agen yang menerima naskah final langsung mendesain visual. Agen yang hanya diminta memotong jeda langsung menangani revisi. Agen yang belum bisa memilih sudut mendapat contoh pada bagian itu saja. Satu orang dapat menggunakan ketiga pola ini dalam proyek yang sama. Tidak ada tes masuk, urutan bab wajib atau pemisahan menurut harga model.

Hal yang diwariskan lintas merek adalah metode. Segmentasi bisa berdasarkan situasi, kebutuhan dan kesiapan bertindak. Nama segmen, pesan, persona, bahasa, fakta produk dan penawaran mengikuti brief. Jangan menganggap pengalaman atau data contoh sebagai fakta proyek. Pemilik tetap memutuskan arah, naskah, storyboard dan penggunaan kredit. Gerbang produksi serta privasi proyek tetap berlaku.

## Alur minimum

Pilih titik masuk berdasarkan hasil berikut yang diminta. Jika sudah mampu, lewati kurikulum. Jika perlu satu petunjuk, baca L1 dari indeks. Jika keputusan belum jelas, ambil L2 untuk domain itu. Jika prinsip belum dapat diterapkan, ambil satu L3. Gunakan jawaban pendek dan rujukan sumber untuk meneruskan keputusan. Riwayat pembelajaran tidak perlu masuk ke brief Worker.

| Titik masuk | Pemicu | Keputusan yang diteruskan |
|---|---|---|
| Understanding | Ide kabur atau klaim belum terbukti | Situasi, segmen, manfaat tunggal, status bukti |
| Creative exploration | Sudut lemah atau terlalu generik | Pembuka, perubahan persepsi dan bukti yang bisa ditampilkan |
| Narrative | Perlu menulis atau merapikan ucapan | Narasi, jembatan sebab, sumber, status persetujuan |
| Visual direction | Belum jelas apa yang dilihat | Titik fokus, aksi, perubahan keadaan dan alasan layout |
| Storyboarding | Perlu panel, timing atau kontinuitas | ID beat, kondisi awal dan akhir, suara, waktu perkiraan atau terukur |
| Production | Sudah siap membangun atau ada revisi | ID versi, kutipan asli, bagian yang dijaga, delta dan bukti hasil |

## P0 · Pemetaan dan pemisahan pengetahuan

**Masalah.** Materi audiens yang berguna lintas industri bercampur dengan preferensi personal. Beberapa salinan lokal tidak memiliki berkas rujukan yang sama. Hasil yang dibutuhkan adalah inventaris yang dapat diperiksa tanpa membuka semua isi.

**Implementasi.** curriculum/sources.json menunjuk berkas asal dan bagian relevan menurut domain, termasuk batas merek dan peran alat. Pemeriksaan jalur dilakukan di luar sesi kreatif dengan route.py audit. Kartu universal tetap mandiri bila rujukan penuh tidak tersedia. Sumber pengajaran, preferensi merek, alat dan evaluasi dipisahkan. Materi proyek privat tidak disalin ke paket.

**Terima bila** enam domain dapat ditemukan, setiap jalur utama terdaftar dan ada di main, sumber yang hilang dilaporkan, tidak ada contoh merek atau rubrik evaluasi otomatis disisipkan ke tugas umum. Lokasi Mac dan main diperiksa terpisah. Jika sumber hilang, jangan mengklaim sudah membacanya.

## P1 · Progressive Disclosure

**Implementasi.** SKILL.md berupa pintu kecil yang bisa dipakai tanpa Python. INDEX.json untuk pemanggil mesin. route.py show memilih satu domain dan satu tingkat, dengan panduan dan kondisi berhenti. L2 dan L3 disimpan per file agar pemanggil tidak perlu mengirim seluruh folder. Jalur naskah dan video menggunakan tautan singkat ke pintu yang sama. Tidak ada pemuatan otomatis pada startup.

**Terima bila** permintaan eksplisit untuk melewati bantuan menghasilkan nol materi belajar, nama model tidak menentukan kemampuan, permintaan visual tidak mengambil modul lain, dan agen bisa langsung menuju storyboard atau produksi. Anggaran implementasi versi awal untuk satu respons panduan 1 KiB, metode atau kasus 3 KiB per file. Anggaran berlaku untuk materi pengajaran saja. Instruksi asli dan bukti tidak boleh terpotong.

## P2 · Belajar melalui kasus

**Implementasi.** Satu pasangan contoh rekaan per domain dengan perbedaan yang dapat dilihat, alasan, tugas transfer dan cara memeriksa hasil. Prioritas awal mencakup kekuatan bukti, pemilihan sudut dan demonstrasi visual. Tambahkan kasus baru hanya jika menunjukkan kesalahan berbeda. Simpan kunci evaluasi di luar paket yang dibaca agen. Jangan mencampur contoh rekaan dengan hasil yang sudah disetujui pemilik.

**Terima bila** setiap contoh menjelaskan kapan metode gagal, agen bisa mencoba masalah lain tanpa menyalin objek dan gaya, dan contoh tidak muncul pada L1/L2. Peninjau hasil menentukan apakah transfer benar. Tidak ada pengulas model tambahan pada perencanaan.

## P3 · Profil kemampuan lokal opsional

**Implementasi.** Profil di luar repo, terpisah menurut ruang kerja, agen, versi model, versi kurikulum dan domain. Simpan ID bukti anonim unik dan hasil yang dinilai oleh pemilik atau pemanggil tepercaya. Jangan simpan naskah, prompt, identitas klien, rahasia atau penalaran. Tanpa profil mulai dari L1 bila bantuan diminta. Pilihan level eksplisit menang.

**Default yang dapat dibalik.** Koreksi pada satu domain mengusulkan metode, koreksi berurutan mengusulkan contoh. Dua keberhasilan transfer mandiri yang berbeda mengembalikan bantuan ke minimum. Materi yang pernah dibaca tidak dihitung sebagai keberhasilan. Ini heuristik awal untuk rekomendasi, bukan nilai kecerdasan. Versi model baru memakai profil baru. Profil tidak memperluas izin dan tidak mengubah bobot model.

**Terima bila** bukti berulang tidak menambah skor, koreksi narasi tidak memengaruhi visual, proses baru dapat memakai profil yang sama, profil tidak dipaketkan dan pilihan skip tetap tersedia. Bila penyimpanan tidak tersedia, gunakan rute manual tanpa mengaku ingat sesi sebelumnya.

## Penggunaan dan pengukuran

- Ide dari nol bisa berhenti setelah satu sudut. Hanya bila produksi diminta, lanjutkan ke naskah dan storyboard, lalu mekanisme proyek yang sudah ada. Tanpa VO gunakan estimasi, kemudian cocokkan ulang dengan rekaman.
- Naskah final langsung menuju visual. Jika user hanya mengubah teks, pertahankan keputusan lain dan buka panduan revisi seperlunya.
- Pada pemakaian normal ukur byte atau token pengajaran terpisah dari brief, jumlah koreksi, pengulangan kesalahan dan transfer mandiri. Catat waktu sampai hasil diterima jika tersedia. Jangan menyimpulkan penghematan token dari ukuran file.
- Paket Seira memuat pintu, kartu dan alat opsional. Gunakan file selektif. Jika antarmuka hanya menerima teks, tempel hanya petunjuk satu domain. Integrasi permanen memerlukan akses berkas atau penyimpanan yang didukung host.
- Rilis melalui main dan salinan lokal yang mempertahankan edit pengguna. Untuk menonaktifkan, lewati pintu kurikulum, pertahankan file profil dan lanjutkan jalur produksi lama. Tidak ada migrasi proyek, pelatihan bobot, pembuatan video atau peluncuran agen dalam lingkup rilis ini.

## Bukti dan batas

Periksa jalur, anggaran, kebocoran konteks, perubahan profil, contoh dan isi paket secara lokal. Perilaku model, kualitas artistik dan kompatibilitas antarmuka Seira hanya dapat dinilai dari penggunaan aktual. Keputusan aktivasi layanan eksternal tetap pada pemilik.
