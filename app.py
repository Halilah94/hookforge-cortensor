#!/usr/bin/env python3
"""HookForge CLI.

  python app.py --offline --topic "Shenzhen city history in 30 seconds"
  python app.py --live    --topic "..."   # real OpenMinion model run
"""
import argparse
import sys

from hookforge.core import build_brief_offline


def main() -> int:
    p = argparse.ArgumentParser(description="HookForge short-video brief agent")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true",
                      help="deterministic template mode, no model, no API key")
    mode.add_argument("--live", action="store_true",
                      help="real OpenMinion model-backed run (provider must be configured)")
    p.add_argument("--topic", required=True)
    p.add_argument("--audience", default="creators")
    p.add_argument("--platform", default="douyin",
                   choices=["douyin", "tiktok", "bilibili", "xiaohongshu", "youtube-shorts"])
    p.add_argument("--duration", type=int, default=30)
    p.add_argument("--out", help="also write the brief to this file")
    args = p.parse_args()

    if args.offline:
        brief = build_brief_offline(args.topic, args.audience, args.platform, args.duration)
    else:
        from hookforge.agent_runner import run_live
        try:
            brief = run_live(args.topic, args.audience, args.platform, args.duration)
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    print(brief)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(brief)
        print(f"[written to {args.out}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
