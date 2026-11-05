# Onboarding prompt

Zach sends each new user the prompt below, along with the link to their org's repo. The user pastes it into **Claude Cowork** (or Claude Code, if they use that), replacing the bracketed line with the link. The prompt is the same for every org; anything org-specific lives in that org repo's `ORG_CONTEXT.md`.

---

```
Hi Claude. I'm setting up a shared "skills" folder that my organization uses to build Claude skills for our work. I'm not very technical, so please walk me through this one step at a time, wait for me to finish each step before moving on, and explain things in plain language.

The repo link Zach gave me: [PASTE THE LINK HERE]

Please do the following:

1. Figure out where you're running (Claude Cowork or Claude Code) and whether you can see a folder on my computer. Tell me what you find.

2. Help me get the repo onto my computer, the GitHub way first:
   a. Check whether I have a GitHub account. If not, walk me through creating one at github.com and then sending my username to Zach so he can give me access. Wait until I've accepted the invitation email.
   b. Walk me through installing GitHub Desktop (desktop.github.com) and signing in.
   c. Have me create a folder called ClaudeWork in my Documents, then clone the repo into it with GitHub Desktop (File → Clone repository → URL, with the local path set to the ClaudeWork folder).
   d. If you're Cowork: have me connect the ClaudeWork folder (not just the repo inside it) so you can see both the repo and my data folder next to it. When you ask permission to delete files in that folder, I should allow it; git needs that to save my work.
   If any of this fails and we can't fix it in a few tries, stop and tell me to ask Zach for a zip of the repo instead. When I have it, help me unzip it into ClaudeWork and carry on from step 3.

3. Read the repo's CLAUDE.md, README.md and docs/SKILL_CONVENTIONS.md so you know how it works.

4. Ask me for: a short username (lowercase, like "jane"), my name, my email, and how comfortable I am with tech (beginner / intermediate / advanced). Then run the setup script, choosing the git route that matches how we got the repo (github-desktop, zip, or claude-code if you can push to GitHub yourself):
   python3 scripts/setup_user.py --username ... --display-name "..." --email ... --tech-comfort ... --git-route ...
   Show me what it printed and explain it briefly.

5. Help me add the skills to my Claude app: the files in the repo's dist/ folder are one zip per skill. Walk me through uploading each one in the Claude app's settings (the Skills section). If you can install or propose skills to me directly, offer that instead. If you can't find the exact menu, tell me what to look for rather than guessing.

6. Explain in two or three sentences what happens next: I'll run /workflow-audit, you'll ask about the work I do, and we'll build skills for the parts I'd like help with. Remind me that my own files (spreadsheets, PDFs, documents) go in the data folder next to the repo, never inside the repo folder.

7. Ask whether I'd like to start /workflow-audit now.
```

---

## Notes for Zach

- Before sending, give the user access to the org repo on GitHub, or prepare the repo zip if they won't manage GitHub.
- For zip users: create their `skillification.local.json` with them over a call, or let the prompt do it. Releases go back to them as a new repo zip, or as a bundle: `git bundle create release-vX.Y.Z.bundle vX.Y.Z`.
