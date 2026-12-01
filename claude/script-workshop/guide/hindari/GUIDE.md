# Kesalahan berulang (cek sebelum kirim)



| # | Kesalahan | Kata Irfan | Pencegah |
|---|---|---|---|
| E1 | Hipotesis ditulis sebagai temuan ("Ternyata musuh terbesar…") | "Aku nggak ada ngobrol sama UMKM sendiri, makanya hook-nya harusnya pertanyaan" | `../riset/` tabel pembingkaian |
| E2 | Tidak riset sama sekali; hanya mengandalkan cerita Irfan | "Kayaknya kamu dari tadi nggak ada nyari riset sama sekali" | Langkah 1 alur; link per klaim |
| E3 | Menutup draft dengan memuji diri ("udah dapet banget ngga sih?", "Kenapa skrip ini lebih masuk akal?") | — | Evaluasi diri §4 SKILL.md, tanpa pujian |
| E4 | Menunggu Irfan menunjuk kekurangan | "coba kamu evaluasi sendiri … gimana cara kamu memperbaikinya?" | Aturan mutlak 4 |
| E5 | Lupa aturan di tengah sesi | "Kamu lupa sama aturannya?" | Baca ulang file ini + §4 sebelum setiap draft, bukan hanya draft pertama |
| E6 | Hook topik populer (UMKM tutup tahun pertama) | "kerasa AI slop karena banyak orang yang ngomongin ini" | `../hook/` cek "sudah sering dengar?" |
| E7 | Hook hanya ke pemilik bisnis | "enggak masuk ke audiens … non-followers dan followers" | `../audiens/` |
| E8 | Perpindahan bagian putus/tiba-tiba | "rasanya kayak putus atau tiba-tiba" | `../struktur/` jembatan |
| E9 | Penawaran tidak lengkap (lupa gratis untuk pembangun kecil) | "dia tuh bisa pakai workspace secara gratis" | `../produk/FAKTA.md` |
| E10 | Fitur disebut spesifik tanpa dasar | — | Hanya dari FAKTA.md; ragu → tanya |
| E11 | Bertanya fakta produk yang sudah tertulis di repo (multi-cabang) | "Di skill GitHub, reponya sebenarnya udah dijelasin … Tetep jangan menebak" | Cari `FAKTA.md` + repo `jadisatu-partner` dulu, baru tanya |
| E12 | Naskah dipotong-potong pakai titik (gaya fragmen/copy iklan), storytelling tidak mengalir | "kamu kalau bikin skrip selalu diam, jadi kayak kepotong-potong … jangan dipotong-potong" | `../suara/` mengalir seperti ngobrol; cek jumlah titik per gagasan |
| E13 | Konten jadi "informasi": studi kasus tanpa nama bisnis + data lembaga tempelan, tanpa hook viral, tidak bicara ke 3 audiens | "kalau diposting nggak bakal viral … makin gak nyambung" | `../audiens/` Trojan horse; `../riset/` data secukupnya; `../hook/` format berhenti scroll |
| E14 | Klaim tentang pesaing/fitur tanpa cek ("aplikasi kasir nggak bisa di HP", "tahu musim ramai") | — (Qasir gratis & Android; forecast tanpa musim) | `../produk/PEMBANDING.md` + kode/README produk |
| E15 | Hook terlalu umum sampai lepas dari produk, atau terlalu niche (multi-cabang) sampai membuang mayoritas | "orang tuh bisa nyatet apa aja di chat WhatsApp dan gak ada korelasinya sama workspace" | Analogi relate + pesan niche (`../hook/`) |
| E16 | Hook tidak lolos 5W1H: tidak jelas siapa yang disasar dan value apa yang dibawa pulang ("IG kafe Bali jarang update? Ini yang kami temukan.") | "ini siapa sih yang ditargetin di sini? … value yang disampaikan di sini itu apa? Nah, itu belum bisa terjawab dengan hook kayak gini" | Isi kartu 5W1H per ide sebelum menulis hook (`../audiens/` §Kartu ide); dari hook saja pembaca harus tahu siapa + value-nya |
| E17 | Isi konten penuh data (persentase, n sampel, sumber) sampai terasa seperti laporan riset | "Isian singkatnya juga terlalu penuh dengan data" | Maks 1 angka per konten, sebagai bukti satu poin; sisanya value praktis (lanjutan E13) |
| E18 | Akun baru/0 followers diberi konten yang meminta interaksi (ceritakan, komen pengalaman, pilih A/B, tag teman) | "Gimana caranya kita mendapatkan interaksi kalau kita akun baru yang belum punya audience, tapi kontennya meminta interaksi? … untuk akun non-followers itu lebih penting buat kita nge-share value sehingga orang mau nge-like, follow, trust dulu" | `../audiens/` §Akun baru: value → like/save/share → follow → trust → beli. CTA akun baru = save / follow / kirim ke teman. Daftar CTA per tahap funnel dan syaratnya (followers, aset gratis) ada di `funnel.yaml` `~/.ops-report/agents/skills/marketing/funnel-konten/`; `funnel_cek.py` memeriksanya |
| E19 | "20 ide" yang sebenarnya 1–2 ide diganti kata: pola "[usaha] [masalah IG]? [Ini/Coba/Lihat]…" diulang per jenis usaha | "20 ide konten ini menurutku sebenarnya cuman kamu ubah kata-katanya aja, dan enggak jauh berbeda. Sedangkan kita perlu variasi konten" | `../struktur/` §Variasi: tiap ide beda value dan beda jenis konten; mengganti jenis usaha atau sinonim tidak dihitung ide baru |
| E20 | Terlalu hard selling: harga, slot, dan paket muncul di banyak ide; susah dipakai sebagai iklan | "Ini masih terlalu hard selling sih, kalau diiklanin juga agak susah" | ±80 % konten value, ±20 % penawaran; konten value harus bisa langsung jadi materi iklan |
| E21 | Penilai (ChatGPT, Claude Sonnet, Claude yang mereview) meloloskan ide dengan rubrik buatan sesi itu sendiri, yang memberi poin plus pada "aksi sosial" untuk akun 0 followers, lalu menulis "aman" | Ditemukan Irfan, bukan penilai | Penilai tidak mewarisi rubrik sesi sebelumnya: nilai ulang dengan E16–E20 + tiga pembaca `../audiens/`; rubrik baru tidak boleh menggantikan skill ini |
| E22 | Naskah dari referensi berbahasa asing mengikuti kalimat dan susunan sumbernya, sehingga maknanya bergeser ("yang bikin orang betah nonton videomu itu seleramu" dari "your taste controls your output") dan bagiannya terasa muter-muter | "nggak ada bahasa kayak gini … jadinya kehilangan makna dan membingungkan kalau kamu sekedar menerjemahkan ke bahasa Indonesia" | `../struktur/` §Memakai video referensi: pinjam urutan beat saja, isi referensi jadi informasi, tulis makna dulu lalu tulis ulang dari logika ucapan Indonesia |
