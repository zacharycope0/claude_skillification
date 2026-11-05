# Skill conventions

Every skill in `skills/` follows these steps. Skills link here instead of repeating them, so read this file at the start of any repo skill. Formats are defined in `REPO_SPEC.md`.

Commands below say `python3`. On a Windows machine running Claude Code natively, use `python` or `py`. All scripts run from the repo root.

## 1. Start: find the repo and check in

1. **Find the repo folder.** Repo skills only work with the repo folder available, because they update it.
   - In Claude Code it is normally the current directory.
   - In Cowork, look under the connected folders: `find "$HOME/mnt" -maxdepth 4 -name skills-manifest.json 2>/dev/null`.
   - If you can't find it, stop. Tell the user to connect the folder that contains the repo (see `ONBOARDING_PROMPT.md`), then try again. Don't run the skill from memory without the repo.
   - Private skills are exempt; they live only in the Claude app.
2. **Load the user.** `python3 scripts/local_config.py show`. If there's no config, run the setup from `ONBOARDING_PROMPT.md` first. Adapt how you explain things to `tech_comfort`: a `beginner` gets plain language and no git vocabulary, while an `advanced` user can see the commands.
3. **Check for deviation.** `python3 scripts/manifest.py check <this-skill>`. If it prints `WARN`, tell the user in one or two plain sentences before continuing. If they say they don't care and don't want to be warned again, run `python3 scripts/manifest.py ack <this-skill>`. The warning comes back by itself when main releases a new version of the skill.
4. **Read context** where relevant: `ORG_CONTEXT.md`, `WORKFLOW.md`, the user's `workflows/<username>.md`, and `private_context` from the local config. Treat `private_context` as information you may use, but never copy it into committed files.

## 2. During: data and privacy

- **User data lives in the data folder** (`python3 scripts/local_config.py data-dir`), never in the repo folder. Read inputs from there and write outputs there. If the user drops a data file into the repo folder, move it to the data folder, or ask them to.
- **Shared skills hold no client-specific details**: no names of people, grants, funders, or donors, and no account numbers. Put those in `ORG_CONTEXT.md` (org-wide and shareable within the org) or in `private_context` (one user only), and have the skill read them at runtime.
- **Use scripts for repeatable steps.** Whenever a step could run the same way every time once the data is standardized (parsing, reformatting, checking, filling templates), write or extend a Python script in `skills/<skill>/scripts/`. Use the standard library and Python 3.10. If a package is truly needed, install it with `pip install --user` and say so in the skill.
- **Cowork limits.** Use Python `zipfile`, not the `zip` CLI. Keep each command short (under about 2 minutes) and print progress. Don't rely on files in the VM home folder surviving the session. Details are in `docs/COWORK_AND_GIT.md`.

## 3. When the user asks for a change to a skill

Users can always ask for improvements. Make that clear whenever part of the workflow bothers them. Then:

1. **Check that it fits.** If the request works against the workflow design (it would break other users' steps, duplicate an existing common skill, or put private data in a shared file), say so plainly. Suggest an alternative, and log it with `feedback.py log <skill> --kind request` if you don't do it.
2. **Prefer the smallest footprint**, in this order:
   1. **A personal wrapper skill** named `<username>-<name>`. It calls the common skill and adds only the user's feature. Register it with `python3 scripts/manifest.py register <username>-<name> --origin personal --uses <common-skill>`. This is preferred, because everyone keeps using the same common workflow.
   2. **A fork** named `<username>-<common-skill>`, used when the change is too deep to wrap: `register ... --origin fork --parent <common-skill>`. Forks get no deviation warnings.
   3. **Editing the common skill in place.** Allowed, but discouraged. It will trigger deviation warnings until the user acknowledges them.
3. Ask whether a new skill is **private**. If it is, don't put it in the repo. Give the user the skill as a zip or a proposal card for their Claude app, and stop there.
4. Log what you changed: `python3 scripts/feedback.py log <skill> --kind upgrade --text "..."`.

## 4. End: feedback, rebuild, commit

1. **Feedback question.** If `python3 scripts/feedback.py should-ask <skill>` prints `ASK`, ask one short question, for example: "Anything about this that was slow, confusing, or that you'd like done differently? You can also say 'stop asking'."
   - Log the answer with `feedback.py log <skill> --kind feedback`.
   - Log workflow problems you noticed with `--kind challenge`.
   - If the user says stop asking, run `feedback.py mute <skill>` and remind them they can still ask for changes anytime.
2. **Rebuild the dist zips** if any skill changed: `python3 scripts/build_dist.py`. Fix any `FAIL` lines. If a zip changed and the user uses skills through the Claude app (GUI), tell them which `dist/<skill>.zip` files to re-upload. They should replace the old copy, not add a second one.
3. **Commit** to the user's `user/<username>` branch, never to `main`. Write a short message that says what changed and why. Follow the route in `git_route`:
   - `claude-code`: commit and push.
   - `github-desktop`: commit, then tell the user to press **Push origin** in GitHub Desktop.
   - `zip`: commit locally. Every so often, or when Zach asks, run `/package-claude-skills-for-zach`.

   If a commit fails with `Operation not permitted` or a `.lock` error, see `docs/COWORK_AND_GIT.md`.
