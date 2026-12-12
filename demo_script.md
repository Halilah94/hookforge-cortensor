# Demo video script (1–5 minutes, target ~2:30)

Record screen + voiceover (or captions). Show real commands, no cuts that
hide a failure.

1. **0:00–0:20 Problem.** "I make short videos. Every post starts with the
   same loop: hook, timing, platform format. HookForge is a small OpenMinion
   agent that does that loop and grounds every number in tools."
2. **0:20–0:50 Offline run (no key).**
   `python app.py --offline --topic "Shenzhen: from fishing village to tech city" --audience "history fans"`
   Point at: scored hooks, beat sheet summing to 30s, checklist, and the
   OFFLINE label ("this is deterministic, not a model — honesty first").
3. **0:50–1:20 Code tour.** `agent_runner.py`: `Agent`, three `@tool`
   functions, `forced_tools`, `ProviderError`/`TurnTimeoutError` handling.
   `core.py`: the same functions are unit-tested (`python -m unittest`).
4. **1:20–2:10 Live run.** `openminion doctor --check-turn`, then
   `python app.py --live --topic "..."` with the real provider. Show the
   model calling `score_title` / `plan_timing` and the final brief.
   (Requires provider key — do not record this segment with echo and call
   it a model run.)
5. **2:10–2:30 Feedback.** One thing that worked (echo wiring check,
   pinned SDK), one rough edge (doctor log volume / echo+forced_tools
   silence), link to FEEDBACK.md.
