# CATATAN uji buta 6

## Bagian SKILL.md yang membingungkan / kurang
- Tidak ada templat untuk 3 orang (adegan 1) dan tidak ada pemecah "tangan memegang tangan" (ibu-anak). Saya pakai `Pair` hanya untuk tata letak lalu menaruh figur sendiri: jatuh ke jalur "bebas" yang SKILL anggap lanjutan, tanpa panduan.
- Tidak ada build anak/skala kepala anak: `height` dikecilkan hanya membuat orang dewasa mini; hasil anak tampak seperti dewasa pendek. Check SCALE menandainya sehingga saya pakai `extra` (tebakan).
- `size` pada PropSpec = lebar/ukuran `ref`, sedangkan tabel ukuran SKILL memakai H: saya salah memakai 0.19 H untuk kantong (jadi raksasa). Perlu contoh konversi.
- `exchange` memakai anchor dari prop: kantong plastik butuh dua anchor ("grip","belly") yang harus saya tebak; tangan penerima menutup badan kantong, bukan memegang telinga.
- SKILL menyebut `rounds/r11/scenes.tsx` sebagai contoh kerja; itu dilarang di uji ini sehingga hanya `harness/sheet-r11.tsx` yang saya pakai (cukup).
- `Chair` hanya menghadap +x: untuk ibu menghadap kiri saya cerminkan dengan transform manual (tebakan, tidak ada `flip`).
- `--check` HERO gagal "by design" untuk prop yang dipegang dua tangan; tidak jelas kapan harus diabaikan.

## Komponen yang tidak ada (saya tulis sendiri di blind-test-6/props.tsx)
Stetoskop, gembor, timbangan meja, cabai, kantong plastik (semua PropSpec + lembar kerja `out-props/`); dipan periksa (rrect inline); tangan-pegang-tangan; build anak.

## Waktu
Perkiraan ±35–45 menit kerja nyata (stempel waktu di skrip mencatat angka tak andal). Tiap adegan 1 draf + 1 final dengan --kritik.

## Penilaian jujur
Ringkasnya: adegan 3 ±6/10 (komposisi rapi, tema jelas, tapi anak tampak dewasa dan gembor tidak digenggam rapi); adegan 2 ±5.5/10 (props terbaca, tetapi genggaman bayangan jempol-ke-atas dan --check TOUCH/HERO masih GAGAL, saya biarkan karena batas satu putaran perbaikan §12); adegan 1 ±5/10 (--check lulus, tetapi ibu tidak terbaca memegang tangan anak, kaki menumpuk, stetoskop seperti tongkat). Gaya (datar, tanpa kontur, grain) konsisten; kelemahan ada di interaksi dan skala, bukan di gaya. Skill belum cukup untuk adegan tiga orang atau anak kecil tanpa menulis banyak kode sendiri.

## Perintah
cd claude/vox-vector-draw; node harness/render.mjs blind-test-6/out-props --entry blind-test-6/sheet-props.tsx
node harness/render.mjs blind-test-6/{draf1,draf2,final1,final2,final3} --entry blind-test-6/<scene>.tsx --kritik  (harness/anchors.sh dijalankan sekali)
