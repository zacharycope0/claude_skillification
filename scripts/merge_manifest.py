#!/usr/bin/env python3
"""Resolve a skills-manifest.json merge conflict during /sync-from-main. Deterministic, no hand-editing.

Usage (while a `git merge <release-tag>` is in progress with a conflicted manifest):
  python3 scripts/merge_manifest.py

Rules:
  - spec_version, template_version, layout: from the release (main)
  - common skills: main's entries (new base_hash), but the user's deviation_ack is kept. It only suppresses
    warnings while its base_hash equals the current base_hash, so it lapses by itself when main changed the skill.
  - the user's fork/personal skills: from the user's branch
  - common skills the user has but main removed: kept, with "removed_from_main": true, so the agent can ask the
    user whether to keep it as a personal skill
Then it writes the file and `git add`s it.
"""
from __future__ import annotations

import json
import sys

from skillify_common import MANIFEST_NAME, die, git, repo_root, save_manifest


def stage(root, n: int) -> dict:
    cp = git(root, "show", f":{n}:{MANIFEST_NAME}", check=False)
    if cp.returncode != 0:
        die(f"{MANIFEST_NAME} is not in a merge conflict (no stage {n}). Nothing to do.")
    return json.loads(cp.stdout)


def main() -> int:
    root = repo_root()
    ours, theirs = stage(root, 2), stage(root, 3)
    merged = {k: theirs[k] for k in theirs if k != "skills"}
    skills: dict = {}
    for name, entry in theirs.get("skills", {}).items():
        new = dict(entry)
        mine = ours.get("skills", {}).get(name)
        if mine and entry.get("origin") == "common" and mine.get("deviation_ack"):
            new["deviation_ack"] = mine["deviation_ack"]
        skills[name] = new
    for name, entry in ours.get("skills", {}).items():
        if name in skills:
            continue
        if entry.get("origin") == "common":
            skills[name] = dict(entry, removed_from_main=True)
        else:
            skills[name] = entry
    merged["skills"] = skills
    save_manifest(root, merged)
    git(root, "add", MANIFEST_NAME)
    removed = [n for n, e in skills.items() if e.get("removed_from_main")]
    print(f"Merged {MANIFEST_NAME}: {len(theirs.get('skills', {}))} from the release, "
          f"{len(skills) - len(theirs.get('skills', {}))} kept from your branch.")
    if removed:
        print("Removed from main but still on your branch (ask the user): " + ", ".join(removed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
