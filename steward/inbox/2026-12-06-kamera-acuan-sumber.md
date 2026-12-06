# dasar_kamera: split di depan tembok polos tak terukur — ukur kamera dengan acuan sumber
Origin: [S] session finding (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: gerbang cek 2 "gerak kamera tak terukur di 54,9 % sampel dasar terlihat". Per jenis shot: SPLIT 243/280 tak terukur, TH 200/535. Di split 1,6x wajah dan badan menutup sebagian besar frame; sisanya tembok polos, sehingga titik latar sesudah masker orang hanya derau dan inlier RANSAC < 25. Mengubah framing akan merusak kolom pembicara.
Fix (claude/motion-graphic/scripts/lego/dasar_kamera.py, di branch ini): sampel tanpa titik latar diukur ulang dengan acuan sumber. Dasar dirakit kedua kali tanpa `kamera` (timing sama), lalu transformasi sumber→dasar di detik yang sama dicari dengan ORB + RANSAC (>= 25 inlier), wajah ikut dipakai. Selisih transformasi k dan k+1 dtk = gerak kamera. Tetap mengukur render, tidak membaca rencana.
Evidence (prototipe pada sampel ronde 3): semua sampel terukur. Shot tanpa kamera (UI/RM/CH/TYPO) v median 0,007–0,011 (diam, benar); TH 0,83 dan SPLIT 0,81 (bergerak, > 0,15).
Suggested lesson: pesan lama menyebut `kamera.json` yang tidak ada di kode; hapus sebutan itu. Dokumentasikan acuan sumber di references (gerbang cek 2).
