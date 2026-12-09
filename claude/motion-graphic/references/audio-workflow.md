# Fase 1 · Rough-Cut & Workflow Sound Design

Audio bukan sekadar angka target di skrip — tujuannya membuat ucapan terasa alami, musik mendukung alur emosi, dan setiap aksi visual punya bobot fisik.

## 1. Audit Rough-Cut Sebelum Sentuh Visual
- **VO tidak dipercepat, fonem tidak dipotong:** potong hanya di jeda mati. Selalu cek jendela ujung potong terhadap audio asli dan transkrip kata agar huruf akhir kata (seperti akhiran `-a` atau konsonan tutup) tidak teriris.
- **Buang pengulangan (*retake*) dan jaga jembatan kalimat:** jangan menyalin mentah daftar potong lama tanpa memeriksa alur bicara. Hapus salah ucap/pengulangan, tetapi pastikan kalimat penghubung ke topik berikutnya tetap utuh agar cerita tidak melompat mendadak.
- **Bersihkan bising pada VO lebih dulu:** ukur lantai bising di jeda (`mix_check.py`). Bila ruangan/hewan/kipas bocor, rapikan langsung di stem VO dengan peredam ringan + gate lembut — **dilarang keras membungkam BGM** hanya untuk menyembunyikan VO kotor.
- **Uji pelafalan TTS sebelum produksi massal:** untuk VO sintetis, render dan dengar **1 kalimat sampel** yang memuat nama merek/istilah lokal sebelum mengunci seluruh naskah VO.

## 2. Workflow Sound Design (Dinamika Cerita, Bukan Level Rata)
Musik harus "dimainkan" mengikuti adegan:
1. **VO menang saat bicara:** suara narator selalu jernih di depan tanpa berebut pita frekuensi mid-high dengan instrumen padat; BGM duduk menopang sebagai lantai energi yang tetap terdengar hidup sesuai karakter video.
2. **Naik saat transisi, montase, & visual bermain:** angkat energi musik untuk mengisi momentum ketika tidak ada vokal utama atau saat pergantian dunia visual.
3. **Jeda (*stop-down*) di momen kunci:** turunkan atau hentikan musik sejenak tepat sebelum kalimat penekanan/punchline agar pesan mendarat tajam, lalu masuk kembali di resolusi.
4. **Ganti cue / energi saat pindah babak:** hindari satu loop datar sepanjang video jika dinamika emosi berubah antar-babak.
5. **Level tayang nyaman:** naikkan gain master dengan bersih hingga nyaman diputar di speaker HP tanpa membuat distorsi atau merusak dinamika ucapan.

## 3. SFX untuk Aksi Nyata
- Pasang cue dari pustaka nyata (`SFXIrfan`, `Kenyset`, `Epidemic`) **hanya bila ada gerak atau perubahan visual yang memicunya** (whip kamera, pop elemen, goresan tulisan tangan, ketik/klik UI, hit/riser penekanan).
- Pastikan **100% timestamp transisi dan flash di kode visual punya pasangan cue di kode audio** (tidak ada kilat atau pergantian adegan bisu).
- Sesuaikan level SFX lewat *sample peak* supaya terasa bertenaga dan bersih tanpa menenggelamkan vokal.

## 4. Peran Skrip (`mix_check.py` & `audio_phone.py`)
Skrip di `scripts/audio/` bertugas sebagai **pagar pengaman kesalahan ekstrem** (musik lenyap, lubang musik liar, bising VO bocor, SFX terlalu keras/terlalu pelan, clipping):
```bash
python3 claude/motion-graphic/scripts/audio/mix_check.py --root <folder_stem>
python3 claude/motion-graphic/scripts/audio/audio_phone.py --root <folder_stem> --gate
```
Temuan GAGAL pada `mix_check.py` wajib dibereskan sebelum render final, bukan diabaikan. Untuk rincian lanjutan keluarga bunyi dan katalog, buka `guide/audio/GUIDE.md` atau `guide/sfx/GUIDE.md` bila diperlukan.
