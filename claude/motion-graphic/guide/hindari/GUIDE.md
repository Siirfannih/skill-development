# Hindari (cek akhir)

Ini daftar pindai, bukan larangan teknik. Satu tanda dengan alasan tertulis boleh; beberapa tanda bersamaan = video terasa murah/AI.

| Tanda | Kenapa jelek | Cek | Arah perbaikan |
|---|---|---|---|
| Warna kebanyakan | mata tidak tahu fokus | hitung keluarga hue di still | satu aksen + netral, atau maksimalis satu sistem (`../visual/`) |
| Teks tidak beraturan / bertumpuk | dua hal berebut dibaca | still per frasa | dua lapis maks, caption mundur saat penekanan (`../teks/`) |
| Teks > 2 baris / terpotong / dihapus di beat TEKS | terbaca seperti artikel, atau beat bermode TEKS tanpa teks | `caption_lines.py` | pecah klausa; teks beat TEKS selalu tampil, beat VISUAL memang tanpa teks |
| Gerak kaku / linear / fade polos | terasa template | putar 0,5× | easing ekspresif, blur, mask (`../gerak/`) |
| Cutout tidak rapi | terasa tempelan | still 100 % di tepi | matte bersih, feather, cahaya disamakan |
| Kurang smooth / patah | perhatian putus | cut tidak di ketukan | cut di kata/beat/puncak gerak |
| Musik melawan suasana | merusak mood | `pace_read.py` vs musik | kategori dari tempo video (`../audio/`) |
| Suara sumber yang bersih jadi mendem | kualitas turun | `voice_fidelity.py` | sumber bersih cukup gain linear (§14.6) |
| Objek, teks, atau gerak tanpa bunyi | layar terasa mati | `gerbang/gerak_sfx.py` + G1 (`gerbang/g01_g10_audio.py`) | Objek atau gerak penting tanpa bunyi → beri bunyi dari pilarnya (`../sfx/`) |
| Grafik vivid melayang di footage blur | tempelan | still | menyatu atau dunia sendiri |

Daftar lengkap pagar wajib & anti-slop: `../../references/kontrak-wajib.md`.

## Saat merevisi: kesalahan kerja yang berulang

Bukan soal gaya. Sebab umumnya sama: yang diperiksa hanya bagian yang baru diubah, dan yang dinilai hanya apakah gambarnya indah.

| Kesalahan | Tanda di hasil | Yang memeriksa | Cegah |
|---|---|---|---|
| Mempertahankan semuanya | kamera maju lalu mundur, dua titik sama kuat, mata pindah jauh dari teks ke objek | `cek_revisi.py` untuk kamera; mata untuk fokus | arahan menyebut satu fokus dan apa yang dibuang, bukan hanya yang dijaga |
| Memperbaiki satu bagian, merusak yang lain | momen yang disukai hilang; gerak tertinggal setelah bendanya dihapus | `cek_revisi.py` terhadap versi yang diterima | tulis `yang_diubah` sebelum merevisi; di luar itu harus sama |
| Memeriksa terlalu kecil atau terlalu sedikit | tangan lepas, benda melayang, sambungan putus baru terlihat di layar penuh | lembar besar seluruh video | lihat semua frame dan nilai terbesarnya, bukan contoh pertama |
| Menganggap versi lama pasti benar | cacat lama ikut lolos karena "sama dengan sebelumnya" | ukur terhadap tujuan geraknya | versi lama mengunci yang dipuji, bukan yang belum dikomentari |
| Memperbaiki pelaksanaan sebelum menguji alasan | benda digambar makin rapi padahal tidak punya arti | mata orang yang belum tahu ceritanya | tanya per benda: untuk apa, menempel pada apa, siapa yang memakainya |
| Gerak lama ditulis ulang untuk menambah aksi | laju cepat, pelan, cepat lagi; terasa dipercepat | `cek_revisi.py` untuk kursor | aksi baru menumpang pada jalur, waktu, dan kurva yang sudah disukai |
| Menafsirkan arahan tanpa menunjukkannya | satu putaran penuh salah arah | pemilik, lewat gambar diam | simpan gambar yang ditunjuk pemilik sebagai acuan; tunjukkan gambar diam sebelum menggerakkan |
| Bunyi dipilih dari nama gerak | terdengar lebih cepat dari gambarnya, atau muncul dan hilang mendadak | `cek_revisi.py` (`sfx_lembut`), telinga | pilih dari benda yang bersentuhan; bunyi lembut lahir dan hilang bertahap |
| Aturan tertulis tetapi tidak dijalankan | kesalahan yang sama muncul lagi setelah dicatat | skrip | yang terukur dijadikan pemeriksaan otomatis |

Arti benda, emosi, dan apakah ceritanya sampai tidak bisa dinilai skrip.

## Cara memutuskan
- **[QC-01] Gerbang mengukur kegagalan seperti dialami penonton** · kelas P · cek: sebelum menyatakan lulus/selesai
  - Pemicu: menulis, memilih, atau menjalankan gerbang QC; atau menyatakan sebuah keluhan sudah beres.
  - Anti-pola: angka agregat atau proksi yang lulus sementara kegagalan yang dirasakan tetap ada: loudness terintegrasi lulus tetapi musik hilang di beberapa detik; onset tertutup tetapi bunyi habis di tengah gerak; teks tidak bertabrakan tetapi urutan bacanya datar; ukuran di file antara (WAV, render bisu) lulus tetapi file kiriman tidak.
  - Invarian: tiap gerbang mengukur atribut yang dinamai keluhan atau brief, secara lokal (per frame, atau jendela ≤ 1 dtk), di file kiriman sesudah encode; tiap keluhan punya gerbang yang menyebutnya. Encode AAC menaikkan true peak ±0,8 dB, jadi plafon limiter master diberi jarak itu dari target.
  - Karena: proksi yang lulus menghentikan pencarian tepat sebelum kesalahan yang akan dilihat pemilik.
  - Boleh: angka agregat tetap dilaporkan sebagai tambahan, bukan pengganti.
  - Gerbang: daftar gerbang proyek punya kolom "keluhan yang ditangkap", "lokal?", "diukur di file kiriman?"; ada baris yang kosong = belum lulus.
