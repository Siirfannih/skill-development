# Pesan: satu slide, satu akar

**Tujuan.** Setiap slide membuktikan satu kalimat. Visual dipilih karena membuktikan kalimat itu, bukan karena mengisi ruang.

## Cara
- Tulis akar pesan carousel dalam satu kalimat, lalu akar per slide. Bila akar satu slide butuh "dan", pecah jadi dua slide atau buang satu.
- Tanya "artinya apa?" sampai ketemu hal yang bisa digambar. Contoh pola: "AI gak bisa X" → AI bingung / hasilnya generik → tunjukkan contoh hasil AI yang ngawur di samping pesan.
- Lalu tanya "di mana penonton mengalami kalimat ini?". Bila jawabannya situasi nyata (membuka editor dan ketemu halaman putih, menunggu balasan klien), gambar situasi itu sebagai adegan dengan ruang dan kedalaman; metafora bahan maskot atau motif merek dipakai hanya bila situasinya tidak bisa digambar.
- Bila slide mengutip orang nyata, pasang foto orang itu di slide yang sama; bila membahas produk atau karakter nyata, pakai gambar aslinya. Tanpa wajah, pembaca tidak tahu siapa yang bicara dan kutipannya terasa karangan. Sumber dan izin gambar dicatat di `assets/manifest.json` (KRK-02). Bila model yang bekerja tidak boleh mengambil atau menempel foto orang nyata (Claude termasuk), ia tetap mendesain slide untuk foto itu: slot seukuran foto final yang sudah lolos KMP-04/KMP-05 (bukan kotak kecil yang meninggalkan ruang mati), keterangan nama terpasang, lalu di serah terima langsung meminta pemilik memasukkan foto dan menyebut sumber yang aman (mis. Wikimedia Commons).
- Copy diambil persis dari BRIEF. Anotasi UI kecil (label tool, timestamp, nama file) boleh sebagai dekorasi dunia, asal tidak menambah klaim.

## Cara memutuskan
- **[PSN-01] Visual membuktikan akar pesan** · kelas P · cek: BRIEF + sketsa
  - Pemicu: kolom "Bukti visual" di BRIEF kosong, atau berisi hiasan ("biar ramai", "karakter lucu").
  - Anti-pola: slide berisi banyak elemen menarik yang tidak satu pun membuktikan kalimat utamanya, sehingga tidak ada fokus.
  - Invarian: isi kolom "Bukti visual" per slide dengan satu kalimat sebab-akibat ("X membuktikan Y karena Z"); hapus elemen yang tidak menyumbang ke kalimat itu atau ke dunia visual bersama.
  - Karena: pembaca menggeser slide dalam ±1–2 detik; slide tanpa satu bukti yang jelas terasa ramai tapi kosong.
  - Boleh: elemen dunia (header chrome, tekstur) yang sama di semua slide tidak perlu membuktikan pesan.
  - Gerbang: tunjukkan slide + kalimat bukti di RESEP/TAHAP.
- **[PSN-02] Tidak ada copy di luar BRIEF** · kelas P · cek: sebelum kirim
  - Pemicu: kamu (atau subagen) menambah label, anotasi, log, atau kalimat penjelas.
  - Anti-pola: teks tambahan yang menjelaskan atau membocorkan punchline slide berikutnya, atau mengubah makna copy.
  - Invarian: bandingkan semua teks yang ter-render dengan copy di BRIEF; teks di luar BRIEF hanya boleh berupa label UI netral (nama file, nomor halaman, timestamp, nama tool) yang tidak membuat klaim.
  - Karena: punchline yang terbocor kehilangan efek; copy tambahan menggeser pesan dari yang aku tulis.
  - Boleh: label UI dunia (contoh: "carousel.fig", "01 / 05").
  - Gerbang: diff teks render vs BRIEF (juri teks bila tersedia; sampai itu, daftar teks ditulis di TAHAP).
