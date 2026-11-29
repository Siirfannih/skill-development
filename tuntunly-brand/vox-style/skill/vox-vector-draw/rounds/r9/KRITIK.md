# r9: generalisasi ke topik baru (luar ruangan, kendaraan, lanskap, objek baru)

Bahan: `blind-test-3/{scene1-courier,scene2-classroom,scene3-farmer}.png`, `CATATAN.md`, kritik koordinator butir 1-5.
Banding: `sebelum-sesudah.png` (uji buta 3 → r9 per adegan). Sheet komponen: `new-parts.png` (diperkecil dari `out/new-parts-r9.png`, sumber `harness/sheet-r9.tsx`).
Render + cek: `node harness/render.mjs rounds/r9 --entry rounds/r9/scenes.tsx --check`; log di `cek.txt` (+ `kosong.py`).

## Butir kritik → penanganan
| # | Celah | Penanganan | Bukti |
|---|---|---|---|
| 1 | Tidak ada proses merancang objek baru | `references/new-object.md`: detail kunci dulu → siluet terbaca di 120 px → anggaran bentuk → primitif rounded → 1 shade + 1 highlight → detail ≥ 12 px → ukuran dalam H; 4 contoh kerja (skuter, pegunungan, arit + ikat padi, jukung). Objek bukti di `lib/outdoor.tsx`: `Scooter`, `Mountains` (hill/volcano/ridge), `Tree` (round/palm), `Facade`, `Sickle`, `RiceBundle`, `RiceClump`, `RiceField`; `Pie` di `room.tsx`. SKILL §4.1, VX24 | `new-parts.png` baris 1-3; adegan 1 dan 3 |
| 2 | Lanskap tanpa aturan kedalaman/horizon/elemen berulang | `references/outdoor.md`: maks 3 bidang, `depth` 0/1/2 di semua bagian luar (`fade`/`fadeTone` campur ke langit), horizon 0,47-0,55 H, anggaran ulang (jauh nol, tengah ≤ 2 baris sederhana, dekat ≤ 4 di sisi frame, zona tenang di sekitar tokoh: `RiceField quiet`). SKILL §10.2, VX25-26 | adegan 3: BUSY 0,86 (uji buta) → 0,63 |
| 3 | Hierarki fokus | Aturan hero/latar/skala di `outdoor.md`; `Phone screen hero` + cara pegang (jempol di bezel); murid ≥ 0,75 × skala guru. VX27-28 | adegan 1: layar bersih; adegan 2: murid 790 vs guru 1000 |
| 4 | Topi/helm mengambang | `Character headgear="helmet" \| "caping" \| node` digambar di frame kepala (pivot sama, ikut miring/menoleh); helm menyembunyikan rambut depan, caping memberi pita bayangan di dahi | `new-parts.png` baris 1 (¾, miring −14°, depan, caping miring 16°) |
| 5 | `--check` belum menilai hero/latar | check.js: HERO (`data-vox-hero` > 15 % tertutup), FACE (kepala > 25 % tertutup tangan sendiri), SCALE (kepala < 0,6 × terbesar, hanya ukuran frame video; `extra` untuk tokoh jauh); `harness/ramai.py` BUSY (kepadatan tepi di halo tokoh > 0,8 × tokoh) + peringatan latar lebih jenuh | kalibrasi: uji buta 3 petani GAGAL BUSY 0,86, kelas GAGAL SCALE 56 %; r7/r8 dan r9 LULUS |

## Sub-putaran
- **r9-1** (render pertama): HERO ponsel 100 % (bug: isi layar dihitung sebagai penutup → layar + isi dibungkus satu grup hero); TOUCH lengan dua murid; skuter tersembunyi di belakang kaki kurir; adegan nelayan: tokoh menjulang, jaring kecil di tepi, air biru tua mendominasi. Skuter di sheet: dek dan pelindung kaki terlalu tipis (terbaca skuter tendang) → dek pijakan dipisah, pelindung kaki lebar, standar samping dibuang.
- **r9-2**: skuter dibalik (menghadap tokoh, bagian belakang terpotong tepi), pohon dibuang; murid dijarakkan; arit diputar ke pangkal rumpun; nelayan: tokoh 960, jaring berisi ikan menggantung dari kepalan di sisi perahu (hero bertag). Sisa: skuter sewarna fasad, laut ungu (campuran biru merek + langit), ikat padi miring.
- **r9-3**: skuter oranye + kotak hijau, laut = langit dicampur hijau tua merek (toska), ikat padi rebah, ponsel digeser sampai jempol hanya di bezel kanan (HERO tanpa peringatan). Semua `--check` dan `kosong.py` LULUS.

## Adegan 4 (topik baru, belum pernah digambar)
Prompt: "Seorang nelayan Bali menarik jaring berisi ikan ke atas jukung (perahu bercadik) di laut pagi; bukit pantai di kejauhan." Perahu, laut, jaring dan ikan digambar inline dengan resep (`new-object.md` contoh 4), bukan dari pustaka. Lapisan `back` → tokoh → `front` menutup kaki seperti meja.

## Penilaian jujur (r9)
- Adegan 1 ≈ 8/10: helm menyatu dengan kepala, peta terbaca, skuter terbaca skuter (pelindung kaki, spion, lampu, plat). Sisa: fasad latar sedikit lebih jenuh dari tokoh (peringatan ramai.py), skuter masih tampak samping murni.
- Adegan 2 ≈ 8/10: pai terbaca, lengan guru lurus ke target, murid lebih besar dan menatap papan. Sisa: murid kanan 64 % ukuran kepala guru (peringatan), murid kiri menulis dengan kepala menoleh (ekspresi sedikit).
- Adegan 3 ≈ 7,5-8/10: tiga bidang, sawah tenang di sekitar tokoh, caping menyatu, arit di pangkal rumpun. Sisa: tangan kiri (jauh) tidak terlihat memegang batang; ladang kuning dekat sedikit lebih jenuh dari baju.
- Adegan 4 ≈ 7,5/10: terbaca nelayan + jukung + jaring ikan. Sisa: tali dari kepalan ke jaring pendek, pose "menarik" masih statis (lengan di depan badan, bukan condong ke belakang).
- Cek tetap tidak menilai selera; bukti sebenarnya = uji buta 4 oleh model baru dengan topik baru.
- Diketahui, bukan regresi: `character-sheet` dan `motion-strip` GAGAL `--check` (TOUCH/EDGE antartokoh sheet) juga di HEAD sebelum r9.
