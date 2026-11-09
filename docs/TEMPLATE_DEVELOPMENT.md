# Template development

> These are Zach's notes for developing the `claude_skillification` template itself and creating org repos from it. It is a living document: update it as decisions change. Day-to-day instructions for Claude working in an org repo are in the root `CLAUDE.md`. The formats are in `REPO_SPEC.md`.

## What this is and why

`claude_skillification` is a **template repo** of Claude skills that help **non-technical users build their own Claude skills** for their own workflows. Zach runs engagements with organizations, for example pro-bono work for a nonprofit that wants to automate its grant tracking and applications. Users at the org go through four steps:

1. They paste the generic `ONBOARDING_PROMPT.md` into Claude Cowork or Claude Code.
2. They run `/workflow-audit`, which maps their slice of the workflow and builds skills for it.
3. They keep improving those skills, with feedback logged as they go.
4. They run `/sync-from-main` to pick up releases.

Every week or two, Zach runs `/consolidate-workflow` from `~/Code_WSL/claude_code_skills`. It audits every `user/*` branch in one org repo, standardizes the common skills on `main`, writes `WORKFLOW.md`, and cuts a release tag.

The goal is for small, non-technical orgs to end up with their own software, automations, and data-science workflows, distilled from what their people actually do.

## Topology

- **This repo is the template**, and only a starting point. Template releases are tagged `template-vX.Y.Z`.
- **There is one private GitHub repo per org or project.** Each is a plain private repo whose `template` remote points here, so template releases can be merged in later.
- **Within an org repo:**
  - `main` holds the common skills, and only Zach can push to it (branch protection).
  - Each user works on their own `user/<username>` branch, started from a release tag.
  - Each `/consolidate-workflow` run cuts an org release, tagged `vX.Y.Z`.
- **Consolidation never crosses orgs.** One org with several project repos sharing skills is out of scope for now.
- The expected scale is 1-20 users per org, with fewer than 5 at first. Users have write access to the repo, but not to `main`.

## Design decisions

- **Naming.** Common skills have no prefix. Everything a user creates is `<username>-<skill>`: a fork of a common skill, or a personal skill (new, or a small wrapper that calls a common skill). Names use only lowercase letters, numbers and single hyphens. The manifest, not the name, records where a skill came from.
- **Wrapping over forking over editing in place.** Personal features should be small skills that call the common skill, so everyone references the same workflows. Editing a common skill in place is allowed but triggers deviation warnings.
- **Deviation warnings.** These are driven by hashes in the manifest. A user's acknowledgment (`ack`) is tied to main's `base_hash`, so the warning comes back when main releases a new version of that skill. Forks get no warnings.
- **Feedback.** Each run ends with one short question, written to `feedback/<skill>.md`. The file sits outside the skill folder so logging feedback doesn't change the skill's hash. Users can mute the question. Claude pushes back on requests that don't fit the workflow design.
- **Context.**
  - `ORG_CONTEXT.md` is shared within the org.
  - `skillification.local.json` (gitignored) holds a single user's private context, username, tech comfort and git route.
- **Private skills** live only in the user's Claude app, never in the repo folder.
- **Repo skills need the repo folder connected,** because they update it. Each checks for the folder at startup.
- **User data never lives in the repo folder.** It goes in `data_dir`, by default `../<repo>-data`. The allowlist `.gitignore` and the pre-commit check (allowed file types, 1 MB limit, never the local config) are backstops.
- **`dist/*.zip` is committed.** Unlike `claude_code_skills`, the zips are committed so GUI users can download them with the repo. They are deterministic, so unchanged skills produce no diff.
- **Sharing method per org** (`ORG_CONTEXT.md` → "How this repo is shared"): `zip` or `github`. For non-technical orgs Zach often uses **zip**. He emails each user a repo zip (`package_for_zach.py --no-local-config`), Claude commits locally, and the user emails work back with `/package-skills-for-zach`. On the zip route, Claude never brings up GitHub or cloning. `/consolidate-workflow` imports user zips as `user/<username>` branches, reads the local config for context, and never commits it.
- **The repo is where skills are made; the Claude app only holds copies** (decided 2026-11-09 after the first Cowork onboarding test). Cowork can install skills itself (proposal cards). Without explicit rules it would build and manage skills in the app, where Zach never sees them. Every skill is therefore created and changed in `skills/<username>-<name>/` first, installed from the repo word for word, and sent to Zach. The rule is stated in the root `CLAUDE.md` (which Cowork loads), section 0 of `docs/SKILL_CONVENTIONS.md`, `ONBOARDING_PROMPT.md`, and each skill.
- **Releases and revert.** Users sync to release tags, not the tip of `main`. To revert, go back to the previous tag, or fix forward with a new release.
- **Prefer scripts to prose,** in Python 3.10 with the standard library only, for every repeatable step.
- **No LICENSE file**, deliberately, so private client repos don't inherit an open-source license.

### Cowork constraints

These come from a capability test on 2026-11-04 and are summarized in `docs/COWORK_AND_GIT.md`:

- Cowork has two separate environments: a VM, which can see the folder the user mounted, and the cloud, which can't.
- The mount blocks deletes, which breaks git and the `zip` CLI until the user grants permission.
- Cowork has no push credentials and no git identity.
- The VM runs Python 3.10, with no pip in venvs.
- Network access is allowlisted.
- Each command gets roughly a 2-minute limit.
- The agent can't install skills into the user's account.

The standard git path is: the user clones with GitHub Desktop, grants Cowork delete permission, the agent commits, and the user pushes. For users who aren't tech-savvy, the fallback is local commits plus a zip emailed to Zach.

## Explicitly rejected approaches

- **One shared repo with a branch per client.** GitHub has no per-branch read permissions, so clients could see each other's work.
- **GitHub "Use this template" repos.** They share no history, so template updates can't be merged in.
- **Literal GitHub forks of the private template.** A fork's access stays tied to the parent repo.
- **Cross-org consolidation.**
- **Hardcoding the repo format in `/consolidate-workflow`.** It reads `REPO_SPEC.md` and the manifest's `spec_version` and `layout` at runtime instead.
- **Relying on name prefixes alone to detect drift.** The manifest and hashes do this instead.
- **One `/integrate-user-changes-to-main` skill for both directions.** It was split into `/sync-from-main`, run by the user, and `/consolidate-workflow`, run by Zach.
- **Attaching `dist/` zips to GitHub Releases.** They are committed instead.
- **Asking for feedback after every run with no mute.**
- **Underscores, `--`, or the words "claude"/"anthropic" in skill names.** The Claude app refuses them. `package-claude-skills-for-zach` was renamed `package-skills-for-zach` for this reason.
- **Managing skills directly in the Claude app.** Skills made or edited only there never reach the repo or Zach.
- **Hand-editing a conflicted manifest.** `scripts/merge_manifest.py` resolves conflicts deterministically.

## Working on the template

- **After changing any skill:**
  1. `python3 scripts/build_dist.py`
  2. `python3 scripts/manifest.py rehash`. The template's `main` is like an org `main`: base hashes must equal the current hashes.
  3. `python3 scripts/build_dist.py --check`, which must pass before committing.
- **Spec changes:** update `REPO_SPEC.md`. If old readers would break, also bump `SPEC_VERSION` in `scripts/skillify_common.py`, `spec_version` in `REPO_SPEC.md` and the manifest, and `SUPPORTED_SPEC_VERSIONS` in `~/Code_WSL/claude_code_skills/consolidate-workflow/scripts/audit_branches.py`. Add a `CHANGELOG.md` entry.
- **Testing:** the scripts have no unit tests yet. Run an end-to-end check in a scratch copy:
  1. `git init` and tag `v0.1.0`.
  2. Run `setup_user.py`, then add a personal skill.
  3. Edit a common skill in place, then run `check` and `ack`.
  4. Release `v0.2.0` from `main`, then run `sync_status.py`.
  5. `git merge`, `merge_manifest.py`, then `check` again: the warning should come back.
  6. Run `package_for_zach.py`.
  7. Confirm the pre-commit check blocks a `.csv` and a file over 1 MB.
- **Releasing the template:**
  1. Move `[Unreleased]` in `CHANGELOG.md` to `[template-vX.Y.Z] - date`.
  2. Set `template_version` in the manifest.
  3. Commit, then `git tag template-vX.Y.Z`, then `git push origin main --tags`.

## Creating an org repo

1. Create an **empty private** repo on GitHub, e.g. `<org>-skills`.
2. Set up the clone and remotes:
   ```bash
   git clone https://github.com/zacharycope0/claude_skillification.git <org>-skills
   cd <org>-skills
   git remote rename origin template
   git remote add origin https://github.com/<owner>/<org>-skills.git
   git config core.hooksPath .githooks
   ```
3. Tidy the template's history and context:
   - Fill in `ORG_CONTEXT.md`, the org's background and expectations.
   - Delete template-only tags with `git tag -l 'template-v*' | xargs git tag -d`. They come back on the next fetch from `template`, which is fine because they are prefixed.
4. Reset `CHANGELOG.md` to an org changelog. Keep `[Unreleased]` and add `## [v0.1.0] - date` with "Initial skills from template-vX.Y.Z".
5. Commit, then `git tag v0.1.0`, then `git push -u origin main --tags`.
6. On GitHub:
   - Protect `main` (Settings → Branches → add a rule: restrict pushes to Zach, no force pushes).
   - Invite users as collaborators with write access.
7. Set **Sharing method** in `ORG_CONTEXT.md`.
8. Send each user `ONBOARDING_PROMPT.md`:
   - **github:** send the repo link along with it.
   - **zip:** send a repo zip made with `python3 scripts/package_for_zach.py --no-local-config --out <folder>`. It includes `.git` (so commits work) and leaves out your local config.

## Files and resources

- `../claude_code_skills/` is Zach's personal skills repo, where `/consolidate-workflow` lives. Its `scripts/package_skills.py` was the starting point for `scripts/build_dist.py`.
