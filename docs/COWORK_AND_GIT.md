# Cowork and git help

These are facts from a Cowork capability test run on 2026-11-04. Skills must work within them.

## How Cowork sees the user's files

- Cowork runs commands in a **sandboxed Linux VM** on the user's PC. The folder the user connects appears at `$HOME/mnt/<folder-name>`, and it is the real folder on their PC.
- There is also a separate **cloud container**, which cannot see that folder. Do repo work on the VM side.
- Files in the VM home folder, including `pip install --user` packages, probably don't survive to the next session. Only the connected folder is durable.
- Python on the VM is 3.10. Venvs come up without pip, so use `pip install --user`.
- Network access is allowlisted. GitHub and PyPI work; arbitrary websites may not.
- Each command gets a fresh shell and roughly a 2-minute limit. A command that times out shows **no output at all**, so keep steps short and print progress.

## Lock files and "Operation not permitted"

By default the connected folder **blocks deletes**. Git writes a `.lock` file, renames it, and deletes it, so `git clone`, `commit`, `pull`, and `merge` all fail with `Operation not permitted`, and leave stale `.git/*.lock` files behind. Those stale files then break later git commands, including the user's own in GitHub Desktop. The `zip` CLI fails the same way; use Python `zipfile`.

**Fix:** have the user grant Cowork **delete permission** for the folder once, when Cowork asks or in its folder settings. Then remove stale locks: `find .git -name '*.lock' -size 0 -print -delete`. Only delete locks when no git command is running.

## Who does what (by `git_route`)

| Route | Clone | Commit | Push | Get new releases |
|---|---|---|---|---|
| `claude-code` | Claude | Claude | Claude | `sync_status.py --fetch` |
| `github-desktop` | User, in GitHub Desktop | Claude (needs delete permission) | User: **Push origin** | User: **Fetch origin**, then `/sync-from-main` |
| `zip` | Zach sends a zip of the repo | Claude, locally | None: `/package-claude-skills-for-zach`, then email | Zach sends a new repo zip or a release `.bundle` |

Neither Cowork environment has GitHub credentials, so Cowork can never push. Users of GitHub Desktop push it themselves.

The VM also has no git identity. `scripts/setup_user.py` sets one for this repo only, from the local config.

## Going back to a previous version

Releases are tags (`v0.1.0`, `v0.2.0`, ...), and every change is a commit, so undoing things is cheap:

- **Undo the last sync** (before anything else is committed): `git reset --hard ORIG_HEAD`. Only do this if the user agrees, and only right after the merge.
- **Undo one change but keep later work:** `git revert <commit>`. This makes a new commit that reverses it, so it is safe on pushed branches.
- **Get one skill back as it was in an earlier release:** `git checkout v0.2.0 -- skills/<skill>`, then rebuild dist and commit.
- **Recover something a sync dropped:** look at `git log -p -- skills/<skill>`, restore the lost part, and commit it as a fix. Prefer a new commit over amending once the branch has been pushed.

Tell Zach (via feedback, `--kind challenge`) when a release had to be undone, so the next consolidation can fix it on `main`.
