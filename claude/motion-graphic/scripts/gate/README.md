# Gerbang dosa (`scripts/gate/dosa.py`)

Gerbang deterministik yang **memblokir** (keluar non-nol). Setiap gerbang lahir dari satu kegagalan yang **terbukti di video kita sendiri**
(Kasus A `tuntunly_canvas_v8`, Kasus B `siirfan_edit_ulang_final`). Ini mengesampingkan kebijakan "gerbang = informasi" lama, **hanya untuk
gerbang di dokumen ini**. Nilai yang diukur dari video referensi (palet, font, tata letak, durasi) **tidak** menjadi gerbang. Semua ambang
bisa diatur per proyek.

## Pemakaian

```bash
G=claude/motion-graphic/scripts/gate
python3 $G/dosa.py statis  <proyek>                 # aset + svg + warna + bocor + transisi (sumber; sebelum render)
python3 $G/dosa.py video   <proyek> --video V.mp4   # static hold + OCR kebocoran pada VIDEO AKHIR
python3 $G/dosa.py semua   <proyek> [--video V.mp4] # statis, plus video bila --video
python3 $G/dosa.py aset|svg|warna|bocor|transisi <proyek>      # satu gerbang
python3 $G/dosa.py video-statis V.mp4 [--proyek P]             # satu gerbang video (ambang dari P/gerbang-dosa.json)
python3 $G/dosa.py video-ocr    V.mp4 [--proyek P] [--tmp /mnt/storage/scratch-X] [--simpan-ocr DIR]
```

Laporan manusia ke **stderr**, JSON status ke **stdout** (`--keluar f.json` menulis JSON penuh).
Kode keluar: **0** lulus · **1** ada dosa (`GATE_FAILED`) · **2** alat cek gagal/dependensi hilang (`TOOL_ERROR`; BUKAN lewat) · **3** `MISSING_ASSET_REQUEST`.

Tersambung ke:
- `scripts/lego/lapisan.py`: menjalankan `dosa.py statis` sebelum merender apa pun; gagal = berhenti dengan kode yang sama. `--gerbang-saja` hanya menjalankan gerbang.
- `scripts/juri/render.sh` (mode `final` dan `lego`): `dosa.py statis` sebelum render (keras, tidak ikut `KETAT`); setelah render penuh `dosa.py video` atas video akhir (`qc/dosa_video.json`).
- Pengecualian satu-satunya yang berlaku untuk semua pintu: env `GERBANG_DOSA_LEWATI="<alasan>"`. Dicetak sebagai PERINGATAN; jangan dipakai tanpa persetujuan Irfan.

Dependensi: python3, `ffmpeg`, `tesseract` (OCR), `numpy` (static hold). Salah satu hilang atau crash = `ALAT_GAGAL` dan exit 2.
Gerbang sumber tidak butuh keempatnya. Catatan performa: OCR memakai `OMP_THREAD_LIMIT=1` per proses (tanpa itu 20-36 dtk/frame karena rebutan thread); 377 frame ±50 dtk.

## Daftar gerbang dan asal bug

| Gerbang | Kode temuan | Asal (bukti di video) | Perilaku |
|---|---|---|---|
| `aset` | `MISSING_ASSET_REQUEST` (exit 3) | Kasus A: bintang Claude tiruan, Dock macOS dan panel Premiere tiruan (W0b §6a; mandat Protokol 0/1) | ID dirujuk (`<BrandAsset id>`, `<MediaSlot id>`, `assetId=`, string `brand/…` `capture/…` `photo/…` `media/…`, atau JSON lapisan/storyboard) tetapi tidak ada di `asset-manifest.json`, `verified:false`, atau berkas di `path` tidak ada |
| `svg` | `SVG_MEREK_TIRUAN` | Kasus A 00:08–00:15 dan 00:19–00:34: `babak/a/Chat.tsx:46`, `blok/ChatGelap.tsx:16`, `ui/ClaudePromptPanel.tsx:36` (path bintang 8-ujung gambar tangan) | `<svg>` berisi `<path d>`/`<polygon>` yang nama berkas, 5 baris di atasnya, komentar sekitar, atau isinya (mis. token `claudeOrange`) menyebut merek (daftar default di `MEREK_DEFAULT`, dapat ditambah/dikurangi) |
| `svg` | `REKONSTRUKSI_UI_MEREK` | Kasus A 00:32–00:39: `blok/DockMac.tsx`, `babak/c/PanelHidup.tsx` (komentar sendiri: "digambar, bukan tangkapan layar"), `ui/ClaudePromptPanel.tsx`, `blok/PanelClaude.tsx` | berkas ≥ 25 baris bernama software (Claude, ChatGPT, Premiere, After Effects, Dock, Finder, Figma, …) atau berkepala "tiruan/replika/bukan tangkapan layar", tanpa `MediaSlot`/`BrandAsset`/vault |
| `warna` | `WARNA_HARDCODED`, `BIRU_GENERIK`, `BIRU_GENERIK_TOKEN`, `BIRU_TOKEN_TANPA_BRAND` | Kasus B 00:06–00:26 pil `Rel` dan panah/sorot biru 01:47, 03:08, 04:46, 05:08 (W0a bug 4: `#0D83F0` di `tema.ts:6-7` tanpa BRAND.md; `#0A66D8` di `ui-asli/macos/warna.ts:4`); template library `#2E5BFF` | hex/`rgb()`/`hsl()` di luar file token = error. Biru generik (`#007AFF #2563EB #3B82F6 #0A66D8 #2E5BFF` + keluarga Tailwind blue, kelas `bg-blue-500`, nama CSS `blue`) = pesan khusus, juga bila ada di file token. Token merek berhue biru tanpa `<proyek>/BRAND.md` = error |
| `bocor` | `BOCOR_NAMA_BERKAS`, `BOCOR_HASH`, `BOCOR_PATH`, `BOCOR_KODE_SHOT`, `BOCOR_PERINTAH`, `BOCOR_PENANDA`, `BOCOR_REFERENSI_WAKTU`, `BOCOR_NAMA_KERJA`, `BOCOR_UKURAN_SPEK`, `BOCOR_KATA_INTERNAL` | Kasus B 01:00–01:22 nama berkas Finder, 01:39–01:50 hash `.wav`, 03:16–03:32 `REF-SPEC.md`/`0–760 px`/`B05…B39`, 04:05 dan 04:29 `Zeel 05:39 (split)`, 05:33 `./render.sh siirfan-claude-edit-ulang …` | teks yang akan tampil (teks JSX, literal string, props string, JSON `lego/lapisan.json` dan `storyboard/**/*.json`) dipindai. Konteks bukan-tampil dilewati (`staticFile(...)`, `import`, `src=`, `id`, `className`, dst.) |
| `transisi` | `WIPE_LEWAT_BATAS_KLIP`, `TUMPANG_STATE_LAPISAN` | Kasus B 04:28 dan 270,17–270,53 dtk (wipe putih memotong wajah, badge "Benar" menumpuk) | dari `lego/lego.json` + `lego/lapisan.json`: lapisan panel berakhir melewati klip dasar yang kerangka kameranya berbeda; atau blok masuk di slot (x,y) yang sama sementara blok lama belum selesai keluar |
| `video-statis` | `STATIC_HOLD` | Kasus B `siirfan_ulang_final.mp4`: 00:33–00:42, 00:47–00:57, 01:00–01:22, 02:13–02:33, 02:44–03:00, 03:16–03:27 | beda antarframe SELURUH video (8 fps, 192×108 abu, jendela 0,5 dtk); diam > `statis.maks_dtk` (default 3,0 dtk) = error |
| `video-ocr` | pola yang sama dengan `bocor` | sama dengan `bocor`, tetapi atas piksel video akhir | tesseract 1 fps; `B05` yang dibaca `B@5`/`BO9` ikut tertangkap (varian OCR); rentang berurutan digabung |

Batas yang jujur:
- `TUMPANG_STATE_LAPISAN` hanya melihat dua LAPISAN terpisah. Dua state dalam SATU komponen (badge "Benar" vs "salah" di `c2/SplitPrompt.tsx:19-49`) tidak terlihat dari `lego.json`; itu butuh primitif `Swap` (W2) atau OCR render lapisan.
- `WIPE_LEWAT_BATAS_KLIP` untuk `C2-split-prompt` Kasus B tidak terpicu: dari data rencana wipe berakhir 0,013 dtk (0,4 frame) setelah batas klip. Pola lain (A3-split-pustaka, +0,04 dtk) terpicu. Penyebab wipe 270,17–270,53 dtk di render belum bisa dipastikan dari `lego.json` saja (INSUFFICIENT EVIDENCE).
- Kata terpotong di tengah wipe (Bug 1c) butuh OCR per-frame render lapisan (`juri/kt_ocr.py` sudah ada untuk KT); belum digabung di sini.
- Heuristik `bocor` bisa meleset pada literal yang memang jalur aset tetapi dinamai biasa (mis. `const CLIP = "footage/x.mp4"` yang dipakai `staticFile`). Beri `// dosa-ok: bocor <alasan>`.

## Konfigurasi per proyek: `<proyek>/gerbang-dosa.json`

Semua kunci opsional; kunci tak dikenal = error (anti salah ketik). Contoh lengkap berdefault: `gerbang-dosa.contoh.json`.

| Kunci | Default | Arti |
|---|---|---|
| `src` | `remotion/src` atau `src` | folder sumber yang dipindai |
| `abaikan` | `toolkit/ node_modules/ .bundle/ dist/ build/ out/ .git/` | prefiks/glob yang dilewati (toolkit = kode library, bukan adegan) |
| `manifest`, `kategori_id` | `asset-manifest.json`, `brand capture photo media` | lokasi manifes dan awalan ID yang dianggap rujukan aset |
| `merek.tambah` / `merek.hapus` | kosong | menambah/mengurangi daftar merek untuk gerbang `svg` |
| `svg.izin` | `[]` | `[{"file":"glob","alasan":"…"}]` |
| `warna.file_token` | `tema.ts tokens.ts token.ts warna.ts theme.ts colors.ts palette.ts` | file yang boleh berisi hex |
| `warna.izin`, `warna.izinkan_netral` | `[]`, `true` | hex yang diizinkan; `#fff`, `#000`, `rgba(0,0,0,a)`, `rgba(255,255,255,a)` lolos bila netral |
| `warna.file_izin` | `[]` | `[{"file":"glob","alasan":"…"}]` |
| `warna.tanpa_brand_ok` | `false` | matikan `BIRU_TOKEN_TANPA_BRAND` (butuh alasan di PR; jangan dipakai untuk menyembunyikan biru default) |
| `bocor.izin` | `[]` | `[{"pola":"regex","alasan":"…"}]` untuk konten yang memang sengaja (mis. demo terminal) |
| `bocor.file_izin` | `[]` | `[{"file":"adegan/d2/TerminalRender.tsx","alasan":"tutorial CLI"}]` |
| `bocor.kata_internal` | `[]` | kata tambahan yang tidak boleh tampil (nama referensi, slug). Nama folder proyek ditambahkan otomatis |
| `bocor.kode_shot` | `\b[A-Z]\d{2}\b` | regex kode shot |
| `bocor.json` | `lego/lapisan.json`, `storyboard/**/*.json` | JSON yang dipindai |
| `statis.maks_dtk` | `3.0` | batas diam (dtk) |
| `statis.ambang_gerak` | `0.1` | beda rata-rata antarframe (0-255) di bawah ini dihitung diam. 0,1 = layar beku; drift halus (`ContinuousCameraDrift` 1.00→1.025, ±0,23) lulus. Ambang 0,6 lama menghukum drift halus. |
| `statis.fps`, `statis.jendela_dtk` | `8`, `0.5` | resolusi pengukuran |
| `statis.izin` | `[]` | `[{"mulai":120,"selesai":128,"alasan":"kartu penutup sengaja diam"}]` |
| `transisi.toleransi_frame` | `1` | toleransi lewat-batas |
| `transisi.jendela_ganti_dtk` | `0.8` | blok baru yang masuk dalam jendela ini sebelum blok lama selesai dianggap tumpang tindih |
| `transisi.wipe_keluar_frame` | otomatis (`GERAK.ganti.frame` dari `tema.ts` proyek, bila ada, selain itu 0) | panjang wipe keluar |

Setiap `izin` **wajib** berisi `alasan`; tanpa itu konfigurasi ditolak (exit 2). Pengecualian inline: komentar `// dosa-ok: <svg|warna|bocor> <alasan ≥ 4 huruf>` di baris itu atau baris di atasnya (untuk `svg`, di dalam/atas blok). Semua izin yang dipakai dicetak dan ada di JSON (`izin_dipakai`).

## Kontrak aset

`<proyek>/asset-manifest.json` (skema: `asset-manifest.schema.json`; contoh kosong: `asset-manifest.contoh.json`), berkas aset di `<proyek>/assets/verified/` (relatif proyek).
Entri: `id` (`<kategori>/<nama>`, huruf kecil), `category` (`brand|capture|photo|media`), `type` (`svg|png|jpg|webp|video|audio|lottie`), `path` (wajib di bawah `assets/verified/`), `width`, `height`, `focalPoint {x,y}` (0..1, opsional), `verified`, `source {origin, attribution?, license?, url?}`.
Aturan: model **tidak** boleh menyetel `verified:true` untuk berkas yang ia gambar sendiri; hanya manusia atau skrip pengumpul lokal.

Kode hanya merujuk ID. Bila ID dirujuk tetapi tidak ada / `verified:false` / berkas hilang, proses **berhenti** dan mencetak ke stdout (exit 3):

```json
{
  "status": "MISSING_ASSET_REQUEST",
  "blocking": true,
  "required_assets": [
    {
      "id": "brand/claude-official",
      "type": "svg",
      "expected_path": "assets/verified/brands/claude-official.svg",
      "source_instruction": "Unduh logo/ikon resmi claude-official dari press kit / brand guidelines pemilik merek atau Simple Icons, simpan ke assets/verified/brands/claude-official.svg, lalu daftarkan di asset-manifest.json (verified:true, source.origin diisi).",
      "reason": "not_in_manifest",
      "referenced_at": "remotion/src/adegan/A.tsx:12"
    },
    {
      "id": "capture/macos-dock-pr-ae",
      "type": "video_or_png",
      "expected_path": "assets/verified/captures/macos-dock-pr-ae.mp4",
      "aspect_ratio": "16:9",
      "source_instruction": "Rekam layar asli (macos-dock-pr-ae) dengan software aslinya, simpan ke …"
    }
  ]
}
```

`id`, `type`, `expected_path`, `aspect_ratio` (hanya bila diketahui dari `ratio=`/`aspectRatio=` pada tag atau dari `width`×`height` manifes) dan `source_instruction` adalah kontrak mandat. `reason` (`not_in_manifest|verified_false|file_missing`) dan `referenced_at` adalah tambahan aditif. Tidak boleh ada fallback SVG/CSS: AI yang menerima JSON ini menghentikan pembangunan scene dan meneruskan permintaan ke Irfan.

## Tes

```bash
python3 -m unittest discover -s claude/motion-graphic/scripts/gate/tests -v     # 53 tes, ±10 dtk (butuh ffmpeg + tesseract untuk kelas video)
```
Fixture HARUS GAGAL: biru hardcoded (`#2563EB`, `#007AFF`, `bg-blue-500`, token `#2E5BFF`), `REF-SPEC.md` di teks, hash `.wav`, `B05`, `./render.sh`, `npx`, `0–760 px`, `Zeel 05:39 (split)`, path bintang Claude inline, rekonstruksi panel Premiere, aset hilang/`verified:false`/berkas hilang → `MISSING_ASSET_REQUEST`, video rusak dan PATH tanpa ffmpeg/tesseract → exit 2, static hold sintetis, wipe lewat batas klip, dua blok bertumpuk. HARUS LULUS: warna lewat token, aset ada di manifes, teks editorial bersih, `staticFile`, izin beralasan, ambang proyek, OCR teks bersih.

## Usulan paragraf untuk `SKILL.md` (lead yang memasukkan)

> **Gerbang dosa (keras).** Sebelum merender lapisan atau video akhir, jalankan `scripts/gate/dosa.py statis <proyek>` (otomatis lewat `lego/lapisan.py` dan `juri/render.sh`) dan, setelah render, `dosa.py video <proyek> --video <final.mp4>`. Gerbang ini memblokir: logo/UI pihak ketiga hanya lewat ID di `asset-manifest.json` (`<BrandAsset id>` / `<MediaSlot id>`, berkas di `assets/verified/`); bila aset belum ada, berhenti dan keluarkan JSON `MISSING_ASSET_REQUEST`, jangan menggambar ulang dengan SVG/CSS. Warna hanya dari token proyek (`tema.ts`); warna merek biru wajib berasal dari BRAND.md. Teks layar ditulis untuk penonton: tanpa nama berkas, path, hash, kode shot, perintah terminal, "REF-SPEC", atau ukuran spek. Tidak ada tampilan diam lebih dari `statis.maks_dtk` (default 3 dtk, per proyek di `gerbang-dosa.json`). Konten yang memang sengaja (mis. demo terminal) dibuka lewat daftar izin ber-alasan, bukan dengan melewati gerbang. Ambang berasal dari kegagalan di video kita, bukan dari referensi; referensi tetap panduan, bukan aturan.
