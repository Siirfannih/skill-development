# Versioned Remotion scenes

Use only for production. Run from a project with starter dependencies already available. Set `FLOW` to the absolute path of this directory's `scenes.py`. Keep user messages and evidence local. A Head owns the project tree. Give a worker a separate workspace with only the assigned file writable or accept a returned file from an isolated session. Never give a worker unrestricted access to the project. The CLI controls intake and version promotion, not OS permissions or external agent APIs.

## Initial manifest

After script and storyboard approval, prepare e.g. `draft.json`. Replace all sample fields. The asset list refers to existing project files. Pin media, fonts, shared design tokens and lockfiles there. A safe tail is verified removable silence or idle frames. Leave it zero if uncertain. Mark continuous anchored sound with lockedAudio. An archetype describes the action, without a global enum.

```json
{"fps":30,"width":1080,"height":1920,"order":["Scene_01","Scene_02","Scene_03"],
 "assets":[],"lockedAudio":false,"scenes":{
 "Scene_01":{"frames":60,"archetype":"reveal"},
 "Scene_02":{"frames":150,"archetype":"demo","text":"Stok tersdia","safeTail":60,
 "events":[{"start":22,"end":80,"action":"type and press Enter"}]},
 "Scene_03":{"frames":90,"archetype":"payoff","enter":"cut"}}}
```

```sh
python3 "$FLOW" create v1 --input draft.json --approval D1
python3 "$FLOW" locate v1 --seconds 3
```

The candidate is `manifests/<version>/manifest.json`. The generated entry is `manifests/<version>/src/index.ts`. Durations are local. The root uses SceneChain and sums durations once even when transitions overlap. Keep local animation valid for outgoing overlap frames.

## Review and dispatch

Save the original message as UTF-8 in `message.txt`. Use a local `plan.json` with the following shape. For v1 include each scene ID in tasks. For revisions include only the target. Use the basis hash printed by create. Compute the source hash with `shasum -a 256 message.txt`. Omit spans for intact delivery. Optional spans partition the entire raw message at exclusive UTF-8 byte ends, e.g. `[{"end":20,"to":"*"},{"end":34,"to":["Scene_02"]}]`. Every span needs a recipient. Send shared limits to `*`. Check preview stderr for excerpts sent only to other scenes. If in doubt, omit spans to send the whole message. Include all needed source excerpts and the relevant worker guidance. The decision ID must point to the actual project decision.

```json
{"approval":"D2","basis":"MANIFEST_HASH","shared":"Approved direction and constraints",
 "source_hash":"MESSAGE_HASH","review":{},"tasks":{"Scene_02":{
 "context":"Current timing, assets and references","strategy":"Shorten the idle tail",
 "preserve":"Typing and Enter","expected":"90 frames","risk":"Click could disappear","decision":"D2"}}}
```

```sh
python3 "$FLOW" preview v2 --scene Scene_02 --message message.txt --input plan.json
# Inspect the packet. Record the final hash in review.Scene_02.
python3 "$FLOW" dispatch v2 --scene Scene_02 --message message.txt --input plan.json
python3 "$FLOW" accept v2 --scene Scene_02 --input incoming/Scene_02.tsx
```

Dispatch emits a packet once. The caller delivers it. If a requirement changes, retire the stale unpublished candidate with `python3 "$FLOW" retire v2` (archives it locally) and plan a fresh candidate. The worker returns a default React component taking `{scene}` (type Scene in foundation/Sequencer). Read text, timing and events from props. To keep code intact, submit the unchanged scene file. Inspect returned code before execution. For the solo checkpoint render composition `Scene-02` from the candidate entry, then inspect the clip and audio. Use the normal final QC on `Utama` including adjacent transitions. Never use a mock result as evidence.

## Checkpoint and promotion

Use SHA-256 of actual files. Checkpoint JSON includes `packet` (review hash), `code` (assigned TSX hash), `file` (clip path), `clip` (clip hash), `observed` (concrete result), and boolean `passed`. Status prints pending scenes and the source digest. Final QC JSON contains `src` (that digest), `file` (final path), `render` (final hash), `observed` and boolean `passed` from actual delivery review. Use a timed video stream readable by ffprobe and ffmpeg. Decoding one frame checks media, not the editorial decision. Keep evidence paths immutable. Publish only selects a local snapshot, without upload or owner approval.

A confirmed production defect needs `passed: false`, `kind: "production"`, `basis` (actual source of the goal), `observed` and `impact` (what the audience cannot do). For example, an overlay hides the table during a lesson, preventing students from reading the values. This archives the failed checkpoint and reopens only that scene. Preview and approve a fresh dispatch. If the complete cut needs new source edits, retire the unpublished candidate and prepare a fresh one. The active version stays intact.

A disputed finding or a metric alone leaves the scene and ticket intact. Never change a working shot just to meet a proxy. Missing evidence calls for completing the review. Conflicting hashes or invalid media require independent verification. The local journal under `qc/.qc-recovery` retains submitted reviews. Use the event ID shown by the queue and inspect the actual material before issuing a decision. Example from the project directory with QC pointing to the repo's tools/qc_recovery.py:

```sh
python3 "$QC" queue
python3 "$QC" decide "$ID" --by "$REVIEWER" --decision recheck --basis "The price is readable on the intended screen" --evidence clip.mp4
```

Run checkpoint or publish again with a fresh observation. Flipping a failed decision to true cannot resolve an open dispute. Escalate only real preference conflicts or permission questions to the owner.

```sh
python3 "$FLOW" checkpoint v1 --scene Scene_01 --input checkpoint.json
python3 "$FLOW" status v1
# After all checkpoints and final delivery checks
python3 "$FLOW" publish v1 --input final-qc.json
```

## Patch and undo

Use the watched version as base. Inspect a transition before choosing the logical owner. Protect clicks, caption time, holds and audio. Minor patches use only tested text and duration changes. For a change outside that scope, agree the wider plan and create a separate production workspace. Never silently switch a demonstration to text.

```json
[{"op":"test","path":"/scenes/Scene_02/frames","value":150},
 {"op":"test","path":"/scenes/Scene_02/text","value":"Stok tersdia"},
 {"op":"replace","path":"/scenes/Scene_02/frames","value":90},
 {"op":"replace","path":"/scenes/Scene_02/text","value":"Stok tersedia"}]
```

```sh
python3 "$FLOW" create v2 --base v1 --scene Scene_02 --input v2.patch.json --approval D2
# Review, dispatch, accept, checkpoint, verify both joins, status and publish as above.
python3 "$FLOW" restore v1 --base v2
```

Read `manifests/active` to select the current version directory. Restore verifies code and external asset hashes. It cannot repair deleted or overwritten media. Keep originals. If the underlying assets change, retain separately versioned paths.
