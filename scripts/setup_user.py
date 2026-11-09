#!/usr/bin/env python3
"""First-time setup for a user of this skills repo. Safe to re-run; it only fills in what's missing.

Usage:
  python3 scripts/setup_user.py --username jane --display-name "Jane Doe" --email jane@example.org \
      --tech-comfort beginner --git-route github-desktop [--data-dir ../my-data] [--no-branch]

Steps (each prints a line):
  1. write skillification.local.json (gitignored)
  2. create the data folder OUTSIDE the repo (default ../<repo-folder>-data; in Cowork, connect the repo's parent
     folder too and it is found automatically)
  3. set this repo's local git identity if none is set (the Cowork VM has none)
  4. point git at the repo's pre-commit hook (core.hooksPath = .githooks) and set core.fileMode=false
     (repos copied from WSL or unzipped otherwise show every script as "modified")
  5. create/switch to the user's branch user/<username>, starting from the latest release tag

username defaults to the git user.name, made safe for skill names (lowercase letters, numbers, single hyphens).
"""
from __future__ import annotations

import argparse
import sys

from skillify_common import (GIT_ROUTES, TECH_COMFORT, current_branch, data_dir, die, git, is_git_repo,
                             latest_release_tag, load_local_config, name_problems, repo_root, sanitize_username,
                             save_local_config, today)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--username")
    ap.add_argument("--display-name")
    ap.add_argument("--email")
    ap.add_argument("--tech-comfort", choices=TECH_COMFORT)
    ap.add_argument("--git-route", choices=GIT_ROUTES)
    ap.add_argument("--data-dir")
    ap.add_argument("--no-branch", action="store_true", help="skip creating/switching to user/<username>")
    args = ap.parse_args(argv)

    root = repo_root()
    has_git = is_git_repo(root)
    cfg = load_local_config(root)

    # 1. local config
    username = args.username or cfg.get("username")
    if not username and has_git:
        username = git(root, "config", "user.name", check=False).stdout.strip()
    username = sanitize_username(username or "")
    if not username or name_problems(username):
        die("need a username: pass --username (short, lowercase, e.g. 'jane' or 'jdoe').")
    if args.email and "@" not in args.email:
        die(f"'{args.email}' is not a full email address. Ask the user for the complete address; don't guess.")
    for key, val in (("username", username), ("display_name", args.display_name), ("email", args.email),
                     ("tech_comfort", args.tech_comfort), ("git_route", args.git_route), ("data_dir", args.data_dir)):
        if val:
            cfg[key] = val
    cfg.setdefault("data_dir", f"../{root.name}-data")
    cfg.setdefault("feedback_muted", [])
    cfg.setdefault("private_context", "")
    cfg.setdefault("created", today())
    save_local_config(root, cfg)
    print(f"[1/5] local config saved for '{username}' (skillification.local.json, not committed)")

    # 2. data folder outside the repo
    ddir = data_dir(root, cfg)
    if ddir == root or root in ddir.parents:
        die(f"data_dir {ddir} is inside the repo folder. User data must live outside it; choose another path.")
    try:
        ddir.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        die(f"can't create the data folder {ddir}. In Cowork, connect the folder that CONTAINS the repo folder "
            "(its parent) as well, then re-run; the data folder is created next to the repo there. Don't pass a "
            "/sessions/... path to --data-dir: those change every Cowork session.")
    print(f"[2/5] data folder ready: {ddir}")

    if not has_git:
        print("[3/5] skipped: this folder is not a git repo (zip route). Your work will be sent with "
              "/package-skills-for-zach.")
        print("[4/5] skipped")
        print("[5/5] skipped")
        return 0

    # 3. git identity (repo-local only)
    for key, val in (("user.name", cfg.get("display_name") or username), ("user.email", cfg.get("email"))):
        if not git(root, "config", key, check=False).stdout.strip():
            if not val:
                die(f"git {key} is not set. Re-run with --email (and --display-name).")
            git(root, "config", key, val)
    print("[3/5] git identity set for this repo")

    # 4. hooks, and ignore file-permission noise (zips and Windows/WSL copies flip the executable bit)
    git(root, "config", "core.hooksPath", ".githooks")
    git(root, "config", "core.fileMode", "false")
    print("[4/5] pre-commit check enabled (.githooks/pre-commit)")

    # 5. user branch
    branch = f"user/{username}"
    if args.no_branch or current_branch(root) == branch:
        print(f"[5/5] on branch {current_branch(root)}")
    else:
        if git(root, "status", "--porcelain").stdout.strip():
            die("there are uncommitted changes; commit them before switching branches.")
        exists = git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False).returncode == 0
        if exists:
            git(root, "checkout", branch)
        else:
            start = latest_release_tag(root) or "HEAD"
            git(root, "checkout", "-b", branch, start)
        print(f"[5/5] on branch {branch}" + ("" if exists else f" (new, started from {start})"))

    print("\nSetup done. Next: install the skills into the Claude app FROM THIS FOLDER (propose skills/<name>/SKILL.md "
          "word for word, or upload dist/<name>.zip), then run /workflow-audit. All future skills are built in "
          "skills/ first; see CLAUDE.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
