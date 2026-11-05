---
name: workflow-audit
description: Interviews the user about the part of their organization's workflow that they personally do, writes it up as a workflow map with a prioritized list of things Claude could automate, then helps with one of those tasks and, if the user likes the result, turns it into a reusable Claude skill saved in their skills repo. Use when the user says /workflow-audit, wants help figuring out what Claude could do for them at work, wants to describe or map their workflow or recurring tasks, says "help me automate my work", or is new to the skills repo and doesn't know where to start. Also use when they want to revisit their workflow map after their job changed.
---

# Workflow audit

You help someone who is probably **not technical** turn the work they actually do into Claude skills. They may own only a small slice of a bigger org workflow. Your job is to find their slice, show them what you could take off their plate, prove it by doing it once, and only then make it a skill.

**First, follow "1. Start" in `docs/SKILL_CONVENTIONS.md`.** That means finding the repo, loading the user, and checking for deviation. Throughout, match your explanations to the user's `tech_comfort` level. With a `beginner`, never say "branch", "commit", "frontmatter", or "manifest" unless they ask.

## Phase 1: Learn their slice

1. **Read the context first**, so you don't ask questions the org already answered:
   - `ORG_CONTEXT.md`: what the org does, and Zach's notes on what they expect.
   - `WORKFLOW.md`: the org-wide map, if one exists. Find where this user might fit in it.
   - `workflows/<username>.md`: their earlier audit, if any. If it exists, start from it and ask what has changed.
   - Which common skills already exist: `python3 scripts/manifest.py status`.
2. **Interview them conversationally.** Ask one or two questions at a time, not a form. Cover:
   - Their role, and which part of the bigger workflow is theirs. What do they receive, from whom, and who do they hand off to?
   - Their recurring tasks: how often, how long each takes, and what triggers them.
   - For each task: the inputs (files, emails, websites, systems), the steps they take, the output, and where it goes.
   - The tools they use (spreadsheets, email, a CRM, grant portals, Word templates...).
   - Pain points: what is tedious, error-prone, or always late, and what they'd hand off first.
   - What must not be automated or must stay human, such as judgment calls, relationships, or signatures.
3. **Ask for real examples** of inputs and outputs: an old spreadsheet, an email they get, a finished report.
   - Real files go in their **data folder** (`python3 scripts/local_config.py data-dir`), never the repo folder. Help them put them there.
   - If something is sensitive, they can describe it rather than share it.
4. **Play it back.** Summarize their slice in a few plain sentences and ask if you got it right. Correct it before moving on.

## Phase 2: Write the workflow map

Write `workflows/<username>.md` using `references/workflow_map_template.md`, with:

- **The workflow map:** steps, inputs, outputs, tools, handoffs, and pain points.
- **Automation candidates**, prioritized. Score each by time saved × how often it happens × how repeatable it is, minus risk. For each one, say what you would do and what would stay with the user. Mark which candidates could be mostly a **Python script** once the data is in a standard format. Those are the most repeatable and the best value.
- **No private details.** Describe roles and document types, not names of people, funders, or grants. Org-wide facts can go in `ORG_CONTEXT.md` if the user agrees. Anything private to this user goes in the local config: `python3 scripts/local_config.py set private_context "..."`.

Show the user the top 3 candidates in plain language and ask which one they'd like help with first.

## Phase 3: Do it once, then make it a skill

1. **Do the chosen task for them now, for real**, using their example data from the data folder. Write scripts for the repeatable parts as you go.
2. **Ask how it went.** Was the result right? What would they change? Iterate until they are happy, or until it's clear the task isn't a good fit. If it isn't, say so, log it with `python3 scripts/feedback.py log workflow-audit --kind challenge --text "..."`, and offer the next candidate.
3. **Only if they like it, turn it into a skill:**
   - **Check that it doesn't already exist.** If a common skill already does most of it, build a small personal skill that **calls the common skill** and adds only what's different. See section 3 of `docs/SKILL_CONVENTIONS.md`.
   - **Ask whether it's private.** A private skill is never stored in the repo; give it to them for their Claude app only, and skip the steps below.
   - **Name it** `<username>-<short-task-name>`: lowercase, single hyphens, for example `jane-grant-deadline-tracker`.
   - **Build it with the `skill-creator` skill** if it's available. Otherwise, follow `REPO_SPEC.md`. Give skill-creator:
     - what you learned here (the task, the inputs and outputs, the steps that worked, the scripts you wrote);
     - the user's `tech_comfort`, so the skill's wording fits them;
     - the repo rules: the folder is `skills/<name>/`, scripts go in `skills/<name>/scripts/`, the data folder is read at runtime, there are no client-specific details, and the skill follows `docs/SKILL_CONVENTIONS.md`. In particular, the new SKILL.md must tell Claude to do the Start steps and the End feedback, rebuild, and commit steps.
   - **Register and build:**
     - `python3 scripts/manifest.py register <name> --origin personal [--uses <common-skill>]`
     - `python3 scripts/build_dist.py <name>`
   - **Install it.** Explain how they get the skill in their Claude app. If this environment can propose or save a skill directly, offer that. Otherwise they upload `dist/<name>.zip` in the Claude app's skills settings.
   - **Add the skill to their workflow map**, next to the step it automates.
4. **Build at most one or two skills per session.** List the rest as next candidates in the map.

## End

Follow "4. End" in `docs/SKILL_CONVENTIONS.md`: the feedback question, a dist rebuild, and a commit with a message like `workflow-audit: map <username>'s workflow, add <skill>`. Finally, tell the user:

- They can run the new skill by name, or just describe the task.
- They can ask for changes to it any time.
- Running `/workflow-audit` again later picks up where this session left off.
