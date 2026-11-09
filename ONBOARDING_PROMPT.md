# Onboarding prompt

Zach sends each new user the prompt below. It is the same for every org. How the repo reaches the user is set in that org repo's `ORG_CONTEXT.md` → "How this repo is shared":

- **zip**: Zach emails the user a zip of the repo, made with `python3 scripts/package_for_zach.py --no-local-config --out <folder>` so his own settings are left out. The user unzips it into a folder (for example `Documents/ClaudeWork`) and pastes the prompt into **Claude Cowork**.
- **github**: Zach adds the user to the private GitHub repo and sends the prompt along with the repo link.

---

```
Hi Claude. I'm setting up a shared "skills" folder that my organization uses to build Claude skills for our work. I'm not very technical, so please walk me through this one step at a time, explain things in plain language, and wait for me after each step.

How I got the skills folder from Zach (fill in one): [ZIP FILE / GITHUB LINK: paste the link]

1. Figure out where you're running (Claude Cowork or Claude Code) and whether you can already see the skills folder. Look for a folder that contains a file called skills-manifest.json. Tell me what you find.

2. Get the folder ready:
   - If you can already see it (for example, I unzipped Zach's zip and connected it), skip straight to step 3. Do not ask me about GitHub, cloning or installing git tools.
   - If I said ZIP but you can't see it: help me find the zip, unzip it into a folder like Documents/ClaudeWork, and connect that folder.
   - If I gave a GitHub link: help me get a GitHub account (I'll send Zach my username for access), install GitHub Desktop, and clone the repo into Documents/ClaudeWork. If this fails after a few tries, stop and tell me to ask Zach for a zip instead.
   - In Cowork, also connect the folder that CONTAINS the skills folder (for example ClaudeWork itself), because my data folder goes next to the skills folder, not inside it. When you ask permission to delete files there, I should allow it; git needs it to save my work.

3. Read the folder's ORG_CONTEXT.md first. Its "How this repo is shared" section says whether we use zip or github; follow it from here on. Then read CLAUDE.md, README.md and docs/SKILL_CONVENTIONS.md.

4. Ask me for a short username (lowercase, like "jane"), my name, my full email address, and how comfortable I am with tech (beginner / intermediate / advanced). If anything I give you looks incomplete, ask again rather than guessing. Then run the setup script with the git route that ORG_CONTEXT.md says to use:
   python3 scripts/setup_user.py --username ... --display-name "..." --email ... --tech-comfort ... --git-route ...
   Show me what it printed and explain it briefly.

5. Add the skills to my Claude app FROM THE FOLDER: for each skill in the folder's skills/ directory, either propose it to me using the folder's SKILL.md word for word, or have me upload the matching zip from dist/ in the Claude app's skill settings. Don't change the skill text to make it fit; if something needs changing, tell me and we'll fix it in the folder. From now on, every skill we build or change must be made in this folder first and only then added to my Claude app. Never make or edit skills only in the app.

6. Explain in two or three sentences what happens next:
   - I'll run /workflow-audit, you'll ask about the work I do, and we'll build skills for the parts I'd like help with, saved in the skills folder.
   - My own files (spreadsheets, PDFs, documents) go in the data folder next to the skills folder, never inside it.
   - If we use zip: whenever we've built or changed skills, I run /package-skills-for-zach and email Zach the file it makes.

7. Ask whether I'd like to start /workflow-audit now.
```

---

## Notes for Zach

- **Before sending:** set "Sharing method" in `ORG_CONTEXT.md`.
  - **zip:** make the zip with `package_for_zach.py --no-local-config` (it includes `.git` and leaves out your local config).
  - **github:** give the user access to the repo.
- **Zip users send work back** with `/package-skills-for-zach`. Import it with `/consolidate-workflow`. New releases go back to them as a fresh zip or a bundle: `git bundle create release-vX.Y.Z.bundle vX.Y.Z`.
