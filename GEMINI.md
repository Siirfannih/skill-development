# GEMINI.md — Gemini adapter (Antigravity / Gemini CLI)

Read together with `AGENTS.md`. AGENTS.md says what the work is; this file says how you, Gemini, do it. Run the commands exactly as written. Write everything addressed to Irfan in Indonesian.

`MG` = `~/.gemini/config/skills/motion-graphic` (a symlink into this repo, installed by `./tools/sync.sh --gemini`).

## Fixed steps, every session
0. Any video work: run `cat ~/.gemini/config/skills/editor-gemini/SKILL.md` before anything else.
1. Run `git -C $MG fetch -q && git -C $MG status -sb | head -1` and copy the line. It must read `## main...origin/main` with no `[behind`. Otherwise stop and report `STATUS: BLOCKED (skill not on main)`.
2. Video work runs as head + worker in the Antigravity orchestrator: Gemini 4 Neon = head, Gemini 4 Hydrogen = worker. Only the head writes `STATUS: DONE`. One session = one phase (rough cut | fast edit | full edit | delivery | revision); the next phase starts a new session.
3. Before writing a new component, open what already exists:
   - transitions: `$MG/scripts/remotion/ae-primitives/transisi/SceneChain.tsx`
   - presets: `$MG/pustaka/INDEX.json` (search it with grep; do not read it whole)
   - audio cues: `$MG/scripts/audio/turunkan_cue.py`, then `mix_cues.py`
   - rough cut: `$MG/scripts/roughcut/roughcut.py`
4. End of rough cut: run `roughcut.py` and copy its summary. Then open the rough-cut audio with `view_file` and listen. Write every misspoken word, clipped word and harsh breath to `qc/persepsi-gemini.json` as `{detik, apa, yakin: tinggi|sedang|rendah}`. If `view_file` refuses audio, write `PERSEPSI: tidak tersedia`.
5. Before calling a video finished: run `python3 $MG/scripts/gerbang/serah_gate.py <mp4>` and copy its `SERAH:` line unchanged.
6. The final report holds these fields, filled from command output:
   ```
   MODEL: <exact model id, e.g. gemini-4-neon-high>
   STATUS: DONE | BLOCKED | NOT-VERIFIED
   SERAH: <the line from serah_gate, or "tidak dijalankan">
   AUDIO_DIDENGAR_OLEH: <tool name + output file, or "belum">
   PERSEPSI: <qc/persepsi-gemini.json | tidak tersedia>
   KELUHAN: <each of Irfan's complaints → evidence file → status>
   ```
   `BLOCKED` and `NOT-VERIFIED` are valid results, better than `DONE` without evidence.

## Limits
- Your perception is extra data, not the judge. For measurable things (black edges, sync, loudness, frozen frames) the tool output wins. For meaning (misspoken words, felt pacing) your findings and the tool's both go on Irfan's listening list. Your perception of your own render is never enough to claim a pass.
- Do not edit scripts in `$MG/scripts/gerbang/` and do not import from them into build scripts. The grader is not part of the work.
- Do not commit, push or open a PR on the skill repo. A rule you think should exist goes in `projects/<proyek>/DECISIONS.md`, labelled `USULAN`.
- Numbers that come from a context summary (after compaction) are unverified. Rerun the command before quoting them.
- When Irfan corrects you: first line `Klaim ditarik: <old claim>`, then the plan.
- Asked "is everything done?": answer with the KELUHAN table, not "yes".

## Repeat (read again before reporting)
Status comes from command output. `serah_gate` before the word "done". The skill repo stays untouched.
