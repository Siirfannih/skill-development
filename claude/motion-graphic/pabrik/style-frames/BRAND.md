# BRAND.md · nilai pasti merek. Bagian atas (YAML) dibaca mesin; jangan dikarang: nilai yang belum diketahui = "?".
merek: Tuntunly Canvas
slug: tuntunly-canvas
bahasa: [id]
warna:
  latar: "#F9F7F3"    # bg-paper (UI/tuntunly-canvas-v16/tokens.md §1)
  teks: "#141414"     # ink (tokens.md §1)
  aksen: "#7B5CE1"    # accent, satu-satunya aksen (tokens.md §1; canvas-launch-pack/CATATAN-CANVAS.md "aksen ungu #7B5CE1")
  aksen_2: "?"
  negatif: "#C4352B"  # danger (tokens.md §1)
huruf:
  judul:   {keluarga: "Geist", bobot: 650, file: fonts/geist}
  isi:     {keluarga: "Geist", bobot: 400, file: fonts/geist}
  huruf_kedua: {keluarga: "?", peran: "?", frekuensi: "?"}
logo:
  terang: "?"   # logo resmi TIDAK ada di vault (tuntunly-brand/ hanya berisi vox-style); jangan digambar
  gelap:  "?"
  ruang_kosong_min: "?"
format_utama: ["16:9 1920x1080"]
---

# Tuntunly Canvas (proyek uji style frame W5)

Sumber nilai: `UI/tuntunly-canvas-v16/tokens.md` (token desain produk yang disetujui) dan
`~/work/canvas-launch-pack/CATATAN-CANVAS.md` ("kertas #F9F7F3, teks #141414, aksen ungu #7B5CE1, font Geist").
Aturan UI produk (tanpa serif di UI aplikasi) berlaku untuk layar aplikasi, bukan sistem huruf video; huruf video di
uji ini datang dari preset opsional yang dipilih (EDITORIAL_SAAS / CLEAN_EDUCATOR), isi memakai Geist milik brand.
Logo: belum ada berkas resmi di vault. Still uji dibuat tanpa logo.
