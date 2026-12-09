---
name: audio-skill-engine
description: "Deterministic audio pipeline for a video's sound: deconstruct reference videos into an audio catalog (BPM, key, energy curve, drops, VO/BGM ratio, CLAP vector), find BGM in the local library that matches a reference, clean and master a raw voice-over to studio quality, and execute an audio_plan.json mix (ducking, dynamic EQ carving, BGM drops, millisecond SFX). Use when a video needs music chosen from a reference, a VO cleaned up, or the final VO+BGM+SFX mix built; triggers include 'bedah audio referensi', 'cari BGM yang mirip', 'bersihkan VO', 'magic audio', 'mix audio', 'ducking', 'audio_plan'. Not for writing music or SFX from scratch."
---

# Audio Skill Engine

Scripts do every measurement and every sample of DSP. You are the **Audio Director**: you read the catalogs, pick a reference, choose from the matcher's shortlist, and write `audio_plan.json`. You never guess a genre, a BPM or a dB value the catalog can give you, and you never hand-edit audio the scripts produce.

Run scripts with the repo's Python (path in `~/.config/skill-development/alat.md`; needs ffmpeg, librosa, pedalboard, pyloudnorm, jsonschema, demucs, and `transformers` for CLAP). All paths below are relative to this folder.

## Flow

1. **Catalogs exist?** Reference videos go in `data/ref_videos/`, licensed music in `data/bgm_library/` (a symlink to the real library is fine), SFX in `data/sfx_library/`.
   - `scripts/01_ref_deconstructor.py` once per new reference (Demucs takes about 1.5 s per second of video on CPU). Existing ids are skipped.
   - `scripts/02_bgm_indexer.py` after the library changes. Incremental.
2. **Pick the reference.** Read `data/catalogs/audio_ref_catalog.json`: `notes`, `bgm`, `mix`, `vo.active_share`, `tags`, `user_notes`. Match the brief by function (VO density, energy arc, where the music drops), not by genre words. Use the reference the owner named when there is one. Nothing fits: say so and ask for a reference.
3. **Shortlist music.** `scripts/03_bgm_matcher.py --ref <id> --duration <s> --exclude '<regex>'`. Use the top candidate unless it breaks the brief; say which you chose and why. Corporate and lo-fi beds are banned in every video (`../motion-graphic/references/audio.md` E25): drop them with `--exclude` and by listening notes, never pick them.
4. **Clean the VO.** `scripts/04_vo_studio_master.py vo_raw.wav --out vo_clean.wav`. Read its report: `output_pause_floor_db` must be ≤ −55 and `warning` absent. Room echo needs `--denoise deepfilternet` or `resemble` (the built-in `spectral` fallback removes noise, not reverb).
5. **Write `audio_plan.json`** against `schemas/audio_plan.schema.json`:
   - Timestamps come from `words.json`, the storyboard, or `peta_beat.json`, never invented. Music follows the beat map (E25): plan drops, cuts and restores per beat in `bgm_automation`.
   - Every automation move and SFX carries a `reason`. `rationale` names the reference id and the track choice.
   - `bgm.path` and `source_start_s` come from the matcher (`path`, `best_segment.start`).
   - Omit `bgm.target_below_vo_db` to inherit the reference's VO/BGM ratio (clamped to 7–11 dB so `mix_check.py` passes). Setting it outside that range needs the owner's yes.
   - `bgm.loop` stays false unless the owner accepts a loop; silent loops are banned (E25).
6. **Mix.** `scripts/05_dynamic_mixer.py plan.json --check`, fix every listed problem, then run without `--check`. It writes the master, `stem_vo/stem_music/stem_sfx.wav`, and a report with measured LUFS, true peak and VO-over-music in speech.
7. **QA with the existing kit**, not by reading the report alone: `../motion-graphic/scripts/audio/mix_check.py --root <stems dir>`, then `audio_phone.py --gate` and the listening steps of `../motion-graphic/references/audio.md`. A failed gate goes back to the plan or the VO step, never to manual gain on the master.

## Hard rules

- Paid services need the owner's yes every time: `--song-finder audd|acrcloud` (AudD/ACRCloud keys from env only), and any generated music or SFX.
- Media in `data/` (videos, music, SFX, stems) is never committed: licenses. Catalog JSON and vectors are.
- Vectors from different embedding models are never compared. `embedding.model` is `clap:…` or `feat:librosa-v1` (fallback when the CLAP model is not downloaded). After switching, re-run `01 --force` and `02` (it re-indexes automatically).

## Limits worth knowing

- Demucs's `no_vocals` stem holds music **and** the reference's SFX, so short spikes in `bgm_curve_db` may be SFX. Drops are measured on a 1.5 s median to ignore them.
- `key_confidence` under about 0.1 means the key is a guess.
- `bpm` 0 means no steady beat (ambient); the matcher lets such tracks through and marks `tempo_relation: n/a`.
- Ducking follows the VO envelope (attack 150 ms, release 400 ms, no lookahead); short pauses do not let the music swell, by design.

## Files

| File | Open when |
|---|---|
| `schemas/audio_plan.schema.json` | writing or fixing a plan |
| `data/README.md` | setting up the library folders or moving the engine to another machine |
| `scripts/tests/test_engine.py` | after changing any script (synthetic end-to-end test, ~1 min) |
