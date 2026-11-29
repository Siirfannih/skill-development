# r7: tutup celah uji buta 1

Bahan: `blind-test/scene1-student-night.png`, `blind-test/scene2-warung.png`, `blind-test/CATATAN.md`, kritik koordinator butir 1-7.
Banding: `sebelum-sesudah.png` (kiri ke kanan: uji buta 1 adegan 1, r7 adegan 1, uji buta 1 adegan 2, r7 adegan 2).
Render: `node harness/render.mjs rounds/r7 --entry rounds/r7/scenes.tsx`; sheet komponen: `node harness/render.mjs out new-parts` (salinan diperkecil di sini).

## Butir kritik → penanganan
| # | Celah | Penanganan (lib / SKILL.md) | Bukti |
|---|---|---|---|
| 1 | Kusen jendela = garis hitam tebal | `Window`: kusen, mullion, ambang = bidang terisi bahan `trim` + satu bayangan + satu kilau; `Door`, `WallClock` sama. VX14, §10 | new-parts baris 1; scene1 |
| 2 | 40 % atas frame kosong, subjek kecil | `FRAME_9x16` (zona caption 0-380, fokus 620-1300, tanah 1400-1700), skala tokoh 0,6-0,7 × tinggi frame, potong bangunan di tepi alih-alih mengecilkan; `harness/kosong.py`. VX15, VX19 | kosong.py: uji buta adegan 2 GAGAL (pita kosong 0-864, 45 %), r7 kedua adegan LULUS |
| 3 | Gestur/tangan lemah, buku di perut | tangan `pinch` + `cup`, mata `down`, kaki `legs:"seated"`, pose `deskRead deskWrite countCoins countPalm holdUp bow`, helper `seatedFront standingBehind seatedSide`, prop `layer` (badan → perabot → prop → tangan), `HAND_GRIP` + `hands.X.grip`; tabel aksi + ukuran prop §3.6. VX16 | new-parts baris 2-3; scene1 tangan di tepi buku, scene2 koin terjepit di atas tumpukan |
| 4 | Malam dikarang worker | `Theme.scene` (opsional) day/night: sky wall wallShade floor floorShade trim glow light + sun moon star; `useScene()`, `Backdrop`; `lstar()/valueGap()`. Nilai tuntunly malam: dinding L* 26,5, lantai 13,4 (Δ 13,1), langit 9,5; siang dinding 91,4 lantai 68,7. VX17 | new-parts baris 1 kanan; scene1 |
| 5 | Matahari polos, halo transparan, koin di lantai | `Sun` (bayangan sabit + kilau + 2 anak tangga glow padat, sinar opsional), `LightPool`, `Moon` sabit asli, `DeskLamp mode/facing`; aturan resep §4 butir 5 "setiap benda punya alasan cerita". VX18 | scene1 (pool + kerucut ke buku), scene2 (matahari di balik atap) |
| 6 | Harness tidak bisa render file sendiri | `render.mjs --entry file.tsx` (SHEETS atau komponen default) | perintah di atas |
| 7 | Komponen kurang | `Counter` (etalase), `Window`, `WallClock`, `Door`, `DeskFront`, `Coin`, `Pencil`, `PaperSheet`, pose `bow`, tangan `pinch` | new-parts |

## Sub-putaran di r7
- **r7-1 (sheet new-parts pertama)**: kaki tokoh duduk tampak depan menjuntai panjang di bawah meja; tangan terpotong daun meja dan buku/kertas tertutup (urutan lapisan); `countCoins` tangan kanan jadi berkacak pinggang, koin tak terlihat; `pinch` mirip `relaxed`; halo matahari abu kusam. → `legs:"seated"`, prop `layer`, target IK tangan kanan ke depan badan (fore 0,55), jari pinch +8 unit, glow siang dari krem→kuning.
- **r7-2 (sheet kedua)**: lulus untuk pose; kertas terlalu tinggi (terbaca papan) → tinggi 0,36 → 0,24 lebar.
- **r7-3 (adegan pertama)**: adegan 1: kerucut lampu menyilang badan; adegan 2: toko kekecilan (pintu ≈ 0,5 tinggi orang), kepala menabrak papan nama, kilau kaca etalase terbaca sedotan. → lampu 330 px digeser ke kanan, toko 1700 px (pintu 0,75 H) dipotong tepi frame, matahari di balik atap, kilau pindah ke pojok kanan atas kaca.
- **r7-4 (final)**: kerucut mendarat di halaman kanan buku (masih menyentuh ujung lengan baju, diterima); tumpukan koin diperbesar ke 0,056 H.

## Sebelum / sesudah
- Adegan 1: dulu tokoh tampak samping kecil di sepertiga bawah, buku bersandar di perut, kusen hitam, halo lingkaran transparan, dinding/lantai hampir satu nilai. Sekarang tampak depan 0,68 tinggi frame, wajah di pita fokus, tangan di tepi buku yang terbaring di meja, cahaya = kerucut ke buku + pool dua anak tangga, jendela berkusen bahan, jam 23.45 memberi "larut".
- Adegan 2: dulu lengan menyilang dada, koin setitik, matahari polos, koin di lantai, 45 % atas kosong. Sekarang tangan kiri bertumpu di etalase, tangan kanan menjepit koin di atas tumpukan (aksi menghitung terbaca), toko seskala orang memenuhi frame, matahari mengintip di balik atap.

## Sisa yang diketahui
- `kosong.py` tidak menangkap adegan 1 lama (jendela memotong pita kosong); skala subjek tetap dicek mata dengan zona §10.
- Papan nama `Shop` masih placeholder (bar kuning + garis); untuk video isi dengan nama warung atau biarkan jadi tempat caption.
- `cup` paling meyakinkan bila lengan bawah mengarah ke kamera; dari samping belum ada.
- Uji buta berikutnya (model baru, hanya SKILL.md) belum dijalankan; itu bukti sebenarnya.
