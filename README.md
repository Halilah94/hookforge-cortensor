# HookForge — a short-video brief agent on OpenMinion

HookForge turns one topic into a shootable short-video brief: scored hook
options, a beat sheet for your target length, a caption draft, and a
pre-publish checklist for your platform. It is a small, reliable agent built
for **Cortensor Hackathon #5** with the **OpenMinion 0.1 Python SDK**
(`openminion==0.1.25`).

Why this workflow: short-video creators repeat the same pre-production loop
for every post — pick a hook, fit it to 30 seconds, check platform format.
HookForge automates that loop, but grounds every number in deterministic
tools so the model cannot invent scores or timings.

## How the OpenMinion SDK is used

- `hookforge/agent_runner.py` builds an `openminion.Agent` with instructions,
  an explicit `session_id`, and three decorated tools
  (`@tool(min_scope="READ_ONLY", idempotent=True)`):
  - `score_title(title)` — explainable 0–100 hook score,
  - `plan_timing(duration_seconds)` — beat sheet that sums to the duration,
  - `platform_checklist(platform)` — format rules for Douyin / TikTok /
    Bilibili / Xiaohongshu / YouTube Shorts.
- `forced_tools=["score_title", "plan_timing", "platform_checklist"]` makes the first demo exercise a tool instead
  of leaving tool choice to the model.
- Provider failures and deadlines surface as the public `ProviderError` /
  `TurnTimeoutError` types and are reported, not swallowed.
- The same pure functions power an **offline mode** (below) so the workflow
  is testable with no API key. Offline output is template-based, is labelled
  as such in the brief itself, and is **not** a model run.

## Install

Python 3.11+ required (developed/tested on 3.12).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt   # openminion==0.1.25
python -c "from openminion import Agent, ProviderError, TurnTimeoutError, tool; print('SDK ready')"
```

## Run offline (no key, deterministic)

```bash
python app.py --offline --topic "Shenzhen: from fishing village to tech city" \
  --audience "history fans" --platform douyin --duration 30
```

See `examples/sample_brief_offline.md` for the exact output of that command.

## Run live (real model-backed run)

Configure one provider first. Cortensor Portal is the encouraged hosted path
(`CORTENSOR_API_KEY`, model `oss-20b`); any OpenMinion-supported provider
works (OpenAI, Anthropic, OpenRouter, Groq, Ollama local, …). Keep keys in
environment variables, never in source.

```bash
export CORTENSOR_API_KEY=...        # your key; do not commit it
openminion setup --provider cortensor-portal --no-chat
openminion doctor --check-turn
python app.py --live --topic "Shenzhen: from fishing village to tech city" \
  --audience "history fans" --platform douyin --duration 30
```

Credential-free wiring check (echo provider — verifies config/runtime only,
does **not** call a model and cannot prove tool use):

```bash
openminion config init --provider echo --force
openminion run "hello"
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Project layout

```
app.py                     CLI (--offline / --live)
hookforge/core.py          deterministic scoring / timing / platform logic
hookforge/agent_runner.py  OpenMinion Agent + @tool wrappers
tests/test_core.py         unit tests for the core logic
examples/                  sample briefs
FEEDBACK.md                Building Blocks Tested + What We Learned
```

## Honest status

- Offline mode and unit tests pass; the echo-provider wiring check passes.
- A real model-backed run is verified (2026-12-12) via Pollinations'
  anonymous OpenAI-compatible endpoint (no key): all three tools executed
  and the brief's scores/timings match the tools exactly. See
  `examples/sample_brief_live.md` and `FEEDBACK.md`. Anonymous limits
  (16k-char prompts, 1 reply/45s/IP) make it slow; a Portal/provider key
  is recommended for the demo recording.
