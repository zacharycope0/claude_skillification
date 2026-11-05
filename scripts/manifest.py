#!/usr/bin/env python3
"""Track where each skill came from and detect drift from main. See REPO_SPEC.md "Manifest".

Usage:
  python3 scripts/manifest.py status                       # every skill and its state
  python3 scripts/manifest.py check [SKILL ...] [--json]   # warnings to show the user (run at skill start)
  python3 scripts/manifest.py register SKILL --origin personal [--uses COMMON ...]
  python3 scripts/manifest.py register SKILL --origin fork --parent COMMON
  python3 scripts/manifest.py ack SKILL                    # user: "I know this differs from main, stop warning me"
  python3 scripts/manifest.py unregister SKILL             # skill deleted or moved to the user's private skills
  python3 scripts/manifest.py rehash [SKILL ...]           # MAIN ONLY (Zach): set base_hash = current hash

check states:
  clean               common skill identical to main's released version
  modified            common skill edited in place on this branch -> WARN the user (until acknowledged)
  modified-acked      edited in place, user acknowledged this main version -> no warning
  parent-updated      fork whose parent common skill changed since the fork -> suggest a review at sync
  unregistered        folder exists but no manifest entry -> register it
  missing             manifest entry but no folder
"""
from __future__ import annotations

import argparse
import json
import sys

from skillify_common import (current_branch, current_username, die, layout_path, load_manifest, name_problems, repo_root,
                             save_manifest, skill_dirs, skill_hash, today)


def states(root, manifest) -> dict[str, dict]:
    dirs = {d.name: d for d in skill_dirs(root, manifest)}
    skills = manifest["skills"]
    out: dict[str, dict] = {}
    for name in sorted(set(dirs) | set(skills)):
        entry = skills.get(name)
        if entry is None:
            out[name] = {"state": "unregistered", "origin": None}
            continue
        origin = entry.get("origin")
        info = {"origin": origin, "owner": entry.get("owner"), "parent": entry.get("parent")}
        if name not in dirs:
            info["state"] = "missing"
        elif origin == "common":
            cur = skill_hash(dirs[name])
            if cur == entry.get("base_hash"):
                info["state"] = "clean"
            else:
                ack = entry.get("deviation_ack") or {}
                info["state"] = "modified-acked" if ack.get("base_hash") == entry.get("base_hash") else "modified"
        elif origin == "fork":
            parent = skills.get(entry.get("parent") or "", {})
            if not parent:
                info["state"] = "parent-missing"
            elif parent.get("base_hash") != entry.get("parent_base_hash"):
                info["state"] = "parent-updated"
            else:
                info["state"] = "ok"
        else:
            info["state"] = "ok"
        out[name] = info
    return out


MESSAGES = {
    "modified": ("WARN", "{name} is a common skill that has been edited in place and no longer matches main's "
                 "released version. Tell the user they are using a version that deviates from the standard "
                 "workflow. Options: keep using it (run 'manifest.py ack {name}' if they don't want to be warned "
                 "again until main changes it), move their change into a '{user}-...' personal skill that calls "
                 "{name}, or restore main's version at the next sync."),
    "parent-updated": ("INFO", "{name} is a fork of {parent}, and {parent} has been updated on main since the fork. "
                       "At the next /sync-from-main, review whether the fork is still needed."),
    "parent-missing": ("WARN", "{name} is a fork of {parent}, which no longer exists in this repo."),
    "unregistered": ("WARN", "{name} has a folder but no manifest entry. Register it (personal or fork)."),
    "missing": ("WARN", "{name} is in the manifest but its folder is gone. Unregister it or restore the folder."),
}


def cmd_status(root, manifest, args) -> int:
    for name, info in states(root, manifest).items():
        extra = info.get("parent") or info.get("owner") or ""
        print(f"{info['state']:<15} {str(info['origin']):<9} {name}" + (f"  ({extra})" if extra else ""))
    return 0


def cmd_check(root, manifest, args) -> int:
    st = states(root, manifest)
    names = args.skills or list(st)
    user = current_username(root) or "<username>"
    results = []
    for name in names:
        info = st.get(name)
        if info is None:
            results.append({"skill": name, "level": "WARN", "state": "unknown", "message": f"{name} is not a skill in this repo."})
            continue
        if info["state"] in MESSAGES:
            level, tmpl = MESSAGES[info["state"]]
            results.append({"skill": name, "level": level, "state": info["state"],
                            "message": tmpl.format(name=name, parent=info.get("parent"), user=user)})
    if args.json:
        print(json.dumps(results, indent=2))
    elif not results:
        print("OK: no deviation warnings.")
    else:
        for r in results:
            print(f"{r['level']}: {r['message']}")
    return 0


def cmd_register(root, manifest, args) -> int:
    name = args.skill
    probs = name_problems(name)
    if probs:
        die("; ".join(probs))
    if not any(d.name == name for d in skill_dirs(root, manifest)):
        die(f"no folder skills/{name}/ yet. Create the skill first.")
    skills = manifest["skills"]
    if name in skills and not args.force:
        die(f"{name} is already registered as {skills[name].get('origin')}. Use --force to overwrite.")
    if args.origin == "common":
        if current_branch(root) != "main" and not args.force:
            die("common skills are only registered on main (by Zach). Users create '<username>-...' skills.")
        skills[name] = {"origin": "common", "from_template": args.from_template,
                        "base_hash": skill_hash(layout_path(root, manifest, "skills_dir") / name), "deviation_ack": None}
    else:
        owner = args.owner or current_username(root)
        if not owner:
            die("no username set. Run scripts/setup_user.py first, or pass --owner.")
        if not name.startswith(owner + "-"):
            die(f"user skills must be named '{owner}-<skill-name>'. Rename the folder (and the SKILL.md name).")
        entry = {"origin": args.origin, "owner": owner}
        if args.origin == "fork":
            parent = skills.get(args.parent or "")
            if not parent or parent.get("origin") != "common":
                die("--parent must name an existing common skill.")
            entry.update(parent=args.parent, parent_base_hash=parent.get("base_hash"))
        if args.uses:
            entry["uses"] = sorted(set(args.uses))
        skills[name] = entry
    save_manifest(root, manifest)
    print(f"Registered {name} as {args.origin}.")
    return 0


def cmd_ack(root, manifest, args) -> int:
    entry = manifest["skills"].get(args.skill)
    if not entry or entry.get("origin") != "common":
        die(f"{args.skill} is not a common skill; only edited-in-place common skills need acknowledging.")
    entry["deviation_ack"] = {"base_hash": entry.get("base_hash"), "by": current_username(root) or "unknown",
                              "date": today()}
    save_manifest(root, manifest)
    print(f"Acknowledged. No more deviation warnings for {args.skill} until main releases a new version of it.")
    return 0


def cmd_unregister(root, manifest, args) -> int:
    if manifest["skills"].pop(args.skill, None) is None:
        die(f"{args.skill} is not registered.")
    save_manifest(root, manifest)
    print(f"Unregistered {args.skill}.")
    return 0


def cmd_rehash(root, manifest, args) -> int:
    if current_branch(root) != "main" and not args.force:
        die("rehash is a main-branch operation (Zach, during /consolidate-workflow). On a user branch it would "
            "hide drift from main. Use --force only if you are sure.")
    dirs = {d.name: d for d in skill_dirs(root, manifest)}
    for name, entry in sorted(manifest["skills"].items()):
        if entry.get("origin") != "common" or (args.skills and name not in args.skills) or name not in dirs:
            continue
        new = skill_hash(dirs[name])
        if new != entry.get("base_hash"):
            entry["base_hash"] = new
            entry["deviation_ack"] = None
            print(f"rehashed {name}")
    save_manifest(root, manifest)
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    p = sub.add_parser("check"); p.add_argument("skills", nargs="*"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("register"); p.add_argument("skill")
    p.add_argument("--origin", choices=("personal", "fork", "common"), required=True)
    p.add_argument("--parent"); p.add_argument("--owner"); p.add_argument("--uses", nargs="*")
    p.add_argument("--from-template", action="store_true"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("ack"); p.add_argument("skill")
    p = sub.add_parser("unregister"); p.add_argument("skill")
    p = sub.add_parser("rehash"); p.add_argument("skills", nargs="*"); p.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    root = repo_root()
    manifest = load_manifest(root)
    return globals()[f"cmd_{args.cmd}"](root, manifest, args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
