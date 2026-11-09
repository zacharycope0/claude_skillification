---
name: sync-from-main
description: Brings the organization's latest released common skills into the user's own copy of the skills repo, keeping the common skills as close to the standard as possible and turning any personal tweaks into small personal skills that build on the common ones. Use when the user says /sync-from-main, "get the latest skills", "update my skills", "Zach released a new version", "sync with main", or when a deviation warning says a common skill was updated. Also use when the user wants to undo a sync that went wrong.
---

# Sync from main

The org's common skills live on `main`. Zach releases them as tags (`v0.2.0`, ...). This skill merges the latest release into the user's branch `user/<username>`. The goal is that **everyone uses the same common skills**: they come in mostly unchanged, and anything personal survives as a small personal skill on top.

**First, follow "1. Start" in `docs/SKILL_CONVENTIONS.md`.** Then make sure everything is committed (`git status`). If it isn't, commit the user's current work first, so the sync can be undone cleanly.

## 1. Get the latest release

How you get it depends on `git_route` in the local config:

- **`claude-code`:** `python3 scripts/sync_status.py --fetch`
- **`github-desktop`:** Cowork has no GitHub login, so ask the user to open GitHub Desktop and press **Fetch origin**. Then run `python3 scripts/sync_status.py`.
- **`zip`:** ask the user for the release `.bundle` file Zach sent, saved outside the repo folder. Then run `python3 scripts/sync_status.py --from-bundle <path>`. If they have no bundle, tell them to ask Zach for one.

If the output says **up to date**, tell the user and stop (after the End step).

## 2. Explain what's coming, in plain language

`sync_status.py` lists each common skill that changed, with one of these situations:

- **`new-common-skill`:** new for everyone. Mention what it does.
- **`untouched-safe-to-take`:** the user never changed it, so it just updates.
- **`edited-in-place-on-your-branch`:** the user (or Claude, for them) changed the common skill directly. This needs a decision, described in step 4.
- **`your_skills_built_on_it`:** their forks or wrappers depend on it. Review these after merging, as described in step 4.
- **`removed from main`:** Zach retired it. Ask whether they still use it. If they do, it can become a personal skill.

Summarize this in a few sentences and get a go-ahead before merging.

## 3. Merge

Run `git merge --no-ff <latest-tag> -m "sync: merge <latest-tag> into user/<username>"`.

- **No conflicts:** go to step 4.
- **Conflicts:** resolve them with the user, using these defaults:
  - **Files under `skills/<common-skill>/`:** take main's version (`git checkout --theirs <path>`). The user's change gets carried forward as a personal skill in step 4, so before you overwrite it, save a copy of their version: `git show HEAD:<path>`.
  - **`skills-manifest.json`:** never hand-edit it. Run `python3 scripts/merge_manifest.py`. It takes main's entries for common skills, keeps the user's own `<username>-...` skills, and stages the result.
  - **`feedback/`, `workflows/<username>.md`:** keep both sides.
  - **`dist/*.zip`:** take either version. They get rebuilt in step 5.

  Then `git add` the resolved files and run `git commit --no-edit`.

If anything goes badly, you can undo the merge. See "Going back to a previous version" in `docs/COWORK_AND_GIT.md`.

## 4. Re-home personal changes

Run `python3 scripts/manifest.py check`, then deal with each result.

- **A common skill the user had edited in place** (now replaced by main's version, or still showing `modified`):
  1. Compare their version with main's.
  2. Did main's new version pick up their change? Zach may have promoted it. If so, nothing is needed, so tell them.
  3. If not, suggest a **small personal skill** `<username>-<name>`. It calls the common skill and adds only their feature. Register it with `--origin personal --uses <common>`. This is the preferred outcome.
  4. If the change is too deep to wrap, make a fork `<username>-<common>` (`--origin fork --parent <common>`) or keep it in place. Keeping it in place means the deviation warning shows. If they don't want it, run `manifest.py ack`.
- **A fork whose parent was updated (`parent-updated`):** compare the fork with the new parent.
  - If the parent now covers what the fork did, suggest deleting the fork and using the common skill: remove the folder, `git rm` it, then `manifest.py unregister`.
  - Otherwise, update the fork to build on the new parent. Then refresh its record with `python3 scripts/manifest.py register <fork> --origin fork --parent <common> --force`.
- **A personal skill that `uses` a changed common skill:** check that it still works with the new version.

Don't push the user to give up a personal feature. The aim is the smallest personal layer on top of shared skills, not forcing everyone into the same mold.

## 5. Rebuild and reinstall

1. Run `python3 scripts/build_dist.py`. It must end with no `FAIL` lines.
2. **Reinstall the changed skills in the Claude app, from the repo** (section 0 of `docs/SKILL_CONVENTIONS.md`).
   - List exactly which skills changed: `git diff --name-only HEAD~1 -- dist/`, plus any rebuilt just now, plus any new personal skills from step 4.
   - For each one, either propose the repo's `SKILL.md` word for word, or have the user upload `dist/<skill>.zip`. Either way it must **replace** the old copy.
   - Never fix up an app copy by hand. If an app copy differs from the repo, the repo version is what gets installed. If the user had changes only in the app copy, bring those into the repo first, as a `<username>-` skill.

## End

Follow "4. End" in `docs/SKILL_CONVENTIONS.md`: feedback question, commit, and push (or remind them to push). On the zip route, if step 4 created or changed any personal skills, have the user run `/package-skills-for-zach` and email Zach the zip. Tell the user which release they're now on.
