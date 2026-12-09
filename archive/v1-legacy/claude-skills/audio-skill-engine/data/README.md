# data/

| Folder | Isi | Di git? |
|---|---|---|
| `ref_videos/` | video referensi (MP4/MOV) untuk `01_ref_deconstructor.py` | tidak (lisensi) |
| `bgm_library/` | musik berlisensi (Epidemic, Artlist, …); boleh symlink ke library asli | tidak |
| `sfx_library/` | SFX (whoosh, pop, click, riser); `sfx[].file` di plan boleh relatif ke sini | tidak |
| `work/` | audio hasil ekstrak + stem Demucs (cache, boleh dihapus) | tidak |
| `catalogs/audio_ref_catalog.json` | hasil bedah referensi, satu entri per video | ya |
| `catalogs/bgm_index.json` | index library BGM (path relatif terhadap `library`) | ya |
| `catalogs/vectors/` | vektor embedding (`ref_<id>.npz`, `bgm/<id>.npz`) | ya |

Pindah mesin: taruh library di mana saja lalu `02_bgm_indexer.py --library <folder>`; id track berasal dari isi file, jadi tetap sama.
Model CLAP (`laion/larger_clap_music`, ~780 MB) diunduh ke cache Hugging Face saat pertama dipakai; tanpa itu skrip memakai embedding `feat:librosa-v1`.
