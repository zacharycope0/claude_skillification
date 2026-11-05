---
name: package-claude-skills-for-zach
description: Packages the user's whole skills repo (their skills, notes, feedback, local settings and commit history, but not their data) into one zip file they can email to Zach, for users who can't push to GitHub. Use when the user says /package-claude-skills-for-zach, "send my skills to Zach", "Zach asked for my work", "I can't get GitHub working", or "push isn't working", or when git setup failed during onboarding.
---

# Package skills for Zach

This is for users who can't push to GitHub, whether because GitHub Desktop isn't set up, a push keeps failing, or they're on the zip route. It makes **one zip of the whole repo as they've updated it**, including the git history, so Zach can push their branch for them.

**First, follow "1. Start" in `docs/SKILL_CONVENTIONS.md`.**

## Steps

1. **Commit first if possible.** If `git status` shows changes, commit them to `user/<username>` with a clear message, so Zach sees them as proper history. If git doesn't work at all (for example, because of the lock-file problem in `docs/COWORK_AND_GIT.md`), skip this step. The script includes uncommitted files anyway.
2. **Check that no data is in the repo folder.** User data should only be in the data folder. If you see spreadsheets, PDFs, or documents inside the repo folder, move them to the data folder (`python3 scripts/local_config.py data-dir`) before packaging, or ask the user to.
3. **Record the route.** If this is the first time, or GitHub just failed, set the route with `python3 scripts/local_config.py set git_route zip`. Add a short note to `CLAUDE.md` under "Users on the zip route": `<username>: zip route since YYYY-MM-DD (reason)`. Commit that if git works.
4. **Build the zip:** `python3 scripts/package_for_zach.py`. Add `--out <folder>` to choose where it goes, which must be outside the repo folder. The script:
   - includes the skills, docs, manifest, feedback, workflow maps, `.git` history, and the local config (Zach uses it as context but never commits it);
   - skips other gitignored files;
   - writes the zip next to the repo folder by default.
5. **Tell the user where the file is** and to email it to Zach, attached as-is. If it's too big to email (over about 20 MB), ask them to send it with a file-sharing link instead, and tell Zach.

## End

Follow "4. End" in `docs/SKILL_CONVENTIONS.md` (the feedback question; there's nothing to rebuild). Let the user know that Zach will push their work and that new releases will come back to them from Zach, as a repo zip or a `.bundle` file for `/sync-from-main`.
