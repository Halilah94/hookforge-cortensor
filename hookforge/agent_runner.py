"""Live OpenMinion path: a real model-backed agent run.

Requires a configured provider (see README). The deterministic functions in
core.py are exposed as OpenMinion @tool functions so the model must ground
its brief in tool results (scores, timing, platform rules) instead of
inventing numbers.
"""
from __future__ import annotations

from openminion import Agent, ProviderError, TurnTimeoutError, tool

from .core import tool_payload

INSTRUCTIONS = (
    "HookForge: draft 3 hooks, score_title each, plan_timing, "
    "platform_checklist, then Markdown brief (hook+score, hooks, beats, "
    "caption, checklist). Call all tools in one round, then final answer immediately. No invented numbers. <250 words."
)


@tool(min_scope="READ_ONLY", idempotent=True)
def score_title(title: str) -> str:
    """Score a hook 0-100. JSON."""
    return tool_payload("score_title", title=title)


@tool(min_scope="READ_ONLY", idempotent=True)
def plan_timing(duration_seconds: int) -> str:
    """Beat sheet [beat,start,end,note]. JSON."""
    return tool_payload("plan_timing", duration_seconds=duration_seconds)


@tool(min_scope="READ_ONLY", idempotent=True)
def platform_checklist(platform: str) -> str:
    """Platform rules/checks. JSON."""
    return tool_payload("platform_checklist", platform=platform)


def run_live(topic: str, audience: str, platform: str, duration: int,
             session_id: str | None = None, timeout_seconds: int = 600) -> str:
    if session_id is None:
        # Fresh session per run: reusing one accumulates history and can
        # push later requests over small-context providers' prompt limits.
        import uuid
        session_id = f"hookforge-{uuid.uuid4().hex[:8]}"
    prompt = (f"Topic: {topic}\nAudience: {audience}\nPlatform: {platform}\n"
              f"Duration: {duration} seconds\nBuild the brief now.")
    try:
        with Agent(instructions=INSTRUCTIONS,
                   tools=[score_title, plan_timing, platform_checklist],
                   forced_tools=["score_title", "plan_timing", "platform_checklist"],
                   session_id=session_id) as agent:
            result = agent.run(prompt, timeout_seconds=timeout_seconds)
    except ProviderError as exc:
        raise RuntimeError(
            f"provider failed: {getattr(exc, 'code', '?')}: "
            f"{getattr(exc, 'message', exc)}. Configure a provider first "
            "(see README: `openminion setup --no-chat`).") from exc
    except TurnTimeoutError as exc:
        raise RuntimeError(f"turn timed out after {timeout_seconds}s: {exc}") from exc
    return f"{result.text}\n\n<!-- session={result.session_id} -->\n"
