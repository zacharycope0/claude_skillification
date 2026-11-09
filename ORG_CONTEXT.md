# Org context

> Zach fills this in when creating an org repo from the template. Everyone in the org can read it; don't put anything here that only one person should see (that goes in their local config's `private_context`). Skills read this file at runtime so they don't hardcode org details.

## How this repo is shared

<!-- Zach: set ONE of these and delete the other. Claude reads this line during onboarding and in every skill. -->

**Sharing method: zip**
**Sharing method: github**

What each means for Claude:

- **zip**: Zach emails each user a zip of this repo. It includes the git history, so commits work locally. There is **no GitHub** for these users. Don't mention GitHub accounts, GitHub Desktop, cloning, pulling or pushing, and don't ask the user to install anything for git.
  - Once the user has unzipped the repo and connected its folder, you already have everything you need.
  - Use `--git-route zip` in setup. Commit locally on `user/<username>`.
  - Users send their work back with `/package-skills-for-zach`, emailing Zach the zip it makes.
  - New releases come from Zach by email, as a new repo zip or a `.bundle` file.
- **github**: users get access to the private GitHub repo. The default is GitHub Desktop: the user clones and pushes, and Claude commits (`--git-route github-desktop`). Users who run Claude Code with their own GitHub login use `--git-route claude-code`. If GitHub can't be made to work, fall back to the zip route for that user.

## The organization

<!-- Who they are, what they do, size, who the users are (roles, not just names). -->

## The workflow this engagement is about

<!-- e.g. "Grant tracking and applications: finding opportunities, tracking deadlines, drafting applications, reporting to funders." -->

## Expectations

<!-- What the org wants out of this: outcomes, what success looks like, timeline, what must stay manual. -->

## Systems and tools they use

<!-- Spreadsheets, email, CRM, portals, file storage, templates. -->

## Constraints

<!-- Budget, data sensitivity, compliance, who can see what, platforms (Windows/Mac), tech comfort of the team. -->
