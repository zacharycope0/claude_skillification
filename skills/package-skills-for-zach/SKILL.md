---
name: package-skills-for-zach
description: Packages the user's whole skills repo (their skills, notes, feedback, local settings and commit history, but not their data) into one zip file they can email to Zach. This is how zip-route users send Zach the skills they have been building, and the fallback for anyone who can't push to GitHub. Use when the user says /package-skills-for-zach, "send my skills to Zach", "Zach asked for my work", "I can't get GitHub working", or "push isn't working", at the end of any zip-route session where skills were built or changed, or when git setup failed during onboarding.
---

# Package skills for Zach

This makes **one zip of the whole repo as the user has updated it**, including the git history. Zach then has every skill they built and can push their branch for them. It is the normal way to send work for orgs whose `ORG_CONTEXT.md` says **Sharing method: zip**, and the fallback for GitHub users whose push isn't working.

**Zach only receives what is in the repo folder.** Before packaging, make sure nothing useful exists only in the Claude app (step 2).

**First, follow "1. Start" in `docs/SKILL_CONVENTIONS.md`.**

## Steps

1. **Commit first if possible.** If `git status` shows changes, commit them to `user/<username>` with a clear message, so Zach sees them as proper history. If git doesn't work at all (for example, because of the lock-file problem in `docs/COWORK_AND_GIT.md`), skip this step. The script includes uncommitted files anyway.
2. **Sweep for skills that aren't in the repo.**
   1. Compare the skills available to you in the Claude app with `python3 scripts/manifest.py status`.
   2. Ignore built-in skills (document, spreadsheet, skill-creator and so on).
   3. For any skill the user or a past session made that has no `skills/<name>/` folder in the repo, tell the user, and offer to bring it in as `skills/<username>-<name>/`: register it, rebuild, and commit. The only exception is a skill they confirm is private (section 0 of `docs/SKILL_CONVENTIONS.md`).
   4. Also check that the app copies match the repo. If an app copy is newer, the repo copy wins only after you ask the user. Bring their changes into the repo first.
3. **Check that no data is in the repo folder.** User data should only be in the data folder. If you see spreadsheets, PDFs, or documents inside the repo folder, move them to the data folder (`python3 scripts/local_config.py data-dir`) before packaging, or ask the user to.
4. **Record the route** if it changed. If GitHub just failed for a GitHub user, set the route with `python3 scripts/local_config.py set git_route zip`. Add a short note to `CLAUDE.md` under "Users on the zip route": `<username>: zip route since YYYY-MM-DD (reason)`. Commit that if git works. Users already on the zip route skip this step.
5. **Build the zip:** `python3 scripts/package_for_zach.py`. Add `--out <folder>` to choose where it goes, which must be outside the repo folder. The script:
   - includes the skills, docs, manifest, feedback, workflow maps, `.git` history, and the local config (Zach uses it as context but never commits it);
   - skips other gitignored files;
   - writes the zip next to the data folder by default.
6. **Tell the user where the file is** and to email it to Zach, attached as-is. If it's too big to email (over about 20 MB), ask them to send it with a file-sharing link instead, and tell Zach.

## End

Follow "4. End" in `docs/SKILL_CONVENTIONS.md`: the feedback question, plus rebuild, reinstall and commit if step 2 brought any skills in. Let the user know:

- Zach will merge their work.
- New releases will come back to them from Zach, as a repo zip or a `.bundle` file for `/sync-from-main`.
- They should run this again whenever they've built or changed skills.
