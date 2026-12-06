# gerbang cek 1: kilatan putih < 1 dtk di antara dua adegan berisi
Origin: [S] session finding (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: gerbang final LULUS, tetapi lembar kontak menunjukkan 4 frame putih polos (334,47–334,57) antara UI Claude krem dan roadmap gelap. Kanvas `Roadmap` opak sejak frame 0, sedangkan kartu pertama baru masuk di 0,1 dtk. Cek 1 hanya menolak frame seragam lebih lama dari `seragam_maks_dtk` (1,0).
Evidence: luminansi 96x54 per frame: sd 0,0 mean 255 di 4 frame itu; frame sebelum dan sesudahnya berisi.
Suggested lesson: cek 1 juga menandai frame seragam >= 2 frame yang diapit dua frame tidak seragam dengan rerata berbeda jauh (kilatan), atau `lapisan opak tanpa isi di frame 0` di cek 6. Perbaikan proyek: kartu Roadmap masuk mulai −0,05 dtk.
