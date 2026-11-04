# CLAUDE.md

> This file is a living project reference. Update it as the skills, repo layout, or decisions change — don't let it go stale.

## What this is

`claude_skillification` is a **template repo** of Claude skills that help **non-technical users build their own Claude skills** for their own workflows. Zach (the owner) runs engagements with organizations, for example pro-bono work for a nonprofit that wants to automate its grant tracking and applications. For each engagement, the users at that org:

1. Get a short onboarding prompt from Zach to paste into Claude Cowork (or Claude Code), which gets the repo onto their machine and the skills into their Claude profile.
2. Run `/workflow-audit`. Claude interviews them about the part of the workflow they personally do and builds skills for it.
3. Keep using and improving those skills. Claude asks for feedback and logs it, and their changes are saved to their own branch.
4. Periodically run `/sync-from-main` to pull in the standardized common skills Zach consolidated from everyone's branches.

After a week or two, Zach runs `/consolidate-workflow` from his personal skills repo. It audits every user branch in one org repo, builds a standardized set of common skills on `main`, and writes simple documentation on how the skills fit together into the complete workflow.

The goal is for small, non-technical orgs to end up with their own software, automations, and data-science workflows, distilled from what their people actually do.

Status: **brainstormed, not built yet.** This repo currently contains only `LICENSE`.

## Repo topology (decided)

- **This repo is the template.** It is a starting point only.
- **One private GitHub repo per org/project.** Each is created as a **plain private repo with a `template` git remote** that points at this repo, so template releases can be merged in later. Org-specific context lives in that org repo.
- **Within an org repo:**
  - `main` holds the org's common skills. **Only Zach can push to `main`**, enforced with GitHub branch protection. Users can read it, which they need for syncing.
  - Each user has their own branch. All user branches start from the same release tag.
  - **Release tags** (e.g. `v0.3`) are cut by each `/consolidate-workflow` run. Users sync to tags, not to the tip of `main`.
- **Consolidation is never cross-org.** An org running several project repos might later want common skills shared between them. That is explicitly out of scope for now.
- Expected scale is 1-20 users per org, with fewer than 5 at first. Users have write access to the org repo (but not to `main`).

## Skills

### In this template (user-side)

- **`/workflow-audit`** (the core skill). Asks the user about a specific workflow, using `ORG_CONTEXT.md` and `WORKFLOW.md` if they exist. A single user may do only a small part of the overall workflow, so the agent works out *their* slice and explains what it could do for them. If they like how it helped, it turns that into a skill. A session produces three things, in order:
  1. A written workflow map: steps, inputs, outputs, tools, pain points.
  2. A prioritized list of automation candidates.
  3. The first one or two skills.
- **`/sync-from-main`**. Brings the latest release tag of `main` into the user's branch.
  - It adopts common skills **with as few changes as possible**.
  - If a user's personal skill has a feature that didn't make it into the common skills, the agent suggests a **small personal skill that adds only that feature and calls the common skill**. The goal is for every user to reference the same workflows wherever possible.
  - This is also where deviation warnings get resolved (see below).
  - After syncing, it **runs the dist build script** and, if the user accesses skills through the GUI, prompts them to re-upload the changed zips.
- **`/package-claude-skills-for-zach`**. The fallback when git or GitHub isn't working for a user. It zips the user's skills and docs into a file they can email to Zach, and notes in CLAUDE.md that the user is on the zip route. It must use Python `zipfile` (see the Cowork constraints).

### In Zach's personal repo (`~/Code_WSL/claude_code_skills`), NOT here

- **`/consolidate-workflow`**. Only Zach has access. For **one org repo** it:
  - Audits every user branch, including unprefixed new skills and `<user>_<skill>` forks. Skills that users are sharing with each other are strong candidates for promotion to main.
  - Builds standardized common skills on `main`.
  - Merges each user's partial workflow map into one org-level **`WORKFLOW.md`** on `main`. That file is the "how to use the combined skills together" documentation.
  - Updates the changelog and cuts a release tag.
  - Optionally offers to merge a newer template release first. Zach sometimes declines when the org's current setup is working well.
  - **It must not hardcode the template's format.** It reads `REPO_SPEC.md` from the org repo at runtime, checks `spec_version` in the manifest, and **stops if the spec version is newer than it understands.** That way it always follows the current `claude_skillification` format and can handle org repos on different template versions.

## Core conventions (decided)

- **Naming:**
  - Unprefixed skills are common skills, direct copies of `main`.
  - A user who wants to change a common skill should create `<username>_<skill-name>`. Plain new personal skills are also allowed.
  - Editing a common skill in place is allowed but discouraged. Wrapping it with a small personal skill is preferred.
  - (Possible conflict with Claude's skill-name character rules; see Open Questions.)
- **Skills manifest.** A manifest file records each skill's origin (common, fork, or personal), its parent skill, and the hash of the `main` version it is based on. A Python script compares each skill against that hash, so drift is detected deterministically. The agent then judges whether the drift is large.
- **Deviation warnings:**
  - If a common skill was edited in place and differs substantially from main, warn the user when they use it. Keep warning until they say they don't care.
  - That acknowledgment is recorded in the manifest, along with the main hash at that moment. **The warning comes back when main changes that skill.**
  - `<user>_<skill>` forks get **no** warnings.
- **Feedback:**
  - At the end of a run, a skill asks one short feedback question and appends the answer to that skill's `FEEDBACK.md`. Users can mute it per skill.
  - Users should always know they can ask for improvements whenever part of the workflow bothers them.
  - Claude **pushes back** when a request doesn't fit the workflow design.
  - Feedback, challenges, and upgrades are logged so `/consolidate-workflow` can use them.
- **Context files:**
  - `ORG_CONTEXT.md` on the org repo's `main` holds the org's expectations and background. Everyone in that org can read it.
  - A **gitignored local config** (exact filename TBD) holds per-user private context and the user's username.
- **Private skills.** When building a skill, Claude asks whether it is private. Private skills are never committed. Shared skills must not contain client-specific details; those go in the local config or `ORG_CONTEXT.md`.
- **User identity.** Defaults to the git username. If there is none (for example, a zip-only user), the agent asks for a short, stable name and saves it to the local config, and notes it in CLAUDE.md. It becomes the `<username>_` prefix.
- **What gets committed: only `.md` (skills, CLAUDE, README, docs) and scripts (usually `.py`).** User data such as CSVs, PDFs, and docs must never be committed. Use an **allowlist `.gitignore`**: ignore `*`, then un-ignore directories, `*.md`, `*.py`, the manifest, and `dist/*.zip`. A Python pre-commit check should also reject large files. (A threshold around 1 MB was suggested but not confirmed.)
- **`dist/*.zip` is committed on `main`.** This differs from `claude_code_skills`, which ignores `dist/`. GUI users get the zips by downloading the repo. Each release rebuilds `dist/` with a script. The agent is responsible for running the dist build script whenever skills change locally, and on every `/sync-from-main`.
- **Versioning and revert.** Each consolidation is a release tag, and a changelog keyed by tag records what changed. If users dislike a change, it should be easy to go back to the previous tag/hash, or have Claude amend the commit to restore what was lost.
- **Scripts over prose.** Always look for chances to move repeatable steps into scripts so workflows are reproducible once the data is standardized. Use Python unless there is a good reason not to.
- **Good practice throughout:** clear docs on how to use each skill, logs of changes, and conventional commits.

## Tech stack and constraints

- Skills follow the same layout as `claude_code_skills`: one folder per skill containing a `SKILL.md` whose frontmatter `name:` equals the folder name, with `scripts/` and `references/` subfolders as needed, plus a top-level `scripts/` for repo tooling. Reuse or adapt `../claude_code_skills/scripts/package_skills.py` for validation and zipping.
- The template carries a versioned **`REPO_SPEC.md`** (layout, manifest schema, naming rules, changelog format) for `/consolidate-workflow` to read.

### Cowork environment constraints (from a capability test Zach ran on 2026-11-04)

Skills must work for Cowork users, not just Claude Code users:

- **There are two separate machines.** One is a sandboxed Linux VM on the user's PC, where the user's chosen folder is FUSE-mounted at `$HOME/mnt/<folder>`. The other is an Anthropic cloud container. The cloud container cannot see the user's folder.
- **The mount blocks deletes by default.** That breaks anything that writes a temp file and renames it or deletes files: `git clone`, `git commit`, `git pull`, the `zip` CLI, and `rm`. Git also leaves stale `.lock` files that break later git commands, including the user's own. Skills must either do git work outside the mount or get delete permission once up front.
- **Use Python `zipfile`, never the `zip` CLI.**
- **No git identity on the device VM.** Commits need `-c user.name=... -c user.email=...` (or repo-local config).
- **No push credentials anywhere.** `gh` is missing on the device and unauthenticated in the cloud, and there is no credential helper. **The user must push from their own machine**, for example with GitHub Desktop, VS Code, or Git for Windows. The pattern is: the agent prepares the commit, and the user pushes.
- **Python is 3.10 on the device** and 3.13 in the cloud. Scripts must run on 3.10. Prefer the standard library. `venv` comes up without pip, so use `pip install --user`. Installed packages are probably lost between sessions.
- **Network access is allowlisted.** GitHub and PyPI work, but arbitrary sites do not.
- **Device command timeout is about 120-180 s per call**, and each call gets a fresh shell. Long chained scripts that time out produce no output at all. Keep steps short and print progress.
- **The agent cannot install skills into the user's account.** It can only propose a skill (a review card the user saves), or the user uploads a zip in Settings → Skills. Synced account skills appear in the cloud container as folders, so a skill must keep its bundled scripts and templates inside its own folder.

Implication: the earlier idea that "the agent handles all git silently" only holds for Claude Code users. Cowork users will need some manual steps (see Open Questions).

## Explicitly rejected approaches

- **One shared repo with a branch per client.** GitHub has no read permissions per branch, so clients could read each other's work. The decision is one repo per org.
- **GitHub "Use this template" repos.** They have no shared history, so template updates can't be merged in. The decision is a plain repo with a `template` remote.
- **Literal GitHub forks of the private template.** Fork access stays tied to the parent repo's permissions.
- **Cross-org consolidation.** The template is just a starting point, and each org develops its own skills.
- **Hardcoding the repo format in `/consolidate-workflow`.** It reads `REPO_SPEC.md` at runtime instead.
- **Relying on skill-name prefixes alone to detect divergence from main.** That was too fragile, so the manifest plus hash check was added.
- **One `/integrate-user-changes-to-main` skill doing both directions.** It was split into the user-side `/sync-from-main` and Zach-side `/consolidate-workflow`.
- **Attaching `dist/` zips to GitHub Releases.** They are committed on `main` instead, which is simpler for novices.
- **Asking for feedback after every run with no way to mute it.**

## Build plan

There is some real sequencing:

1. **`REPO_SPEC.md`, the manifest schema, and the allowlist `.gitignore` first.** Every skill and script depends on the layout and naming rules.
2. **Shared scripts:** dist build/validate, manifest hash and drift check, pre-commit size/allowlist check, and the Python zip used by the zip fallback. All must target Python 3.10 and the standard library.
3. **User skills:** `/workflow-audit` first (the core skill), then `/package-claude-skills-for-zach`, then `/sync-from-main`, which depends on the manifest and drift check.
4. **Onboarding prompt and README.** These need decisions on the Cowork git questions below.
5. **`/consolidate-workflow` in `~/Code_WSL/claude_code_skills`** comes last, because it is written against `REPO_SPEC.md`.

## Open questions

These have not been decided. Ask Zach rather than picking silently.

1. **The Cowork git workflow for novices.** Given the test results, what is the standard path?
   - My recommendation, not confirmed: install GitHub Desktop and clone into a normal folder, approve Cowork's delete permission once so the agent can commit in the mounted folder, and push with GitHub Desktop.
   - The alternative is that the agent works in a non-mounted clone and copies files across, but that loses `.git`.
2. **Skill name characters.** Claude's skill spec may restrict names to lowercase letters, numbers, and hyphens, which would make `<user>_<skill>` invalid for GUI upload. (`claude_code_skills/build_context` uses an underscore, so this needs testing.) If underscores are rejected, use another separator such as `<user>--<skill>`.
3. **Branch naming**, e.g. `user/<username>`. Do users ever open PRs, or does `/consolidate-workflow` just read branches directly? (Reading directly is inferred from the conversation, not confirmed.)
4. **Where private skills live locally**: for example, a gitignored `private/` folder. Do they get zipped into a local, uncommitted `dist`?
5. **What `/package-claude-skills-for-zach` includes.** Presumably the user's non-private skills, `FEEDBACK.md` files, the manifest, and the workflow map, but never data or the local config. How does Zach ingest an emailed zip into the org repo (commit it to a branch for that user)?
6. **File names and format** for the local config, the manifest (JSON or YAML), the changelog, and where per-user workflow maps live on branches.
7. **How `/workflow-audit` builds skills.** Use the built-in `skill-creator` skill, or a template inside this repo?
8. **The onboarding prompt.** Is there one generic prompt with org-specific values filled in, or one per org repo? Where does it live (`ONBOARDING.md`?), and does it cover Claude Code users and Cowork users separately?
9. **CLAUDE.md in org repos.** Org repos inherit this template's CLAUDE.md, but this file currently describes *building the template*. Before the first org repo is created, decide on a split. One option: an operational CLAUDE.md that org repos inherit, with template-development notes moved to something like `docs/TEMPLATE_DEVELOPMENT.md`.
10. **License.** The template is MIT-licensed. Should private client org repos keep it, or drop or replace it?
11. **The pre-commit large-file threshold.** About 1 MB was suggested but not confirmed.

## Files and resources

- `LICENSE`: MIT, © 2026 Zachary Cope. See Open Question 10.
- `../claude_code_skills/` is Zach's personal skills repo and the **reference for layout and conventions**. Its `scripts/package_skills.py` validates frontmatter and builds `dist/<skill>.zip`, so reuse or adapt it. `/consolidate-workflow` gets added there.
