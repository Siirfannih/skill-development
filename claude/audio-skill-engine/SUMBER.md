# Sumber audio-skill-engine

- Spesifikasi awal: brief Irfan, 7 Des 2026 (empat modul: bedah referensi, BGM vector matcher, studio voice enhancer, dynamic mixer; LLM sebagai Audio Director lewat `audio_plan.json`).
- Rentang VO-di-atas-musik 7–11 dB dan lantai jeda VO ≤ −55 dBFS: diselaraskan dengan gerbang `claude/motion-graphic/scripts/audio/mix_check.py` (uji nyata 7 Des 2026: rasio referensi vox 4,2 dB membuat gerbang gagal).
- Limiter true-peak ditulis sendiri karena `pedalboard.Limiter` (JUCE) menambah makeup gain: ambang −1,6 dB menaikkan loudness +3,5 dB pada uji.
- Loop BGM opt-in: `references/audio.md` E25 (musik tidak di-loop diam-diam).
- Gate jeda di modul C: definisi jeda sama dengan `lantai_jeda` di `mix_check.py`; uji transkrip faster-whisper VO mentah vs bersih (164 vs 163 kata, beda hanya ejaan).
