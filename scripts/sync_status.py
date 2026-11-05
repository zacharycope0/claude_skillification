#!/usr/bin/env python3
"""Report what /sync-from-main would bring in, before merging anything. Read-only unless you fetch.

Usage:
  python3 scripts/sync_status.py                       # use release tags already in the local repo
  python3 scripts/sync_status.py --fetch               # git fetch origin --tags first (needs GitHub credentials;
                                                       #   Cowork has none, so GitHub Desktop users press "Fetch origin")
  python3 scripts/sync_status.py --from-bundle FILE    # import release tags from a .bundle file Zach emailed
  add --json for machine-readable output

For each common skill that changed between the user's last synced release and the latest one, it says
whether the user's branch left it untouched (safe to take), edited it in place (needs a conversation), or has
forks/personal skills built on it (review whether they're still needed).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import PurePosixPath

from skillify_common import (current_branch, die, git, is_git_repo, latest_release_tag, load_manifest, repo_root)


def changed_skills(root, skills_dir: str, old: str | None, new: str) -> set[str]:
    if old is None:  # no previous sync: everything on the release counts as changed
        return set(git(root, "ls-tree", "-d", "--name-only", f"{new}:{skills_dir}", check=False).stdout.split())
    out = git(root, "diff", "--name-only", f"{old}..{new}", "--", skills_dir).stdout.split("\n")
    return {PurePosixPath(p).parts[1] for p in out if p and len(PurePosixPath(p).parts) > 1}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--from-bundle")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = repo_root()
    if not is_git_repo(root):
        die("this folder is not a git repo (zip route). Ask Zach for an updated repo zip or a release .bundle file.")
    if args.fetch:
        git(root, "fetch", "origin", "--tags")
    if args.from_bundle:
        git(root, "bundle", "verify", args.from_bundle)
        git(root, "fetch", args.from_bundle, "refs/tags/v*:refs/tags/v*")

    manifest = load_manifest(root)
    skills_dir = manifest["layout"]["skills_dir"]
    branch = current_branch(root)
    latest = latest_release_tag(root)
    report: dict = {"branch": branch, "latest_release": latest,
                    "uncommitted_changes": bool(git(root, "status", "--porcelain").stdout.strip())}
    if not latest:
        report["status"] = "no-release-tags"
    else:
        last = git(root, "describe", "--tags", "--abbrev=0", "--match", "v*", "HEAD", check=False).stdout.strip() or None
        report["last_synced_release"] = last
        if git(root, "merge-base", "--is-ancestor", latest, "HEAD", check=False).returncode == 0:
            report["status"] = "up-to-date"
        else:
            report["status"] = "behind"
            mine = manifest["skills"]
            try:
                released = json.loads(git(root, "show", f"{latest}:skills-manifest.json").stdout)["skills"]
            except (json.JSONDecodeError, KeyError):
                released = {}
            items = []
            for name in sorted(changed_skills(root, skills_dir, last, latest)):
                rel = released.get(name, {})
                if rel.get("origin") != "common":
                    continue
                entry = {"skill": name}
                if name not in mine:
                    entry["situation"] = "new-common-skill"
                else:
                    edited = (git(root, "diff", "--quiet", last or latest, "HEAD", "--", f"{skills_dir}/{name}",
                                  check=False).returncode != 0) if last else False
                    entry["situation"] = "edited-in-place-on-your-branch" if edited else "untouched-safe-to-take"
                dependents = [n for n, e in mine.items()
                              if e.get("parent") == name or name in e.get("uses", [])]
                if dependents:
                    entry["your_skills_built_on_it"] = dependents
                items.append(entry)
            report["changed_common_skills"] = items
            removed = [n for n, e in mine.items() if e.get("origin") == "common" and n not in released]
            if removed:
                report["common_skills_removed_in_release"] = removed

    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    print(f"Branch: {report['branch']}   Latest release: {report['latest_release'] or 'none'}   "
          f"Last synced: {report.get('last_synced_release') or 'never'}")
    if report["uncommitted_changes"]:
        print("NOTE: there are uncommitted changes. Commit them before merging.")
    status = report["status"]
    if status == "no-release-tags":
        print("No release tags found. Fetch first (GitHub Desktop 'Fetch origin', --fetch, or --from-bundle).")
    elif status == "up-to-date":
        print("Up to date: the latest release is already merged into this branch.")
    else:
        print(f"Behind: merge {latest} to sync. Common skills changed in the release:")
        for it in report["changed_common_skills"]:
            extra = f"  <- your skills built on it: {', '.join(it['your_skills_built_on_it'])}" \
                if it.get("your_skills_built_on_it") else ""
            print(f"  - {it['skill']}: {it['situation']}{extra}")
        for n in report.get("common_skills_removed_in_release", []):
            print(f"  - {n}: removed from main in this release")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
