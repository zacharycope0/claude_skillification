# claude_skillification

A template for an organization's shared **Claude skills** repo. Anyone at the org, technical or not, can use Claude to turn their own work into reusable skills. The best of everyone's skills then become one standard set that the whole team shares.

## How it works

1. **Get set up.** Paste the prompt in [`ONBOARDING_PROMPT.md`](ONBOARDING_PROMPT.md) into Claude Cowork or Claude Code. Claude walks you through getting this folder onto your computer and adding the skills to your Claude app.
2. **`/workflow-audit`.** Claude asks about the work you do, writes it up, suggests what it could take off your plate, does one task with you, and if you like the result, saves it as a skill.
3. **Use and improve.** Your skills ask for quick feedback at the end of each run, and you can mute that. You can ask Claude to change a skill anytime. Your work is saved on your own branch.
4. **`/sync-from-main`.** When Zach releases the standardized team skills, this brings them into your copy and keeps your personal tweaks as small add-ons.
5. **Can't get GitHub working?** Run `/package-claude-skills-for-zach` and email Zach the zip it makes.

**Your files** (spreadsheets, PDFs, documents) go in the data folder next to this repo, never inside it.

## What's in here

| Path | What it is |
|---|---|
| `skills/` | One folder per skill: common skills, plus `<username>-...` personal skills on user branches |
| `dist/` | One zip per skill, for uploading to the Claude app |
| `WORKFLOW.md` | The whole team workflow, and which skill does which step |
| `ORG_CONTEXT.md` | Background on the organization and the project |
| `workflows/` | Each person's part of the workflow |
| `feedback/` | Feedback and change logs per skill |
| `scripts/` | The Python tools the skills use |
| `REPO_SPEC.md` | The technical rules for this repo |
| `CHANGELOG.md` | What changed in each release |
| `docs/` | Skill conventions, Cowork/git help, and template-development notes |

## For Zach

To create an org repo from this template, or to release the template, see [`docs/TEMPLATE_DEVELOPMENT.md`](docs/TEMPLATE_DEVELOPMENT.md). Consolidation is run with `/consolidate-workflow` from `claude_code_skills`.
