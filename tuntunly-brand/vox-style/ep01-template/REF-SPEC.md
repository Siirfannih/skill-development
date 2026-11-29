# REF-SPEC · Tuntunly Vox (dari ref.mp4, 1920x1080, 29,97 fps, 56,4 dtk; bahan di luar repo)

Diukur dari frame (bukan nama file): contact sheet 2 fps seluruh video + strip 10 fps di 0,0–1,2 (teks), 14,2–15,4 (wipe), 16,7–17,9 (morph). Aset referensi milik pihak ketiga: hanya gaya dan pola struktur yang diambil.

| Dimensi | Terukur di referensi | Alasan (kenapa ia bekerja) | Dipakai di Tuntunly Vox | Toleransi |
|---|---|---|---|---|
| Kamera | Statis head-on; scene detection (ambang 0,25) menemukan **0 potongan**: semua pergantian lewat wipe/morph | Mata tidak lelah; gerak = informasi | Kamera diam di dalam bingkai; ganti ide = wipe/iris/kolaps, ganti skala = potong-zoom pada kata yang mengganti ide (C20) | tidak ada pan/zoom halus kamera |
| Medan warna | Krem #EFEBE6 dominan; medan penuh oranye bakar #D94A26, hijau tua #16443E; magenta sekali (hook) | Ganti medan = ganti babak/ide, tanpa potongan | Krem merek #EAE6E0 67 % durasi; bakar #B9471C, hijau tua #0F4A2E (turunan), kuning merek untuk close-up | 1 medan per adegan |
| Gambar | Vektor datar, tanpa outline, tanpa gradien (kecuali gelombang 0:21) | Terbaca di thumbnail; terasa "dirancang" | Semua benda SVG datar dari token | tanpa outline/bayangan selain kontak |
| Tekstur | Grain kertas kontinu di seluruh frame, termasuk medan warna | Menghilangkan rasa digital/plastik | Tile kertas nyata 768 px, multiply 0,15, diam | tidak berkedip per frame |
| Teks | Sans tebal kecil (≈ 2,5 % tinggi frame), tengah; kata muncul satu-satu (≈ 3 f/kata), kata datang abu + lebih kecil lalu jadi tinta | Teks mengikuti suara, tidak mendahului | Geist 700 84 px (9:16 butuh lebih besar), kata naik dari mask di onset VO, kata aktif berwarna aksen medan; kata kunci Geist 300 italic | maks 4 kata/frasa, 2 baris |
| Gerak benda | Merakit diri dengan pegas, orbit, jatuh, path dashoffset, duplikasi 1→banyak | Gerak = mekanisme yang dijelaskan | `kit/gerak.ts` (pegas, rakit, langkah, gambarGaris, duplikasi, napas) | overshoot hanya pada benda, tidak pada teks |
| Transisi | Wipe oranye naik dari bawah ±5 f (0:14,5); lingkaran hijau turun menutupi (0:17); morph bentuk → latar | Transisi = arah ruang, bukan efek | Wipe 12 f, iris (dorong ke titik) 16 f, kolaps (medan → bentuk) 14 f | tanpa crossfade |
| Tokoh | Mulai 0:35: manusia datar, kepala kecil, mata titik, tanpa mulut | Netral, tidak lip-sync | `kit/Puppet.tsx` | tanpa mulut, tanpa maskot hewan |
| Ritme | Ganti komposisi ±2–3 dtk; ±4–5 peristiwa / 10 dtk | — | Peristiwa dari onset kata VO; ganti bingkai/medan ≤ 4 dtk | lihat GAP.md audit |
| Audio | VO energik + bed lo-fi + SFX padat di setiap gerak (dari ringkasan analysis.md; audio referensi tidak didengar agen) | — | `kit/sfx-peta.json`: satu peristiwa = satu file | whoosh < 1/dtk |
