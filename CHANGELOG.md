# Changelog

All notable changes to this repo's common skills and conventions. Format: [Keep a Changelog](https://keepachangelog.com). In org repos, one section per `vX.Y.Z` release cut by `/consolidate-workflow`; in the template, one per `template-vX.Y.Z`.

## [Unreleased]

### Changed
- Renamed `package-claude-skills-for-zach` to `package-skills-for-zach`. The Claude app refuses skill names containing "claude"; `scripts/build_dist.py` now rejects "claude" and "anthropic" in names.
- The repo is now explicitly the only place skills are created or changed. They are installed into the Claude app from the repo, word for word, and sent to Zach (`CLAUDE.md`, `docs/SKILL_CONVENTIONS.md` section 0, every skill, `ONBOARDING_PROMPT.md`).
- `package-skills-for-zach` sweeps for app-only skills and brings them into the repo before packaging.
- `ORG_CONTEXT.md` gains "How this repo is shared" (zip or github). The onboarding prompt reads it, and skips all GitHub steps for zip orgs and when the folder is already connected.
- `setup_user.py` rejects incomplete email addresses, sets `core.fileMode=false`, and finds the data folder through the connected parent folder in Cowork.
- `package_for_zach.py` writes next to the data folder by default (`../` isn't writable in Cowork). It gains `--no-local-config` for zips Zach sends to users.
- Bundled files are referenced by repo path (`skills/<name>/...`), because proposal-card installs carry only `SKILL.md`.

## [template-v0.1.0] - 2026-11-05

### Added
- `REPO_SPEC.md` spec_version 1: layout, naming (`<username>-<skill>`), manifest, local config, feedback, branches/tags, dist.
- Skills: `workflow-audit`, `sync-from-main`, `package-skills-for-zach`.
- Scripts: `setup_user.py`, `manifest.py`, `build_dist.py`, `feedback.py`, `local_config.py`, `sync_status.py`, `merge_manifest.py`, `package_for_zach.py`, `precommit_check.py`.
- Generic `ONBOARDING_PROMPT.md`; docs for skill conventions and Cowork/git.
