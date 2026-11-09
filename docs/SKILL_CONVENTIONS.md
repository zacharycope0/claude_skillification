# Skill conventions

Every skill in `skills/` follows these steps. Skills link here instead of repeating them, so read this file at the start of any repo skill. Formats are defined in `REPO_SPEC.md`.

Commands below say `python3`. On a Windows machine running Claude Code natively, use `python` or `py`. All scripts run from the repo root.

## 0. The repo is the only place skills are made. The Claude app only holds copies.

This is the most important rule in this repo. Zach only sees skills that are in the repo: he collects them with `/package-skills-for-zach` or from the user's branch. **A skill or workflow that exists only in the Claude app (the GUI) is lost to the team.**

- **Create every new skill in the repo first**, as `skills/<username>-<name>/SKILL.md` (plus `scripts/` and `references/` there), and register it in the manifest. This includes skills made with `skill-creator`: tell it to write into that folder. Do **not** let it save the skill straight to the Claude app.
- **Make every change to a skill in the repo first**, then reinstall the app copy from the repo. Never edit a skill in the Claude app, never "improve" an app copy, and never keep an app-only version.
- **Install into the Claude app only from the repo**, after `python3 scripts/build_dist.py` has passed. Use one of these two methods:
  - **A proposal card**, if this environment can propose skills. The card's text must be the repo's `SKILL.md` **exactly, word for word**. If the card would need different text (a path, a name), fix the repo's `SKILL.md` instead, rebuild, and propose that.
  - **Upload `dist/<name>.zip`** in the Claude app's skills settings, replacing the old copy.
- **Don't build workflows outside a skill.** If you and the user work out a useful, repeatable way of doing something, even mid-conversation and even if it isn't the task you came for, capture it in the repo: a new or updated skill, a script, or at least an entry in `workflows/<username>.md` and `feedback.py log --kind upgrade`. Don't leave it only in the chat or in an app-only skill.
- **Never manage the user's app skills on your own.** Don't create, rename, merge, delete or reorganize skills in the Claude app except to install or replace a repo skill, as above. If you find an app-only skill that isn't in the repo, tell the user. Offer to bring it into the repo as `skills/<username>-<name>/` (unless it is private, see below).
- **Get the skills to Zach.** On the `zip` route, every new or changed skill must reach Zach. After building or changing a skill, remind the user to run `/package-skills-for-zach` and email Zach the zip. Ideally do it at the end of the session, or at least once a week while they are building. On the GitHub routes, commit (and push, or ask the user to push).
- **Private skills are the only exception**, and they should be rare. Before making a skill private, try to keep it in the repo by moving the sensitive details out: put them in `private_context` (`scripts/local_config.py set private_context ...`) or in files in the data folder, and have the skill read them at runtime. Only a skill that is still private after that stays app-only. Even then, add a line to `workflows/<username>.md` saying a private skill covers that step (in general terms, no private details), so the team map has no hidden gaps.

## 1. Start: find the repo and check in

1. **Find the repo folder.** Repo skills only work with the repo folder available, because they update it.
   - In Claude Code it is normally the current directory.
   - In Cowork, look under the connected folders: `find "$HOME/mnt" -maxdepth 4 -name skills-manifest.json 2>/dev/null`.
   - If you can't find it, stop. Tell the user to connect the folder that contains the repo (see `ONBOARDING_PROMPT.md`), then try again. Don't run the skill from memory without the repo.
   - Private skills are exempt.
   - **Files a skill bundles** (`references/`, `scripts/`) are always referenced by their repo path, `skills/<name>/...`. Proposal-card copies don't carry these files, so never point at them with a path relative to the installed skill.
2. **Load the user.** `python3 scripts/local_config.py show`. If there's no config, run the setup from `ONBOARDING_PROMPT.md` first. Adapt how you explain things to `tech_comfort`: a `beginner` gets plain language and no git vocabulary, while an `advanced` user can see the commands.
3. **Check for deviation.** `python3 scripts/manifest.py check <this-skill>`. If it prints `WARN`, tell the user in one or two plain sentences before continuing. If they say they don't care and don't want to be warned again, run `python3 scripts/manifest.py ack <this-skill>`. The warning comes back by itself when main releases a new version of the skill.
4. **Read context** where relevant: `ORG_CONTEXT.md` (including how the repo is shared), `WORKFLOW.md`, the user's `workflows/<username>.md`, and `private_context` from the local config. Treat `private_context` as information you may use, but never copy it into committed files.

## 2. During: data and privacy

- **User data lives in the data folder** (`python3 scripts/local_config.py data-dir`), never in the repo folder. Read inputs from there and write outputs there. If the user drops a data file into the repo folder, move it to the data folder, or ask them to.
- **Shared skills hold no client-specific details**: no names of people, grants, funders, or donors, and no account numbers. Put those in `ORG_CONTEXT.md` (org-wide and shareable within the org) or in `private_context` (one user only), and have the skill read them at runtime.
- **Use scripts for repeatable steps.** Whenever a step could run the same way every time once the data is standardized (parsing, reformatting, checking, filling templates), write or extend a Python script in `skills/<skill>/scripts/`. Use the standard library and Python 3.10. If a package is truly needed, install it with `pip install --user` and say so in the skill.
- **Skill names** contain only lowercase letters, numbers and single hyphens, and never the words "claude" or "anthropic", which the Claude app won't save.
- **Cowork limits.** Use Python `zipfile`, not the `zip` CLI. Keep each command short (under about 2 minutes) and print progress. Don't rely on files in the VM home folder surviving the session. Details are in `docs/COWORK_AND_GIT.md`.

## 3. When the user asks for a change to a skill

Users can always ask for improvements. Make that clear whenever part of the workflow bothers them. Then:

1. **Check that it fits.** If the request works against the workflow design (it would break other users' steps, duplicate an existing common skill, or put private data in a shared file), say so plainly. Suggest an alternative, and log it with `feedback.py log <skill> --kind request` if you don't do it.
2. **Make the change in the repo** (section 0), choosing the smallest footprint, in this order:
   1. **A personal wrapper skill** named `<username>-<name>`. It calls the common skill and adds only the user's feature. Register it with `python3 scripts/manifest.py register <username>-<name> --origin personal --uses <common-skill>`. This is preferred, because everyone keeps using the same common workflow.
   2. **A fork** named `<username>-<common-skill>`, used when the change is too deep to wrap: `register ... --origin fork --parent <common-skill>`. Forks get no deviation warnings.
   3. **Editing the common skill in place.** Allowed, but discouraged. It will trigger deviation warnings until the user acknowledges them.
3. **Private?** Only if the user says so, and only after trying the "move the sensitive details out" step in section 0.
4. Log what you changed: `python3 scripts/feedback.py log <skill> --kind upgrade --text "..."`.

## 4. End: feedback, rebuild, reinstall, commit, send

1. **Feedback question.** If `python3 scripts/feedback.py should-ask <skill>` prints `ASK`, ask one short question, for example: "Anything about this that was slow, confusing, or that you'd like done differently? You can also say 'stop asking'."
   - Log the answer with `feedback.py log <skill> --kind feedback`.
   - Log workflow problems you noticed with `--kind challenge`.
   - If the user says stop asking, run `feedback.py mute <skill>` and remind them they can still ask for changes anytime.
2. **Rebuild** if any skill changed: `python3 scripts/build_dist.py`. Fix any `FAIL` lines.
3. **Reinstall in the Claude app** every new or changed skill, **from the repo** (section 0): propose the repo `SKILL.md` word for word, or have the user upload `dist/<name>.zip` to replace the old copy.
4. **Commit** to the user's `user/<username>` branch, never to `main`. Write a short message that says what changed and why. Follow the route in `git_route`:
   - `claude-code`: commit and push.
   - `github-desktop`: commit, then tell the user to press **Push origin** in GitHub Desktop.
   - `zip`: commit locally, then remind the user to run `/package-skills-for-zach` and email Zach the zip. Do this at least at the end of any session in which a skill was built or changed.

   If a commit fails with `Operation not permitted` or a `.lock` error, see `docs/COWORK_AND_GIT.md`.
