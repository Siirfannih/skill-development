# Creative curriculum · host guide

An experienced agent can skip every lesson. Point the agent at SKILL.md only when a creative decision is unresolved. A host with selective file access can use that file alone to locate one method or example. Do not import this whole folder into a prompt. For a plain chat without file access send the one selected excerpt. Never assume memory across sessions.

## Optional Python 3.9+ router

Run these from this directory. INDEX.json is host metadata in the order trigger, guidance, stop condition. The CLI reads just one method or case when requested. It does not call an LLM, start workers or render.

```sh
python3 route.py show understanding
python3 route.py show creative --level method
python3 route.py show visual --level case
python3 route.py show production --level skip
```

Zero output means proceed directly. Explicit levels override history. Send only the returned text to the current decision maker. Keep the user request, local evidence, permissions and final QC separate from training material.

## Optional history

Only a trusted operator records results. Keep the SQLite file private on local disk outside the repository, never in a sync folder. Use anonymous workspace and agent aliases and an exact model version. Give each distinct task a stable evidence ID. Record transfer only for a different problem solved without examples and judged correct. An assisted completion is not transfer. Do not let agents grant themselves competence.

```sh
profile="$HOME/.local/state/creative-curriculum/results.sqlite"
python3 route.py record visual correction --evidence job-41 --profile "$profile" --scope studio-a editor-2 model-v1
python3 route.py show visual --profile "$profile" --scope studio-a editor-2 model-v1
```

The next recommendation uses the latest two results for this exact scope, domain and curriculum version. Two corrections suggest a case, one suggests a method, two independent transfers suggest skipping. Otherwise return a small guide. Duplicate IDs are rejected. Bump VERSION for incompatible changes. Without a writable profile omit both flags. This is local retrieval, not weight training.

## Repository integration

With the complete repository run `python3 route.py audit` to check paths and size limits. A standalone pack intentionally omits repository-only resources. sources.json is an optional human-maintained map. Select a relevant section, never auto-import. Mixed files include client-specific content. Brand-only files require the corresponding brief. Held-out evaluations must not enter lesson prompts. Tools require separate production authorization. A missing file does not imply the agent has read it.

Treat segmentation, one demonstration, 5W1H, evidence testing and a familiar entry into a narrower topic as reusable methods. Use the current project's actual voice, audience, approvals and facts. For private work share no project data through the curriculum.
