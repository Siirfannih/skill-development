# riset-konten-sosmed dipindah keluar dari skill-development
Masalah: skill riset untuk worker OpenBot masuk ke repo produksi (video, motion, desain), padahal pembagian repo milik pemilik memisahkan skill produksi dari skill worker.
Perubahan: folder `claude/riset-konten-sosmed/` (v2, commit 27498b3e) dihapus dari repo ini beserta barisnya di `PETA.md`. Lokasi kanonik sekarang `~/.ops-report/agents/openbot/skills/riset-konten-sosmed/` di PC (isi identik v2, 28 tes lulus di sana).
Bukti: perintah pemilik 30 Nov 21:44 WITA ("Pindah ke skill OpenBot").
Dampak: brief riset (template di `~/agent-ops/templates/`) merujuk path skill OpenBot. Pengembangan berikutnya dilakukan di lokasi baru, bukan di sini.
Level: Behavior
Persetujuan: permintaan langsung
