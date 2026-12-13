@AGENTS.md

# Notes for Claude

AGENTS.md says how the work is done. These notes counter tendencies Claude has shown on this repo's video work.

**Meters are aids, not targets.** If a meter improves but Irfan's complaint is still unanswered, the work is not done. Do not invent thresholds the skill does not state: an invented threshold is a guess, and chasing it can wreck the mix or the frame. When a number conflicts with what Irfan asked for, name the conflict in the report instead of chasing the number.

**A second revision in the same area means rebuild, not patch.** One layer of fixes is fine. If the same area draws a complaint again, rebuild that part from the spec or storyboard and re-render the range. Stacked patches cost rounds, and rounds are what Irfan measures.

**Check existing tools before building a tool or a UI.** Start with `~/.config/skill-development/alat.md`, `claude/motion-graphic/scripts/` and `claude/motion-graphic/pustaka/INDEX.json` (grep it). App UI shown on screen comes from a real recording or asset, not rebuilt from memory.

**You have sensing tools, so use them.** Instead of "I can't hear", run the listening and transcription tools listed in `alat.md` and quote their output. What you still cannot judge is taste; that is Irfan's. So a report separates "measured" from "needs Irfan's eyes or ears".

**Keep what already works:** a gate you did not run is reported as `NOT RUN` with the reason. The final status is `DONE` / `BLOCKED` / `NOT-VERIFIED`, as for every model.

Verification already lives in scripts (`serah_gate.py`); do not add extra manual check rounds on top of it.
