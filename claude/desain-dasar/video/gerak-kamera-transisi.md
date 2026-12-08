# Gerak, kamera, dan transisi

Dibuka sebelum menulis animasi apa pun (UI atau video), saat memilih gerak kamera atau transisi, dan saat gerak terasa lambat, mekanis, atau tanpa alasan. Teks bergerak: `kinetic-typography.md`.

## Inti

Gerak adalah informasi: ia menunjukkan dari mana sesuatu datang, apa yang berubah, dan apa yang penting. Gerak tanpa tujuan membuat penonton menunggu dan melelahkan mata. Karena itu setiap gerak **punya nama tujuan** sebelum dibuat: umpan balik, konsistensi ruang (asal dan tujuan), penanda keadaan, mencegah lompatan, penjelasan, atau kesenangan. Tujuan yang tidak bisa dinamai berarti gerak itu tidak dibuat.

Seberapa sering gerak dilihat menentukan takarannya: yang dilihat ratusan kali sehari (pintasan keyboard, menu yang sering dibuka) tidak dianimasikan; yang dilihat puluhan kali sangat halus; yang jarang atau sekali (pembuka video, keberhasilan) boleh membawa kesenangan.

Kamera di video adalah mata penonton. Gerak kamera punya makna (mendekat = tegang atau intim, menjauh = konteks atau sendirian) dan harus punya alasan cerita, bukan untuk mengisi waktu.

## Cara memutuskan

### Gerak elemen

1. **Gerbang frekuensi**, lalu **nama tujuan** (di atas).
2. **Beri peran** pada tiap elemen yang bergerak: pemimpin (bergerak dulu, paling jauh), pendukung (lebih kecil, menyusul), hiasan (hanya memudar atau diam), statis. Bila dua elemen ingin jadi pemimpin, itu masalah hierarki (`../dasar/hierarki-visual.md`), bukan masalah gerak.
3. **Hubungan antar pasangan**: bersamaan (bagian dari satu benda atau satu momen), tumpang (stagger: urutan bermakna dan keduanya boleh terlihat bersama), atau berurutan (hanya bila tampil bersamaan akan terlihat rusak). Urutan tanpa makna hanyalah penundaan.
4. **Satu gerak masuk per wadah**: bila panel masuk, isinya sudah ada di dalamnya; jangan menganimasikan wadah lalu anak-anaknya lagi.
5. **Easing**: masuk dan keluar memakai ease-out (cepat lalu melambat); berpindah di layar memakai ease-in-out; perubahan warna dan hover memakai ease ringan; gerak konstan memakai linear. Ease-in (pelan di awal) dihindari untuk elemen antarmuka karena menunda momen yang sedang ditonton.
6. **Keluar lebih singkat dan serentak**, dan lewat jalur yang sama dengan masuknya.
7. **Mulai dari sesuatu, bukan dari nol**: skala awal sekitar 0,95, bukan 0; muncul dari arah pemicunya (menu dari tombolnya), dialog di tengah.
8. **Tahan interupsi**: gerak yang bisa dipicu berulang harus bisa berbalik dari posisi saat itu; gestur dan benda berbobot memakai spring.
9. **Hormati gerak berkurang**: sediakan versi tanpa geser, parallax, dan pantulan (pudar singkat atau langsung), tetapi umpan balik tetap ada.
10. **Satukan indera**: visual, bunyi, dan getar terjadi di frame yang sama, hanya pada momen bermakna.
11. **Dua prinsip animasi klasik yang paling tahan pakai**: perlambatan di awal dan akhir gerak (easing) dan ikutan (bagian pendukung menyusul sedikit setelah benda utama berhenti), ditambah lintasan melengkung dan penataan panggung yang jelas. Daftar prinsip klasik lain dibuat untuk tokoh fisik, bukan antarmuka; jangan dipakai sebagai daftar wajib.

### Kamera (video)

12. **Pilih gerak dari maknanya**: geser (pan) mengikuti atau mengungkap; dongak/tunduk (tilt) memberi skala atau wibawa; maju (push-in) membangun tegang atau dekat; mundur (pull-out) memberi konteks; berjalan samping (truck) memberi momentum; naik-turun (crane) memberi skala; melengkung (arc) memberi dinamika; genggam tangan memberi kesan mentah; pindah fokus (rack focus) memindah perhatian antar lapisan; geser cepat (whip) untuk ganti topik berenergi.
13. **Kamera patuh pada ucapan**: tiba di objek saat kata yang merujuknya mulai, bertahan sampai kata berikutnya; mengikuti satu objek fokus dari awal sampai selesai.
14. **Isi diam di dunianya, kamera yang bergerak**; parallax datang dari kamera yang melewati lapisan (`lapisan-kedalaman.md`).
15. **Frame yang ditahan lama** diberi drift kecil kecuali isinya harus dibaca teliti.

### Transisi

16. **Transisi adalah logika ruang**, bukan efek: adegan berikut ada di dalam yang sekarang (masuk menembus layar atau objek); detail ke konteks (mundur); topik sebelah (geser ke samping); babak berganti (dunia berganti, boleh dengan potong keras pada ketukan). Frame akhir A disiapkan sebagai frame awal B.
17. **Transisi tidak menutup pesan** yang masih perlu dibaca; potong keras tanpa gerak cukup diberi bunyi klik atau diam, bukan desis.

## Angka bawaan

Panduan, bisa diubah per proyek.

- Durasi antarmuka: umpan balik tekan 100 sampai 160 ms; tooltip 125 sampai 200 ms; menu tarik 150 sampai 250 ms; dialog dan laci 200 sampai 500 ms; sebagian besar di bawah 300 ms.
- Stagger antarmuka: 30 sampai 80 ms antar item, total sekitar ≤ 300 ms; momen promosi yang dilihat sekali 100 sampai 150 ms per langkah dengan masuk 0,5 sampai 0,6 detik.
- Contoh kurva ease-out kuat: `cubic-bezier(0.23, 1, 0.32, 1)`; ease-in-out kuat: `cubic-bezier(0.77, 0, 0.175, 1)`.
- Spring: pantulan kecil (sekitar 0,1 sampai 0,3), hanya untuk gestur dan momen bermain.
- Tekan: skala sekitar 0,96 sampai 0,97.
- Video: drift saat menahan frame sekitar 1 sampai 3 % skala; maju pelan sekitar 100 ke 115 % dalam 1 sampai 2 detik untuk membangun tegang; guncang tabrakan kecil dan cepat mereda, tidak berulang tanpa henti.
- Properti yang dianimasikan di web: transform dan opacity (murah dan halus); hindari menganimasikan lebar, tinggi, dan posisi tata letak.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Palet perintah yang dibuka puluhan kali sehari meluncur 300 ms | Tampil langsung | Gerak pada hal yang sering membuat lambat |
| Panel meluncur masuk, lalu tiap baris di dalamnya muncul bergantian | Panel meluncur dengan isi sudah di dalamnya | Dua lapis masuk = dua kali menunggu |
| Semua item stagger 100 ms dengan jarak dan durasi sama | Pemimpin lebih jauh dan lebih dulu; pendukung singkat | Seragam terasa mekanis |
| Kamera zoom pelan di setiap shot tanpa sebab | Push-in hanya saat cerita menegang; shot lain drift kecil atau diam | Gerak kamera membawa makna |
| Crossfade di setiap pergantian adegan | Transisi yang menjelaskan hubungan ruang | Penonton tahu dari mana adegan datang |

## Cara mengecek

- **Tulis tujuan satu kata** untuk setiap gerak; yang kosong dihapus.
- **Tonton setengah kecepatan atau frame demi frame**: jeda, tabrakan, lompatan, dan gerak yang tidak sinkron dengan ucapan terlihat di sini.
- **Picu berulang dengan cepat** (antarmuka): gerak berbalik dengan mulus, tidak mulai ulang dari nol.
- **Nyalakan gerak berkurang**: umpan balik tetap ada, gerak besar hilang.
- **Cek sinkron**: bunyi dan visual jatuh di frame yang sama.

## Kode sumber

L01, L04, L05, L07, D06, D07, R06, R08, R11, K. Arti kode: `../SUMBER.md`.
