"""Shared helpers for claude_skillification repo scripts.

Python 3.10+, standard library only (the Cowork VM runs 3.10 and venvs there have no pip).
Files are overwritten in place, never written-to-temp-then-renamed: the Cowork folder mount
blocks deletes/renames by default. See REPO_SPEC.md for the formats implemented here.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SPEC_VERSION = 1
MANIFEST_NAME = "skills-manifest.json"
LOCAL_CONFIG_NAME = "skillification.local.json"
RESERVED_NAME_WORDS = ("claude", "anthropic")  # the Claude app refuses skill names containing these
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_LEN = 64
MAX_DESCRIPTION_LEN = 1024
SKIP_NAMES = {".DS_Store", "__pycache__"}
SKIP_SUFFIXES = (":Zone.Identifier", ".pyc")
ORIGINS = ("common", "fork", "personal")
TECH_COMFORT = ("beginner", "intermediate", "advanced")
GIT_ROUTES = ("claude-code", "github-desktop", "zip")
DEFAULT_LAYOUT = {
    "skills_dir": "skills",
    "dist_dir": "dist",
    "feedback_dir": "feedback",
    "workflows_dir": "workflows",
}


def die(msg: str, code: int = 1) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


# ---------- repo + manifest ----------

def repo_root(start: Path | None = None) -> Path:
    """The folder containing skills-manifest.json, searching upward from `start` (default: this script)."""
    here = Path(start or Path(__file__).resolve().parent).resolve()
    for d in (here, *here.parents):
        if (d / MANIFEST_NAME).is_file():
            return d
    die(f"could not find {MANIFEST_NAME} in {here} or any parent folder. Run this from inside the skills repo.")
    raise AssertionError  # unreachable


def load_manifest(root: Path) -> dict:
    path = root / MANIFEST_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        die(f"{MANIFEST_NAME} is not valid JSON ({e}). If this happened during a git merge, resolve the conflict markers first.")
    if data.get("spec_version", 0) > SPEC_VERSION:
        die(f"{MANIFEST_NAME} has spec_version {data['spec_version']} but these scripts understand {SPEC_VERSION}. Sync the repo scripts first.")
    data.setdefault("skills", {})
    data.setdefault("layout", dict(DEFAULT_LAYOUT))
    return data


def save_manifest(root: Path, data: dict) -> None:
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    (root / MANIFEST_NAME).write_text(text, encoding="utf-8")


def layout_path(root: Path, manifest: dict, key: str) -> Path:
    return root / manifest.get("layout", {}).get(key, DEFAULT_LAYOUT[key])


def skill_dirs(root: Path, manifest: dict) -> list[Path]:
    base = layout_path(root, manifest, "skills_dir")
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir() and p.name not in SKIP_NAMES)


# ---------- hashing ----------

def iter_skill_files(skill_dir: Path):
    for f in sorted(skill_dir.rglob("*")):
        if not f.is_file():
            continue
        parts = f.relative_to(skill_dir).parts
        if any(p in SKIP_NAMES for p in parts) or f.name.endswith(SKIP_SUFFIXES):
            continue
        yield f


def normalized_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if b"\0" not in data:
        data = data.replace(b"\r\n", b"\n")
    return data


def skill_hash(skill_dir: Path) -> str:
    h = hashlib.sha256()
    for f in iter_skill_files(skill_dir):
        h.update(f.relative_to(skill_dir).as_posix().encode("utf-8") + b"\0")
        h.update(normalized_bytes(f) + b"\0")
    return "sha256:" + h.hexdigest()


# ---------- SKILL.md validation ----------

def read_frontmatter(skill_md: Path) -> tuple[dict, str | None]:
    text = skill_md.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, "SKILL.md must start with '---' frontmatter on line 1 and close it with '---'"
    fields: dict[str, str] = {}
    lines = m.group(1).split("\n")
    i = 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", lines[i])
        i += 1
        if not km:
            continue
        key, val = km.group(1), km.group(2).strip()
        if val in (">", "|", ">-", "|-"):  # YAML block scalar
            block = []
            while i < len(lines) and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            val = " ".join(b for b in block if b)
        fields[key] = val.strip("\"'")
    if "\\" in m.group(1):
        return fields, "frontmatter contains backslashes (escaped export?)"
    return fields, None


def name_problems(name: str) -> list[str]:
    probs = []
    if not NAME_RE.match(name):
        probs.append(f"{name!r} must use only lowercase letters, numbers and single hyphens (no underscores, no '--')")
    for word in RESERVED_NAME_WORDS:
        if word in name:
            probs.append(f"{name!r} contains the reserved word {word!r}; the Claude app won't save it")
    if len(name) > MAX_NAME_LEN:
        probs.append(f"{name!r} is longer than {MAX_NAME_LEN} characters")
    return probs


def validate_skill(skill_dir: Path) -> list[str]:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return ["missing SKILL.md"]
    probs = name_problems(skill_dir.name)
    fields, err = read_frontmatter(skill_md)
    if err:
        probs.append(err)
    if fields.get("name") != skill_dir.name:
        probs.append(f"frontmatter name is {fields.get('name')!r}, expected {skill_dir.name!r} (must match folder)")
    desc = fields.get("description", "")
    if not desc:
        probs.append("description is missing or empty")
    elif len(desc) > MAX_DESCRIPTION_LEN:
        probs.append(f"description is {len(desc)} characters (max {MAX_DESCRIPTION_LEN})")
    return probs


# ---------- local config ----------

def local_config_path(root: Path) -> Path:
    return root / LOCAL_CONFIG_NAME


def load_local_config(root: Path) -> dict:
    path = local_config_path(root)
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        die(f"{LOCAL_CONFIG_NAME} is not valid JSON ({e}).")
        raise AssertionError


def save_local_config(root: Path, cfg: dict) -> None:
    text = json.dumps(cfg, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    local_config_path(root).write_text(text, encoding="utf-8")


def sanitize_username(raw: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return s[:32].strip("-")


def current_username(root: Path) -> str | None:
    return load_local_config(root).get("username")


def cowork_parent_data_dir(root: Path) -> Path | None:
    """In Cowork each connected folder is mounted separately under $HOME/mnt, so `../` of the repo is not the real
    parent folder. If the repo's parent folder is also connected, return <parent mount>/<repo>-data."""
    mnt = Path.home() / "mnt"
    if root.parent != mnt or not mnt.is_dir():
        return None
    for d in sorted(mnt.iterdir()):
        if d.is_dir() and d != root and (d / root.name).is_dir():
            return d / f"{root.name}-data"
    return None


def data_dir(root: Path, cfg: dict | None = None) -> Path:
    """The user's data folder (outside the repo). Stored relative to the repo (default ../<repo>-data) so it works on
    Windows, in Claude Code, and across Cowork sessions, whose mount paths change every session."""
    cfg = cfg if cfg is not None else load_local_config(root)
    raw = cfg.get("data_dir") or f"../{root.name}-data"
    p = Path(raw)
    p = (p if p.is_absolute() else root / p).resolve()
    if not p.exists():
        alt = cowork_parent_data_dir(root)
        if alt is not None:
            return alt
    return p


# ---------- git ----------

def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    """Run git in `root`. Returns the CompletedProcess; raises SystemExit with a helpful message on failure if check."""
    try:
        cp = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    except FileNotFoundError:
        die("git is not installed or not on PATH.")
        raise AssertionError
    if check and cp.returncode != 0:
        msg = (cp.stderr or cp.stdout).strip()
        hint = ""
        if "Operation not permitted" in msg or ".lock" in msg:
            hint = ("\nHINT: this looks like the Cowork folder-mount delete restriction or a stale git lock file. "
                    "See docs/COWORK_AND_GIT.md, 'Lock files and Operation not permitted'.")
        die(f"git {' '.join(args)} failed:\n{msg}{hint}")
    return cp


def is_git_repo(root: Path) -> bool:
    try:
        return git(root, "rev-parse", "--is-inside-work-tree", check=False).stdout.strip() == "true"
    except SystemExit:
        return False


def current_branch(root: Path) -> str | None:
    cp = git(root, "rev-parse", "--abbrev-ref", "HEAD", check=False)
    return cp.stdout.strip() if cp.returncode == 0 else None


def latest_release_tag(root: Path) -> str | None:
    cp = git(root, "tag", "--list", "v*", "--sort=-v:refname", check=False)
    tags = [t for t in cp.stdout.split() if re.match(r"^v\d+\.\d+\.\d+$", t)]
    return tags[0] if tags else None
