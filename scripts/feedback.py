#!/usr/bin/env python3
"""Log feedback for a skill and manage the end-of-run feedback question. See REPO_SPEC.md "Feedback".

Usage:
  python3 scripts/feedback.py should-ask SKILL            # prints ASK or MUTED
  python3 scripts/feedback.py log SKILL --kind feedback --text "..."
        kinds: feedback (user said it) | challenge (hard/broken part of the workflow)
               upgrade (Claude changed the skill) | request (asked for but not done, and why)
  python3 scripts/feedback.py mute SKILL                  # stop asking the end-of-run question
  python3 scripts/feedback.py unmute SKILL
"""
from __future__ import annotations

import argparse
import sys

from skillify_common import (current_username, layout_path, load_local_config, load_manifest, repo_root,
                             save_local_config, today)

KINDS = ("feedback", "challenge", "upgrade", "request")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("should-ask", "mute", "unmute"):
        sub.add_parser(c).add_argument("skill")
    p = sub.add_parser("log")
    p.add_argument("skill")
    p.add_argument("--kind", choices=KINDS, default="feedback")
    p.add_argument("--text", required=True)
    args = ap.parse_args(argv)

    root = repo_root()
    cfg = load_local_config(root)
    muted = set(cfg.get("feedback_muted", []))

    if args.cmd == "should-ask":
        print("MUTED" if args.skill in muted else "ASK")
    elif args.cmd in ("mute", "unmute"):
        (muted.add if args.cmd == "mute" else muted.discard)(args.skill)
        cfg["feedback_muted"] = sorted(muted)
        save_local_config(root, cfg)
        print(f"Feedback question {args.cmd}d for {args.skill}. "
              "You can still ask for improvements any time, just tell Claude.")
    else:
        fdir = layout_path(root, load_manifest(root), "feedback_dir")
        fdir.mkdir(exist_ok=True)
        path = fdir / f"{args.skill}.md"
        header = "" if path.is_file() else f"# Feedback: {args.skill}\n"
        entry = f"\n## {today()} · {args.kind} · {current_username(root) or 'unknown'}\n\n{args.text.strip()}\n"
        with path.open("a", encoding="utf-8") as fh:  # append in place (works on the Cowork mount)
            fh.write(header + entry)
        print(f"Logged {args.kind} to {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
