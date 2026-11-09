# REPO_SPEC

**spec_version: 1**

This is the machine-and-human contract for a `claude_skillification` repo: the template itself and every org repo made from it. Skills, scripts, and Zach's `/consolidate-workflow` skill all follow it. `/consolidate-workflow` reads this file and `skills-manifest.json` → `spec_version` at runtime, and stops if the version is newer than it understands.

**Changing anything below is a spec change.** Bump `spec_version` (here and in `scripts/skillify_common.py` → `SPEC_VERSION`) when a change would break an older reader, and add a `CHANGELOG.md` entry.

## Layout

```
REPO_SPEC.md              this file
CLAUDE.md                 operational instructions for Claude in this repo
README.md                 human overview
ONBOARDING_PROMPT.md      the generic setup prompt users paste into Claude
ORG_CONTEXT.md            org background/expectations, and how the repo is shared (zip | github)
WORKFLOW.md               org-level map of the whole workflow and how the common skills fit together
CHANGELOG.md              release history, one section per release tag
skills-manifest.json      origin + hash of every skill (see Manifest)
skills/<skill-name>/      one folder per skill
  SKILL.md                required
  scripts/                optional, skill-specific scripts
  references/             optional, templates and supporting docs
dist/<skill-name>.zip     built from skills/ by scripts/build_dist.py; committed
feedback/<skill-name>.md  feedback, challenges, upgrades logged by skills (kept OUT of skill folders)
workflows/<username>.md   each user's slice of the workflow: map + automation candidates
scripts/                  repo tooling (Python 3.10+, standard library only)
docs/                     conventions, git/Cowork help, template-development notes
.githooks/pre-commit      runs scripts/precommit_check.py
skillification.local.json per-user local config; gitignored, never committed
```

The manifest's `layout` block repeats the folder names (`skills_dir`, `dist_dir`, `feedback_dir`, `workflows_dir`). Readers outside this repo should take paths from there rather than hardcoding them.

## Skill names

- Only lowercase letters, numbers, and **single** hyphens: `^[a-z0-9]+(-[a-z0-9]+)*$`, at most 64 characters. No underscores, no `--`. Names must **not contain `claude` or `anthropic`**; the Claude app refuses to save them. This matches Claude's skill-name rules.
- The folder name must equal the `name:` in `SKILL.md` frontmatter.
- **Common skills** (on `main`) have no user prefix: `grant-tracker`.
- **Everything a user creates** carries their username as a prefix: `<username>-<skill-name>`.
  - A **fork** is a user's modified copy of a common skill: `jane-grant-tracker`.
  - A **personal** skill is a new skill, or a small wrapper that calls a common skill and adds one feature: `jane-weekly-report`.
- Usernames follow the same character rules. Because hyphens also appear inside skill names, **the manifest, not the name, is the authority on origin.** Never parse a name to work out its origin.
- **Skills are created and changed in the repo first, then installed into the Claude app from the repo** (a proposal card with the repo `SKILL.md` word for word, or `dist/<name>.zip`). App copies are never edited directly. See `docs/SKILL_CONVENTIONS.md` section 0.
- **Private skills** are the only skills not in the repo. They are rare and live only in the user's Claude app.
- Files a skill bundles are referenced by repo path (`skills/<name>/references/...`), because proposal-card installs carry only `SKILL.md`.

## SKILL.md

- Frontmatter starts on line 1 with `---`. `name:` is required. `description:` is required, non-empty, at most 1024 characters, and must say what the skill does and when to trigger it.
- Plain markdown. No backslash-escaped characters in frontmatter.
- Repo skills follow `docs/SKILL_CONVENTIONS.md`: a start check, an end-of-run feedback question, dist rebuild, and commit.

## Manifest (`skills-manifest.json`)

```json
{
  "spec_version": 1,
  "template_version": "template-v0.1.0",
  "layout": {"skills_dir": "skills", "dist_dir": "dist", "feedback_dir": "feedback", "workflows_dir": "workflows"},
  "skills": {
    "grant-tracker": {
      "origin": "common",
      "from_template": false,
      "base_hash": "sha256:…",
      "deviation_ack": null
    },
    "jane-grant-tracker": {
      "origin": "fork",
      "owner": "jane",
      "parent": "grant-tracker",
      "parent_base_hash": "sha256:…"
    },
    "jane-weekly-report": {
      "origin": "personal",
      "owner": "jane",
      "uses": ["grant-tracker"]
    }
  }
}
```

- `origin`: `common` | `fork` | `personal`.
- `base_hash` (common only): the hash of the skill folder as released on `main`. On `main`, `scripts/manifest.py rehash` keeps it equal to the current hash. On a user branch, a mismatch means the common skill was **edited in place**.
- `deviation_ack` (common only): `null` or `{"base_hash", "by", "date"}`. It suppresses the deviation warning only while `deviation_ack.base_hash == base_hash`. When main releases a new version of the skill, `base_hash` changes and the warning comes back automatically.
- `parent_base_hash` (fork only): the parent's `base_hash` at fork time. If the parent's `base_hash` later differs, main has updated the parent. Sync then suggests reviewing the fork. Forks never get deviation warnings.
- `uses` (optional): common skills this skill calls.
- `from_template` (common only): true for skills that came from the template (so template merges may update them).
- `template_version`: the template release this repo last merged.
- JSON is written with 2-space indent and sorted keys, to keep merges clean.

### Skill hash

`sha256:` + the SHA-256 over every file in the skill folder, sorted by path relative to the folder. Skip `__pycache__`, `*.pyc`, `*:Zone.Identifier`, and `.DS_Store`. For each file, feed `relpath (posix) + \0 + content + \0`. In text content (no NUL bytes), `\r\n` is normalized to `\n`. Implementation: `scripts/skillify_common.py` → `skill_hash()`.

## Local config (`skillification.local.json`)

Lives at the repo root and is gitignored. It is per user and is never committed. It **is** included in the zip that `/package-skills-for-zach` makes, so Zach's consolidation can use it as context, but consolidation never commits it.

| Key | Meaning |
|---|---|
| `username` | short stable name, skill-name rules; the skill prefix and the `user/<username>` branch |
| `display_name`, `email` | used for local git commits |
| `tech_comfort` | `beginner` \| `intermediate` \| `advanced`; skills adapt their explanations |
| `git_route` | `claude-code` (agent can push) \| `github-desktop` (agent commits, user pushes) \| `zip` (local commits, emails zip to Zach). Chosen from `ORG_CONTEXT.md` → "How this repo is shared" |
| `data_dir` | where the user's data lives, **outside** the repo; relative paths are relative to the repo root. Default `../<repo>-data`. In Cowork, where `../` of the repo mount isn't the real parent folder, the scripts fall back to `<connected parent folder>/<repo>-data`. Never store a `/sessions/...` path, because those change every Cowork session |
| `private_context` | free text Claude may use but must never write into committed files |
| `feedback_muted` | list of skill names whose end-of-run feedback question is muted |

Read and write it only through `scripts/local_config.py`, `scripts/setup_user.py`, and `scripts/feedback.py`.

## User data

User data never goes in the repo folder: not committed, not gitignored, not there at all. It lives in `data_dir`, by default `../<repo-folder>-data` next to the repo. Skills read inputs from and write outputs to `data_dir`.

The allowlist `.gitignore` and the pre-commit check are backstops:
- Only `*.md`, `*.py`, `skills-manifest.json`, `dist/*.zip`, `.gitignore`, `.gitattributes`, and `.githooks/pre-commit` are allowed anywhere.
- Inside `skills/<name>/`, `*.json`, `*.txt`, `*.yaml`, and `*.yml` are also allowed for small templates and schemas, but must be added with `git add -f`.
- Files over 1 MB are rejected.

## Feedback (`feedback/<skill-name>.md`)

`scripts/feedback.py log` appends entries of the form:

```
## 2026-11-05 · feedback · jane

<text>
```

The kinds are `feedback` (user said it), `challenge` (something hard or broken in the workflow), `upgrade` (Claude changed the skill), and `request` (asked for but not done, with the reason).

## Workflow maps (`workflows/<username>.md`)

Written by `/workflow-audit` on the user's branch, following `skills/workflow-audit/references/workflow_map_template.md`. `/consolidate-workflow` merges them into `WORKFLOW.md` on `main`.

## Branches and tags

- `main`: common skills. Only Zach pushes (GitHub branch protection).
- `user/<username>`: one per user, started from a release tag. Zach reads these directly; there are no PRs.
- Org release tags: `vMAJOR.MINOR.PATCH`, cut by `/consolidate-workflow`. Users sync to the latest `v*` tag, not to the tip of `main`.
- Template release tags: `template-vMAJOR.MINOR.PATCH` (prefixed, so they never collide with org tags when merged in through the `template` remote).
- Revert = go back to the previous tag. See `docs/COWORK_AND_GIT.md`.

## dist

`scripts/build_dist.py` validates every skill and writes `dist/<skill>.zip`, with the skill folder at the zip root. Zips are deterministic (fixed timestamps, sorted entries, LF text), so rebuilding unchanged skills doesn't create a git change. Rebuild after any skill change and after every sync, and commit the zips.

## Changelog

`CHANGELOG.md` follows [Keep a Changelog](https://keepachangelog.com): an `## [Unreleased]` section at the top, then one `## [vX.Y.Z] - YYYY-MM-DD` section per release, with `Added` / `Changed` / `Removed` / `Fixed` subsections. Each entry names the skill and, when it came from a user, the user.
