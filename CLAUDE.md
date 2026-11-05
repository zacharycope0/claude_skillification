# CLAUDE.md

> This file is a living project reference. Update it as the skills, repo layout, or decisions change — don't let it go stale.

## What this repo is

This is an organization's **shared Claude skills repo**, created from Zach's `claude_skillification` template. The people using it are mostly **not technical**. Each of them uses Claude (Cowork or Claude Code) to turn the part of the org's workflow they personally do into Claude skills. Every week or two, Zach consolidates the best of everyone's work into standard **common skills** on `main` and releases them as a tag (`v0.2.0`, ...).

Who does what:

- **Users** work on their own branch, `user/<username>`. They never touch `main`. Their skills are named `<username>-<skill>`.
- **Zach** owns `main`, cuts releases, and runs `/consolidate-workflow` from his own repo. There are no pull requests; he reads `user/*` branches directly.

The template's design rationale is in `docs/TEMPLATE_DEVELOPMENT.md`. Read it only when changing how the template works.

## Read first

- `REPO_SPEC.md`: layout, naming, manifest, local config, branches and tags. **The contract. Follow it.**
- `docs/SKILL_CONVENTIONS.md`: the start, during, and end steps **every** repo skill follows, and how to handle a request to change a skill.
- `docs/COWORK_AND_GIT.md`: Cowork limits, who pushes, lock-file fixes, and how to go back to an earlier version.
- `ORG_CONTEXT.md` (org background) and `WORKFLOW.md` (the org-wide workflow and which skill does what).

## Skills here

| Skill | Use it to |
|---|---|
| `workflow-audit` | Map the user's slice of the workflow, prioritize what to automate, do one task, and turn it into a skill |
| `sync-from-main` | Bring in the latest release, keeping common skills standard and personal changes as small wrappers |
| `package-claude-skills-for-zach` | Zip the whole repo, including history, to email to Zach when the user can't push |
| (org common skills) | See `WORKFLOW.md` and `python3 scripts/manifest.py status` |

## Rules that always apply

- **Never commit to `main`** unless you are Zach running `/consolidate-workflow`. Commit to `user/<username>`.
- **User data never goes in the repo folder.** It belongs in the data folder (`python3 scripts/local_config.py data-dir`). Only `.md`, `.py`, the manifest, and `dist/*.zip` get committed, and nothing over 1 MB.
- **Never commit `skillification.local.json`**, and never copy its `private_context` into committed files. Shared skills hold no client-specific details.
- **Ask whether a new skill is private.** Private skills go only in the user's Claude app, never the repo.
- **Prefer a small `<username>-` wrapper skill over editing a common skill.** See section 3 of `docs/SKILL_CONVENTIONS.md`.
- **Manage the manifest with the scripts, not by hand.** Use `scripts/manifest.py`, and `scripts/merge_manifest.py` for merge conflicts.
- **After any skill change:** run `python3 scripts/build_dist.py`, then commit. If the user uses the Claude app, tell them which `dist/*.zip` to re-upload.
- **Prefer scripts.** Turn every repeatable step into a Python 3.10 standard-library script inside the skill's `scripts/` folder.
- **Cowork:**
  - Use Python `zipfile`, never the `zip` CLI.
  - Keep commands short and print progress.
  - The user grants delete permission once for git to work.
  - Cowork can't push: GitHub Desktop users push themselves, and zip-route users email the package.
- **Match explanations to the user's `tech_comfort`.** A beginner gets plain language and no git vocabulary.

## Scripts (`scripts/`)

| Script | Purpose |
|---|---|
| `setup_user.py` | First-time setup: local config, data folder, git identity, hook, `user/<username>` branch |
| `local_config.py` | Show, get, or set local config values; print the data folder path |
| `manifest.py` | `status`, `check` (deviation warnings), `register`, `ack`, `unregister`, `rehash` (main only) |
| `build_dist.py` | Validate skills and build deterministic `dist/<skill>.zip`; `--check` to verify |
| `feedback.py` | `should-ask`, `log`, `mute`, `unmute` |
| `sync_status.py` | What a sync would bring in (`--fetch`, `--from-bundle`) |
| `merge_manifest.py` | Resolve a conflicted manifest during a sync merge |
| `package_for_zach.py` | Zip the full repo for emailing to Zach |
| `precommit_check.py` | Pre-commit backstop, run by `.githooks/pre-commit` |

## Users on the zip route

<!-- /package-claude-skills-for-zach adds a line here: `<username>: zip route since YYYY-MM-DD (reason)` -->
