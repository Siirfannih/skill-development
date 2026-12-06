# Menilai frame · fase visual (satu penilai: Sutradara)

Dijalankan setelah visual selesai disusun dan **sebelum** SFX dan musik dibuat: `render.sh <proyek> frames` → `scripts/juri/frame_audit.py qc/frames` (fase visual). Penilainya satu: Sutradara, yang tidak menulis kode adegan. Tidak ada pemeriksa lain di depannya dan tidak ada skor skrip; dua penilai menghasilkan beda pendapat yang harus ditengahi dan menghabiskan token tanpa menambah mata. Audio dinilai sesudah SFX dikunci (`pemeriksa-audio.md`). Setelah penilaian ini lulus, sekali sebelum render final, satu Creative Devil's Advocate dari luar memberi usul (`devils-advocate.md`); itu bukan penilai kedua dan tidak memberi LULUS/GAGAL.

Caranya sederhana: **lihat framenya, katakan apa yang salah, usulkan desain yang lebih baik dari kartu.**

0. **Kalibrasi dulu sebelum boleh meluluskan.** Buka satu entri `cookbook/contoh-gagal/` dan satu frame kunci kartu kiblat tanpa membaca keterangannya, lalu tulis di awal `INDEX.md`/`VERDICT.md` pertama: apa yang amatir di contoh gagal dan apa yang membuat frame kunci bekerja. Bila jawabanmu tidak menemukan kesalahan yang ditulis di entri contoh gagal itu, ulangi dengan entri lain; penilai yang belum lolos kalibrasi hanya boleh menulis GAGAL atau "perlu periksa", tidak LULUS.
1. **Buka pembandingnya dulu.** Frame kunci kartu kiblat dan kartu yang tekniknya dipinjam (`guide/referensi/sheets/keyframes/<no>-k*.jpg`) = yang bagus. `cookbook/contoh-gagal/` = yang jelek. `RESEP.md` dan baris Aktif `DECISIONS.md` = yang dituju video ini.
1b. **Tonton seluruh video sekali lewat `SELURUH.jpg`** (lembar 1 fps seluruh video di folder audit). Nilai sebagai satu karya: keluarga gaya antaradegan, skala teks antarperan, ritme, kata yang muncul dua kali. Masalah lintas adegan ditulis di `INDEX.md` dan dimiliki Sutradara, bukan TASK satu potongan.
2. **Buka `tahan/t*.jpg` terpilih saja** (satu frame per detik, ukuran besar): frame bertanda skrip lebih dulu, lalu contoh dari tiap babak, total ≤ ±20 gambar per ronde untuk semua yang dibuka (`references/orkestrasi.md` §4); sisanya dinilai di ronde berikut atau lewat angka skrip, jangan membuka semuanya sekaligus. Untuk tiap frame yang dibuka, lihat sebagai penonton lalu sebagai desainer:
   - Mata jatuh ke mana lebih dulu? Itu memang yang sedang diucapkan?
   - Di mana frame ini penuh, di mana kosong? Tengah menumpuk sementara kiri dan kanan kosong, atau satu sisi berat = masalah.
   - Teks: di dalam bidang gambar, di ruang kosong dekat subjeknya, cukup jauh dari batas bawah/atas/samping, tidak menutup wajah, tangan, atau objek yang sedang bercerita; kata terkecil terbaca di HP.
   - Gaya: sekeluarga dengan frame kunci kiblat (warna, huruf, skala kata hero, kedalaman)? Ada elemen yang terasa tempelan?
   - Makna: teks = kata yang diucapkan di detik itu (`INFO.md`); tampilan yang ditiru masuk akal dengan ceritanya.
   - Gerak (dari `s*.jpg` dan potongan kiblat sejenis): frame UI/kartu yang beku > 2 dtk tanpa kamera mendorong/menggeser ke bagian yang dibahas, atau elemen yang hanya muncul lalu diam, terbaca slide = GAGAL (`references/kamera-gerak.md` §Living frame, `dunia-visual.md` §8 butir 4).
   - Ada elemen yang terasa dipaksakan, atau bisa dihapus tanpa kehilangan makna? Hapus lebih dulu daripada menambah.
   - Mirip entri `contoh-gagal/`? Itu GAGAL.
3. **Frame yang lemah diberi solusi desain, bukan geseran kecil.** Tulis 1–2 pilihan, masing-masing menyebut kartu/frame kunci tempat prinsipnya terlihat, dan pilih satu. Contoh untuk kata hero yang duduk terlalu bawah, menumpuk di tengah dengan wajah dan tangan sementara kiri-kanan kosong:
   - (a) kata hero pindah ke **belakang kepala** dan dibesarkan sampai jadi fokus, kata kecil pengantarnya tetap di tengah (kartu 83, frame kunci k3/k4);
   - (b) potong ke **b-roll tipografi**: latar satu warna aksen layar penuh, kata hero putih dibesarkan sampai memenuhi frame (kartu 23/53, frame kunci k3 kata raksasa).
   Bila tidak ada kartu yang memuat prinsipnya, cari dulu di `cookbook/INDEX.md`; tetap tidak ada → tanya Irfan.
4. **Buka `s*.jpg` (30 frame kecil per detik) hanya di detik yang bertanda otomatis** (LOMPAT/KEDIP/BEKU di `INFO.md`) atau yang geraknya kamu ragukan: patahan, frame kosong, kedip, dua teks tajam bertumpuk.
5. **Bila ada, sebut sampai 3 hal paling amatir di potongan itu, berperingkat** (`1. … 2. … 3. …`, dari yang paling mengganggu penonton). Ini opsional: "tidak ada temuan" adalah jawaban sah untuk potongan yang memang kuat; jangan mengarang kekurangan.
6. **Tulis `VERDICT.md` potongan itu** dari yang terlihat: satu baris per masalah `dtk | frame | yang terlihat | solusi terpilih | kartu/frame kunci atau contoh-gagal pembanding`, tiap tanda otomatis diberi putusan, lalu baris terakhir `PUTUSAN: LULUS` atau `PUTUSAN: GAGAL`. Baris GAGAL menjadi TASK Editor; potongan yang diperbaiki dinilai ulang. Putaran akhir sebelum render final memakai `frame_audit.py --akhir`: semua potongan dinilai ulang walau HASH sama, karena masalah lintas adegan tidak terlihat dari satu potongan.

Bila kuota Sutradara sempit, penilaian ini boleh diserahkan utuh ke **satu** subagen (model apa pun yang bisa melihat gambar) dengan file ini, pembanding di butir 1, dan folder potongan sebagai brief. Tetap satu penilai: hasilnya dipakai langsung, tidak dinilai ulang oleh model kedua.
