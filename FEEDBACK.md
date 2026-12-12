# Building Blocks Tested

Tested with `openminion==0.1.25` on Python 3.12.3 (Linux), 2026-12-11.

| Building block | How HookForge uses it | Result |
|---|---|---|
| Python SDK install | `pip install openminion==0.1.25` in a venv | Works; import check from the quickstart passes verbatim |
| `Agent` facade | instructions + `session_id` + context-manager cleanup in `agent_runner.py` | Constructs and runs against the echo provider; returns `result.text` / `result.session_id` |
| `@tool` decorated functions | `score_title`, `plan_timing`, `platform_checklist` with `min_scope="READ_ONLY"`, `idempotent=True` | Registration accepted; **model-selected/forced tool execution not yet verified** (echo cannot prove it) |
| `forced_tools` | `forced_tools=["score_title"]` | Accepted by `Agent`; effect pending a real model run |
| Sessions | explicit `session_id="hookforge-demo"` | Echo run reports the same session id back |
| Echo provider | `openminion config init --provider echo --force`, `openminion run "hello"` | Works credential-free; output is `openminion: hello` |
| Provider discovery | `openminion setup --list-providers` | Lists presets incl. `cortensor-portal` (`CORTENSOR_API_KEY`, `oss-20b`) and local `ollama` (no key) |
| Error types | `ProviderError` / `TurnTimeoutError` caught and re-raised with guidance | Code path in place; not yet triggered against a real failing provider |
| CLI diagnostics | `openminion doctor` | Runs, but emits a very large INFO log (100+ tool-bootstrap lines) before any verdict |

Not yet tested (needs a provider key / Portal access): real model run,
native tool calls, structured output (`output_type`), streaming
(`run_stream`), approval flow, memory, delegation/subagents.

# What We Learned

What worked:
- The quickstart's pinned version + import check is exactly reproducible;
  pinning `openminion==0.1.25` in `requirements.txt` just works.
- The echo provider is a genuinely useful credential-free wiring check for
  hackathon builders who do not have Portal access yet.
- `@tool` on plain functions keeps deterministic business logic unit-testable
  outside the agent — our scoring/timing logic has plain `unittest` coverage.

Rough edges / actionable feedback:
1. **Doctor output is hard to read.** `openminion doctor` prints 100+ INFO
   bootstrap lines; a short summary-first verdict (provider, model, key
   present?, one-line result) with verbose logs behind a flag would help
   first-time builders. (Version 0.1.25, Linux, echo config.)
2. **Echo + forced_tools is silently a no-op.** With the echo provider, an
   `Agent` run with `forced_tools` returns the echoed prompt with no warning
   that no tool ran. A `result.metadata` flag or a stderr note like
   "echo provider: tools not executed" would prevent false confidence.
   Repro: configure echo, run `python app.py --live --topic "test"`.
3. **Config file is huge for a hello-world.** `config init` writes a
   several-hundred-line `agents.json` (all providers, policies, telemetry).
   A minimal commented starter config, or docs showing the smallest valid
   subset, would lower the review burden before committing a project config.
4. **Absolute paths in generated config.** The generated `agents.json`
   embeds an absolute storage path, which breaks if the project folder moves
   or is cloned elsewhere; a project-relative default would be safer to share.
5. **Portal access path for hackathon builders is unclear from the SDK
   side.** `setup --list-providers` names `cortensor-portal` and
   `CORTENSOR_API_KEY`, but where a Hackathon #5 participant obtains that key
   is not discoverable from the CLI/docs we read. One line in the provider
   listing pointing to the access process would help.

TODO before submission: run `--live` against a real provider (Portal if
access is granted), record tool-call behaviour/latency here, and update the
table above with observed results instead of expectations.

## Update 2026-12-12: real model run verified (Pollinations anonymous)

Live run succeeded with the `custom-openai-compatible` preset pointed at
`https://text.pollinations.ai/openai`, model `openai` (upstream
`gpt-6-luna-classic`, anonymous tier, no key). Native tool calls worked:
all three `@tool` functions executed, and the brief's scores (37/37/25),
beat timings and platform values match the deterministic tools exactly.
Output: `examples/sample_brief_live.md`.

New rough edges found:
6. **Default prompt is too large for small-context free providers.**
   OpenMinion's assembled system prompt (act-loop guidance + task header
   with active-state JSON + runtime grounding) is ~10k chars before any
   tool results; after one tool round requests reached 17–19k chars,
   exceeding Pollinations' 16k anonymous cap (HTTP 413). No config knob
   shrinks the act-loop guidance or task header. A "compact prompt" mode
   for small-context providers would help hackathon builders on free tiers.
7. **Rate-limit handling:** anonymous Pollinations allows 1 reply/45s/IP
   (HTTP 402). The SDK retries quickly, burning attempts; honoring
   `Retry-After` / backing off on 402/429 would make free-tier providers
   usable. A full HookForge turn needed ~9 model calls and ~7 minutes
   with external pacing; the default 300s turn limit killed an earlier
   attempt mid-closure (`Stopped: turn time limit reached`).
8. **Session reuse bloat:** reusing one `session_id` accumulates history
   into later prompts; HookForge now uses a fresh session per run.
9. Groq preset default model `llama-3.3-70b-versatile` was deprecated for
   free/dev tiers on 2026-08-16 (replacement `openai/gpt-oss-120b`);
   preset defaults should track provider deprecations.
