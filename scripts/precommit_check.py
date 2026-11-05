#!/usr/bin/env python3
"""Pre-commit backstop: block user data, oversized files, and the local config. Run by .githooks/pre-commit.

Usage: python3 scripts/precommit_check.py        # checks the files staged for commit

Rules (REPO_SPEC.md "User data"):
  - allowed anywhere: *.md, *.py, skills-manifest.json, dist/*.zip, .gitignore, .gitattributes, .githooks/pre-commit
  - also allowed inside skills/<name>/: *.json, *.txt, *.yaml, *.yml (small templates/schemas)
  - nothing over 1 MB
  - never skillification.local.json
"""
from __future__ import annotations

import sys
from pathlib import PurePosixPath

from skillify_common import LOCAL_CONFIG_NAME, MANIFEST_NAME, git, repo_root

MAX_BYTES = 1024 * 1024
ROOT_FILES = {".gitignore", ".gitattributes", MANIFEST_NAME, ".githooks/pre-commit"}
ANY_SUFFIXES = {".md", ".py"}
SKILL_EXTRA_SUFFIXES = {".json", ".txt", ".yaml", ".yml"}


def allowed(path: str) -> bool:
    p = PurePosixPath(path)
    if path in ROOT_FILES or p.suffix in ANY_SUFFIXES:
        return True
    if len(p.parts) == 2 and p.parts[0] == "dist" and p.suffix == ".zip":
        return True
    return len(p.parts) >= 3 and p.parts[0] == "skills" and p.suffix in SKILL_EXTRA_SUFFIXES


def main() -> int:
    root = repo_root()
    staged = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").stdout.split("\0")
    problems = []
    for path in filter(None, staged):
        if PurePosixPath(path).name == LOCAL_CONFIG_NAME:
            problems.append(f"{path}: the local config holds private info and must never be committed")
            continue
        if not allowed(path):
            problems.append(f"{path}: not an allowed file type. User data belongs in your data folder outside the repo")
            continue
        size = int(git(root, "cat-file", "-s", f":{path}").stdout.strip() or 0)
        if size > MAX_BYTES:
            problems.append(f"{path}: {size / 1048576:.2f} MB is over the 1 MB limit")
    if problems:
        print("Commit blocked by scripts/precommit_check.py:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        print("Unstage with: git restore --staged <file>", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
