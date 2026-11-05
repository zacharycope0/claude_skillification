#!/usr/bin/env python3
"""Read or change the per-user local config (skillification.local.json; gitignored). See REPO_SPEC.md.

Usage:
  python3 scripts/local_config.py show
  python3 scripts/local_config.py get KEY
  python3 scripts/local_config.py set KEY VALUE
  python3 scripts/local_config.py data-dir          # absolute path of the user's data folder (outside the repo)

Use scripts/setup_user.py for first-time setup and scripts/feedback.py for feedback muting.
"""
from __future__ import annotations

import argparse
import json
import sys

from skillify_common import (GIT_ROUTES, TECH_COMFORT, data_dir, die, load_local_config, name_problems, repo_root,
                             save_local_config)

CHOICES = {"tech_comfort": TECH_COMFORT, "git_route": GIT_ROUTES}
SETTABLE = ("username", "display_name", "email", "tech_comfort", "git_route", "data_dir", "private_context")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    sub.add_parser("data-dir")
    sub.add_parser("get").add_argument("key")
    p = sub.add_parser("set"); p.add_argument("key", choices=SETTABLE); p.add_argument("value")
    args = ap.parse_args(argv)

    root = repo_root()
    cfg = load_local_config(root)
    if args.cmd == "show":
        print(json.dumps(cfg, indent=2, ensure_ascii=False) if cfg else "No local config yet. Run scripts/setup_user.py.")
    elif args.cmd == "data-dir":
        print(data_dir(root, cfg))
    elif args.cmd == "get":
        val = cfg.get(args.key)
        print("" if val is None else (json.dumps(val) if not isinstance(val, str) else val))
    else:
        if args.key in CHOICES and args.value not in CHOICES[args.key]:
            die(f"{args.key} must be one of {', '.join(CHOICES[args.key])}")
        if args.key == "username" and name_problems(args.value):
            die("; ".join(name_problems(args.value)))
        cfg[args.key] = args.value
        save_local_config(root, cfg)
        print(f"Set {args.key}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
