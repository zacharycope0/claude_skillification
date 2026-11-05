#!/usr/bin/env python3
"""Validate every skill and build dist/<skill>.zip for upload to the Claude app.

Usage:
  python3 scripts/build_dist.py               # validate + build all skills
  python3 scripts/build_dist.py SKILL ...     # just these
  python3 scripts/build_dist.py --check       # exit 1 if any zip is missing or out of date (writes nothing)

Each zip has the skill folder at its root (<skill>/SKILL.md), the layout the Claude app expects.
Zips are deterministic (sorted entries, fixed timestamps, LF text), and a zip is only rewritten when
its contents change, so rebuilding unchanged skills never creates a git change.
"""
from __future__ import annotations

import argparse
import io
import sys
import zipfile
from pathlib import Path

from skillify_common import (iter_skill_files, layout_path, load_manifest, normalized_bytes, repo_root,
                             skill_dirs, validate_skill)

FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def expected_entries(skill_dir: Path) -> dict[str, bytes]:
    return {f"{skill_dir.name}/{f.relative_to(skill_dir).as_posix()}": normalized_bytes(f)
            for f in iter_skill_files(skill_dir)}


def zip_bytes(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for arc in sorted(entries):
            info = zipfile.ZipInfo(arc, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, entries[arc])
    return buf.getvalue()


def existing_entries(zip_path: Path) -> dict[str, bytes] | None:
    if not zip_path.is_file():
        return None
    try:
        with zipfile.ZipFile(zip_path) as zf:
            return {n: zf.read(n) for n in zf.namelist() if not n.endswith("/")}
    except zipfile.BadZipFile:
        return None


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skills", nargs="*")
    ap.add_argument("--check", action="store_true", help="report out-of-date zips without writing")
    args = ap.parse_args(argv)

    root = repo_root()
    manifest = load_manifest(root)
    dist = layout_path(root, manifest, "dist_dir")
    all_dirs = {d.name: d for d in skill_dirs(root, manifest)}
    names = args.skills or sorted(all_dirs)
    failed = stale = False

    for name in names:
        d = all_dirs.get(name)
        if d is None:
            print(f"FAIL  {name}: no folder in {layout_path(root, manifest, 'skills_dir').name}/")
            failed = True
            continue
        problems = validate_skill(d)
        if name not in manifest["skills"]:
            problems.append("not registered in skills-manifest.json (run scripts/manifest.py register)")
        if problems:
            failed = True
            print(f"FAIL  {name}")
            for p in problems:
                print(f"        - {p}")
            continue
        want = expected_entries(d)
        out = dist / f"{name}.zip"
        if existing_entries(out) == want:
            print(f"OK    {name} (up to date)")
            continue
        if args.check:
            print(f"STALE {name}: {out.relative_to(root)} is missing or out of date")
            stale = True
            continue
        dist.mkdir(exist_ok=True)
        out.write_bytes(zip_bytes(want))  # overwrite in place (no temp+rename; see skillify_common)
        print(f"BUILT {name} -> {out.relative_to(root)}")

    if not args.skills and dist.is_dir():
        for z in sorted(dist.glob("*.zip")):
            if z.stem not in all_dirs:
                print(f"ORPHAN {z.relative_to(root)}: no matching skill folder. Remove it (git rm).")
                stale = True

    return 1 if failed or (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
