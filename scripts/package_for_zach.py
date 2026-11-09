#!/usr/bin/env python3
"""Zip the whole repo, as this user has updated it, so it can be emailed to Zach (the zip route).

Usage:
  python3 scripts/package_for_zach.py [--out FOLDER]                     # user -> Zach
  python3 scripts/package_for_zach.py --no-local-config --out FOLDER     # Zach -> new zip-route user

Includes: everything git tracks plus untracked files that are not ignored, the .git folder (so the user's local
commits on user/<username> come through and Zach can push the branch for them), and skillification.local.json
(useful context for Zach's consolidation; he never commits it).
Skips: other gitignored files (user data should never be in the repo folder anyway) and git *.lock files.
Writes with Python zipfile, not the zip CLI (the CLI fails on the Cowork mount). The zip goes OUTSIDE the repo,
by default next to it (next to the data folder).
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from skillify_common import (LOCAL_CONFIG_NAME, current_username, data_dir, git, is_git_repo, repo_root)

FALLBACK_SUFFIXES = {".md", ".py", ".json", ".zip", ".txt", ".yaml", ".yml"}


def files_to_include(root: Path, local_config: bool = True) -> tuple[list[Path], list[str]]:
    notes: list[str] = []
    files: set[Path] = set()
    if is_git_repo(root):
        listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout.split("\0")
        files |= {root / p for p in listed if p and (root / p).is_file()}
        files |= {f for f in (root / ".git").rglob("*") if f.is_file() and not f.name.endswith(".lock")}
        if git(root, "status", "--porcelain").stdout.strip():
            notes.append("there are uncommitted changes. They are included as files, but Zach will see them as "
                         "uncommitted work. Committing first is better.")
    else:
        notes.append("not a git repo: including only skill/doc/script file types.")
        files |= {f for f in root.rglob("*") if f.is_file() and f.suffix in FALLBACK_SUFFIXES}
    cfg = root / LOCAL_CONFIG_NAME
    if local_config and cfg.is_file():
        files.add(cfg)
    return sorted(files), notes


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="folder to write the zip into (default: next to the data folder, i.e. the folder containing the repo)")
    ap.add_argument("--no-local-config", action="store_true",
                    help="leave out skillification.local.json (Zach uses this when zipping the repo to SEND to a user)")
    args = ap.parse_args(argv)

    root = repo_root()
    # data_dir().parent is the real parent folder, also in Cowork where ../ of the repo mount is not writable
    out_dir = Path(args.out).resolve() if args.out else data_dir(root).parent
    if out_dir == root or root in out_dir.parents:
        print("ERROR: write the zip outside the repo folder.", file=sys.stderr)
        return 1
    user = current_username(root) or "unknown-user"
    out = out_dir / f"{root.name}-{user}-{datetime.now():%Y%m%d-%H%M}.zip"

    files, notes = files_to_include(root, local_config=not args.no_local_config)
    for n in notes:
        print(f"NOTE: {n}")
    print(f"Packaging {len(files)} files ...")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, f in enumerate(files, 1):
            zf.write(f, Path(root.name) / f.relative_to(root))
            if i % 500 == 0:
                print(f"  {i}/{len(files)}")
    print(f"Done: {out} ({out.stat().st_size / 1048576:.1f} MB)")
    print("Email this file to Zach. It contains your skills, notes, local settings and commit history, not your data folder.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
