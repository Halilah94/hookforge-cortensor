"""Deterministic core logic for HookForge.

These pure functions are exposed to the model as OpenMinion tools in
``agent_runner.py`` and are also used directly by the offline mode, so the
workflow can be demonstrated and unit-tested with no API key. Offline output
is template-based and is labelled as such; it is NOT a model run.
"""
from __future__ import annotations

import json
import re

CURIOSITY_WORDS = (
    "why", "how", "secret", "never", "stop", "mistake", "nobody",
    "actually", "before", "after", "hidden", "wrong", "free",
    "为什么", "怎么", "秘密", "别再", "没人", "其实", "隐藏", "免费",
)

PLATFORM_RULES = {
    "douyin": {"aspect": "9:16 vertical", "caption_max": 55, "tags": "3-5 tags",
               "note": "Hook<2s, subtitles."},
    "tiktok": {"aspect": "9:16 vertical", "caption_max": 150, "tags": "3-5 tags",
               "note": "Hook in first 2s; on-screen text; loop-friendly ending."},
    "bilibili": {"aspect": "16:9 or 9:16", "caption_max": 80, "tags": "3-6 tags",
                 "note": "Title carries search keywords; chapters for >60s."},
    "xiaohongshu": {"aspect": "3:4 or 9:16", "caption_max": 100, "tags": "5-8 tags",
                    "note": "Cover is the hook; first line repeats the promise."},
    "youtube-shorts": {"aspect": "9:16 vertical", "caption_max": 100, "tags": "2-3 tags",
                       "note": "Under 60s; title <= 40 chars works best."},
}


def score_title(title: str) -> dict:
    """Score a short-video title/hook from 0-100 with explainable reasons."""
    t = title.strip()
    score, reasons = 40, []
    n = len(t)
    if 8 <= n <= 32:
        score += 20; reasons.append("good length")
    elif n > 45:
        score -= 15; reasons.append("too long")
    else:
        reasons.append("very short")
    if re.search(r"\d", t):
        score += 12; reasons.append("has number")
    if "?" in t or "？" in t:
        score += 8; reasons.append("question hook")
    hits = [w for w in CURIOSITY_WORDS if w in t.lower()]
    if hits:
        score += min(16, 8 * len(hits)); reasons.append(f"curiosity: {','.join(hits[:2])}")
    if re.search(r"\b(you|your)\b|你", t.lower()):
        score += 8; reasons.append("direct address")
    if t.count("!") + t.count("！") > 1:
        score -= 10; reasons.append("spammy punctuation")
    return {"title": t, "score": max(0, min(100, score)), "reasons": reasons}


def plan_timing(duration_seconds: int) -> list[dict]:
    """Split a short video into beats. Hook first, payoff before the end."""
    d = max(10, min(180, int(duration_seconds)))
    beats = [
        (0.00, 0.10, "Hook", "Promise."),
        (0.10, 0.30, "Setup", "Context."),
        (0.30, 0.70, "Payoff steps", "Steps."),
        (0.70, 0.90, "Proof / twist", "Proof."),
        (0.90, 1.00, "Close", "CTA."),
    ]
    out = []
    for a, b, name, note in beats:
        out.append({"beat": name, "start_s": round(d * a, 1), "end_s": round(d * b, 1), "note": note})
    return out


def platform_checklist(platform: str) -> dict:
    key = platform.strip().lower()
    rules = PLATFORM_RULES.get(key, {"aspect": "9:16 vertical", "caption_max": 100,
                                      "tags": "3-5 tags", "note": "Generic short-video defaults."})
    return {"platform": key, **rules,
            "checks": ["Hook frame 1", "Subtitles", "Licensed audio"]}


def _hook_candidates(topic: str, audience: str) -> list[str]:
    topic = topic.split(":")[0].split("：")[0].strip()  # short form fits a hook
    return [
        f"Stop doing {topic} the hard way",
        f"3 {topic} mistakes {audience} keep making",
        f"Why does {topic} actually work?",
        f"{topic} in 30 seconds: the part nobody shows you",
        f"I tried {topic} for 7 days — here is what changed",
    ]


def build_brief_offline(topic: str, audience: str = "creators",
                        platform: str = "douyin", duration: int = 30) -> str:
    """Template-based brief. Deterministic; clearly not a model output."""
    scored = sorted((score_title(h) for h in _hook_candidates(topic, audience)),
                    key=lambda x: -x["score"])
    best = scored[0]
    timing = plan_timing(duration)
    plat = platform_checklist(platform)
    lines = [
        f"# Short-video brief: {topic}",
        "",
        "> Mode: OFFLINE (deterministic templates + scoring tools). "
        "No model was called. Use `--live` for a real OpenMinion model run.",
        "",
        f"- Audience: {audience}",
        f"- Platform: {plat['platform']} ({plat['aspect']}, {plat['tags']})",
        f"- Target length: {duration}s",
        "",
        "## Recommended hook",
        f"**{best['title']}** (score {best['score']}/100 — {'; '.join(best['reasons'])})",
        "",
        "## Hook options (scored)",
    ]
    lines += [f"- {s['score']:>3}/100  {s['title']}" for s in scored]
    lines += ["", "## Beat sheet"]
    lines += [f"- {b['start_s']:>5.1f}-{b['end_s']:>5.1f}s  **{b['beat']}** — {b['note']}"
              for b in timing]
    lines += ["", "## Caption draft",
              f"{best['title']} — full breakdown in the video. Save this for later.",
              "", "## Pre-publish checklist"]
    lines += [f"- [ ] {c}" for c in plat["checks"]]
    lines += [f"- [ ] Platform note: {plat['note']}", "",
              "## Risks",
              "- Verify any factual claim in the script before filming.",
              "- Use only original or licensed audio/images; disclose AI-generated media where required."]
    return "\n".join(lines) + "\n"


def tool_payload(name: str, **kwargs) -> str:
    """Compact JSON for model tools (small-context providers count chars)."""
    if name == "score_title":
        r = score_title(**kwargs)
        data = {"title": r["title"], "score": r["score"], "why": r["reasons"]}
    elif name == "plan_timing":
        data = [[b["beat"], b["start_s"], b["end_s"], b["note"]]
                for b in plan_timing(**kwargs)]
    else:
        r = platform_checklist(**kwargs)
        data = {"platform": r["platform"], "aspect": r["aspect"],
                "caption_max": r["caption_max"], "tags": r["tags"],
                "note": r["note"], "checks": r["checks"]}
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
