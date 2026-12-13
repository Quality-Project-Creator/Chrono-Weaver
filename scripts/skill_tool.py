#!/usr/bin/env python3
"""skill_tool - concise, dependency-free skill manager for every coding agent.

A Python subset of the `skills` CLI (vercel-labs/skills), plus scaffolding:

  init <name>                 Create ./<name>/SKILL.md (or --root DIR/<name>)
  validate <dir>              Check SKILL.md format, links, and placeholders
  add <source>                Install a local skill directory or Git repository
  list [--json]               List installed skills and lock status
  check [names...]            Check local modifications and upstream updates
  update [names...]           Reinstall from the recorded source
  remove [names...]           Remove explicitly named or all lock-tracked skills
  install                     Restore skills from skills-lock.json
  find <query>                Search the skills.sh registry
  agents                      List supported agent names and directories

Common options: -g/--global, -a/--agent <name> (repeatable), --json.
Exit: 0 ok | 1 validation/update/removal failure | 2 usage, source, or network error.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SAFE_NAME_RE = re.compile(r"^[a-z0-9]+(?:[._-][a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(([^)]+)\)")
EXCLUDE_DIRS = {".git", ".agents", ".trae", ".claude", ".codex", ".cursor", ".gemini",
                "__pycache__", "__pypackages__", "node_modules"}
EXCLUDE_FILES = {"metadata.json", "skills-lock.json"}
MAX_BODY_LINES = 500
DESC_DISPLAY = 200
DESC_HARD = 1024
LOCK_VERSION = 2

P_AGENTS = ".agents/skills"
G_AGENTS = "~/.agents/skills"

# Project path, global path. Source: https://github.com/vercel-labs/skills docs/agents.md
# Shared Agent Skills locations are intentional: many agents read .agents/skills.
AGENTS = {
    # Vendor-neutral target: the shared Agent Skills locations, not one vendor.
    "shared": (P_AGENTS, G_AGENTS),
    "aider-desk": (".aider-desk/skills", "~/.aider-desk/skills"),
    "amp": (P_AGENTS, "~/.config/agents/skills"),
    "replit": (P_AGENTS, "~/.config/agents/skills"),
    "universal": (P_AGENTS, "~/.config/agents/skills"),
    "antigravity": (P_AGENTS, "~/.gemini/config/skills"),
    "antigravity-cli": (P_AGENTS, "~/.gemini/config/skills"),
    "astrbot": ("data/skills", "~/.astrbot/data/skills"),
    "autohand-code": (".autohand/skills", "~/.autohand/skills"),
    "augment": (".augment/skills", "~/.augment/skills"),
    "bob": (".bob/skills", "~/.bob/skills"),
    "claude-code": (".claude/skills", "~/.claude/skills"),
    "openclaw": ("skills", "~/.openclaw/skills"),
    "cline": (P_AGENTS, G_AGENTS),
    "codex": (P_AGENTS, G_AGENTS),
    "dexto": (P_AGENTS, G_AGENTS),
    "fx": (P_AGENTS, G_AGENTS),
    "kimi-code-cli": (P_AGENTS, G_AGENTS),
    "loaf": (P_AGENTS, G_AGENTS),
    "pi": (P_AGENTS, G_AGENTS),
    "sarvam-code": (P_AGENTS, G_AGENTS),
    "warp": (P_AGENTS, G_AGENTS),
    "zed": (P_AGENTS, G_AGENTS),
    "zencoder": (P_AGENTS, G_AGENTS),
    "codearts-agent": (".codeartsdoer/skills", "~/.codeartsdoer/skills"),
    "codebuddy": (".codebuddy/skills", "~/.codebuddy/skills"),
    "codemaker": (".codemaker/skills", "~/.codemaker/skills"),
    "codestudio": (".codestudio/skills", "~/.codestudio/skills"),
    "command-code": (".commandcode/skills", "~/.commandcode/skills"),
    "continue": (".continue/skills", "~/.continue/skills"),
    "cortex": (".cortex/skills", "~/.snowflake/cortex/skills"),
    "crush": (".crush/skills", "~/.config/crush/skills"),
    "cursor": (P_AGENTS, "~/.cursor/skills"),
    "deepagents": (P_AGENTS, "~/.deepagents/agent/skills"),
    "devin": (".devin/skills", "~/.config/devin/skills"),
    "droid": (P_AGENTS, "~/.factory/skills"),
    "eve": ("agent/skills", None),
    "firebender": (P_AGENTS, "~/.firebender/skills"),
    "forgecode": (".forge/skills", "~/.forge/skills"),
    "gemini-cli": (P_AGENTS, "~/.gemini/skills"),
    "github-copilot": (P_AGENTS, "~/.copilot/skills"),
    "goose": (P_AGENTS, "~/.config/goose/skills"),
    "grok": (".grok/skills", "~/.grok/skills"),
    "hermes-agent": (".hermes/skills", "~/.hermes/skills"),
    "inference-sh": (".inferencesh/skills", "~/.inferencesh/skills"),
    "jazz": (".jazz/skills", "~/.jazz/skills"),
    "junie": (".junie/skills", "~/.junie/skills"),
    "iflow-cli": (".iflow/skills", "~/.iflow/skills"),
    "kilo": (P_AGENTS, G_AGENTS),
    "kimchi": (".kimchi/skills", "~/.config/kimchi/harness/skills"),
    "kiro-cli": (".kiro/skills", "~/.kiro/skills"),
    "kode": (".kode/skills", "~/.kode/skills"),
    "lingma": (".lingma/skills", "~/.lingma/skills"),
    "mcpjam": (".mcpjam/skills", "~/.mcpjam/skills"),
    "minimax-code": (".minimax/skills", "~/.minimax/skills"),
    "mistral-vibe": (".vibe/skills", "~/.vibe/skills"),
    "moxby": (".moxby/skills", "~/.moxby/skills"),
    "mux": (".mux/skills", "~/.mux/skills"),
    "opencode": (P_AGENTS, "~/.config/opencode/skills"),
    "openhands": (".openhands/skills", "~/.openhands/skills"),
    "ona": (".ona/skills", "~/.ona/skills"),
    "posit-assistant": (".posit/assistant/skills", "~/.posit/assistant/skills"),
    "qoder": (".qoder/skills", "~/.qoder/skills"),
    "qoder-cn": (".qoder/skills", "~/.qoder-cn/skills"),
    "qwen-code": (".qwen/skills", "~/.qwen/skills"),
    "reasonix": (".reasonix/skills", "~/.reasonix/skills"),
    "rovodev": (".rovodev/skills", "~/.rovodev/skills"),
    "roo": (".roo/skills", "~/.roo/skills"),
    "tabnine-cli": (".tabnine/agent/skills", "~/.tabnine/agent/skills"),
    "terramind": (".terramind/skills", "~/.terramind/skills"),
    "tinycloud": (".tinycloud/skills", "~/.tinycloud/skills"),
    "trae": (".trae/skills", "~/.trae/skills"),
    "trae-cn": (".trae/skills", "~/.trae-cn/skills"),
    "windsurf": (".windsurf/skills", "~/.codeium/windsurf/skills"),
    "zcode": (".zcode/skills", "~/.zcode/skills"),
    "zenflow": (".zencoder/skills", "~/.zencoder/skills"),
    "neovate": (".neovate/skills", "~/.neovate/skills"),
    "pochi": (".pochi/skills", "~/.pochi/skills"),
    "promptscript": (P_AGENTS, None),
    "adal": (".adal/skills", "~/.adal/skills"),
}

TECHNIQUE = """---
name: {name}
description: Use when <specific triggers, symptoms, and contexts>
---

# {title}

## Overview

<What this enables, in 1-3 sentences.>

**Core principle:** <The load-bearing rule.>

## When to Use

- <Symptom or situation that signals this skill applies>

**Do not use when:**

- <Counter-case or adjacent task that needs something else>

## The Process

1. <Action with an observable result>
2. <Action with an observable result>
3. <Proof: the command, assertion, or output that confirms success>

## Common Mistakes

| Mistake | Fix |
|---|---|
| <What goes wrong> | <What to do instead> |

## The Bottom Line

<One-sentence thesis.>
"""

DISCIPLINE = """---
name: {name}
description: Use when <situations where the rule is at risk of being broken>
---

# {title}

## Overview

<What this rule protects, in 1-3 sentences.>

**Core principle:** <The load-bearing rule.>

## The Iron Law

```
<ONE ALL-CAPS SENTENCE: NO X WITHOUT Y FIRST>
```

<What to do if the law was already broken.>

**No exceptions:**
- <Specific workaround to forbid>
- <Another specific workaround to forbid>

## When to Use

- <Pressure or situation where the shortcut feels justified>

## Red Flags - STOP and Start Over

- "<Verbatim rationalizing thought>"
- "<Another one>"

**All of these mean: <required action>.**

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "<Excuse an agent would use>" | <One-line correction> |

## The Bottom Line

<One-sentence thesis.>
"""


class ToolError(Exception):
    pass


# ---------------------------------------------------------------------------
# Paths and locks
# ---------------------------------------------------------------------------

def project_root():
    return Path.cwd()


def scope_root(global_):
    return Path.home() if global_ else project_root()


def expand(path):
    return Path(os.path.expanduser(path))


def agent_dir(agent, global_):
    try:
        project_path, global_path = AGENTS[agent]
    except KeyError:
        raise ToolError(f"unknown agent {agent!r}; run `skill_tool.py agents`")
    if global_:
        if not global_path:
            raise ToolError(f"agent {agent!r} has no global skill directory")
        return expand(global_path)
    return project_root() / project_path


def canonical_dir(name, global_):
    base = Path.home() / ".agents" / "skills" if global_ else project_root() / ".agents" / "skills"
    return safe_child(base, name)


def lock_path(global_):
    return Path.home() / ".agents" / ".skill-lock.json" if global_ else project_root() / "skills-lock.json"


def load_lock(global_):
    path = lock_path(global_)
    if not path.exists():
        return {"version": LOCK_VERSION, "skills": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"invalid lock file {path}: {exc}")
    if not isinstance(data.get("skills"), dict):
        raise ToolError(f"invalid lock file {path}: missing skills object")
    data.setdefault("version", LOCK_VERSION)
    return data


def save_lock(lock, global_):
    path = lock_path(global_)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Preserve unknown top-level and per-entry fields written by other tools.
    lock["version"] = LOCK_VERSION
    lock["skills"] = {k: lock["skills"][k] for k in sorted(lock["skills"])}
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        temp.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


def selected_agents(values, global_, fallback=None):
    values = [v for group in (values or []) for v in re.split(r"[,\s]+", group) if v]
    if "*" in values:
        values = [a for a, (_, g) in AGENTS.items() if not global_ or g]
    if values:
        unknown = [a for a in values if a not in AGENTS]
        if unknown:
            raise ToolError(f"unknown agent(s): {', '.join(unknown)}; run `agents` for the list")
        return sorted(set(values))
    if fallback:
        return sorted(set(a for a in fallback
                          if a in AGENTS and (not global_ or AGENTS[a][1])))
    # No host guessing: shared Agent Skills paths work with any compatible agent.
    # Pass -a/--agent to populate vendor-specific directories as well.
    return ["shared"]


# ---------------------------------------------------------------------------
# Hashing (skills-lock.json v2) and structural validation
# ---------------------------------------------------------------------------

def hash_tree(root):
    """SHA-256 over path NUL length NUL content, sorted by path bytes."""
    root = Path(root)
    files = []
    seen = set()
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        real = Path(dirpath).resolve()
        if real in seen:
            dirnames[:] = []
            continue
        seen.add(real)
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS
                       and not (Path(dirpath) / d).is_symlink()]
        for name in filenames:
            if name in EXCLUDE_FILES:
                continue
            path = Path(dirpath) / name
            if path.is_symlink():
                # Never hash or copy a link whose target lives outside the skill.
                continue
            try:
                data = path.read_bytes()
            except OSError:
                continue
            rel = path.relative_to(root).as_posix()
            if b"\0" not in data:
                data = data.replace(b"\r\n", b"\n")
            files.append((rel.encode("utf-8"), data))
    digest = hashlib.sha256()
    for rel, data in sorted(files, key=lambda item: item[0]):
        digest.update(rel + b"\0" + str(len(data)).encode("ascii") + b"\0" + data)
    return digest.hexdigest()


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`]*`", "", text)


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, ["missing opening `---` on line 1"]
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}, ["missing closing `---`"]
    fields, errors = {}, []
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[:1].isspace():
            errors.append(f"continuation line in frontmatter: {line.strip()!r} (keep fields single-line)")
            continue
        if ":" not in line:
            errors.append(f"malformed frontmatter line: {line!r}")
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, errors


def check_skill(path):
    path = Path(path)
    root = path.resolve() if path.is_dir() else path.resolve().parent
    skill_md = path / "SKILL.md" if path.is_dir() else path
    errors, warnings = [], []
    if not skill_md.is_file():
        return [f"SKILL.md not found at {skill_md}"], warnings

    text = skill_md.read_text(encoding="utf-8")
    fields, fm_errors = parse_frontmatter(text)
    errors.extend(fm_errors)

    name = fields.get("name", "")
    if not name:
        errors.append("frontmatter has no `name`")
    elif not NAME_RE.match(name):
        errors.append(f"`name` must match {NAME_RE.pattern}: {name!r}")
    elif len(name) > 64:
        errors.append(f"`name` is {len(name)} chars; limit is 64")
    if name and root.name != name and not (root / ".git").exists():
        # A skill repository often keeps SKILL.md at its root while the repository
        # itself has a different name; only installed skill dirs must match exactly.
        warnings.append(f"directory is {root.name!r}; spec expects it to match name {name!r}")

    desc = fields.get("description", "")
    if not desc:
        errors.append("frontmatter has no single-line `description`")
    elif desc in {">", "|", ">-", "|-"}:
        errors.append("`description` is a block scalar; write it on one line")
    elif len(desc) > DESC_HARD:
        errors.append(f"`description` is {len(desc)} chars; hard limit is {DESC_HARD}")
    elif len(desc) > DESC_DISPLAY:
        warnings.append(f"`description` is {len(desc)} chars; display is best under {DESC_DISPLAY}")

    if len(text.splitlines()) > MAX_BODY_LINES:
        warnings.append(f"SKILL.md exceeds {MAX_BODY_LINES} lines")
    if re.search(r"<(?:specific |What |Symptom|Action|The |ONE |another |Excuses?)[^>\n]{0,80}>",
                 strip_code(text)):
        warnings.append("template placeholder remains outside code examples")

    docs = [skill_md] + [p for p in sorted(root.rglob("*.md"))
                         if p.resolve() != skill_md.resolve()
                         and not any(part in EXCLUDE_DIRS for part in p.parts)]
    for doc in docs:
        doc_text = text if doc.resolve() == skill_md.resolve() else doc.read_text(encoding="utf-8")
        for target in LINK_RE.findall(strip_code(doc_text)):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            if rel and not (doc.parent / rel).exists():
                where = doc.relative_to(root) if doc != skill_md else "SKILL.md"
                errors.append(f"broken relative link in {where}: {target}")

    if not (root / ".git").exists():
        for extra in ("README.md", "CHANGELOG.md", "INSTALLATION_GUIDE.md"):
            if (root / extra).exists():
                warnings.append(f"{extra} inside the skill; keep process docs outside")
    return errors, warnings


# ---------------------------------------------------------------------------
# Source discovery and Git
# ---------------------------------------------------------------------------

def looks_like_git(source):
    return bool(re.match(r"^(?:git\+|https?://|ssh://|git@|file://)", source)) or source.endswith(".git")


def run_git(args, cwd=None, timeout=180):
    env = os.environ.copy()
    if not sys.stdin.isatty():
        env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                              timeout=timeout, env=env)
    except FileNotFoundError:
        raise ToolError("git is required for remote sources")
    except subprocess.TimeoutExpired:
        raise ToolError("git command timed out")
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip().splitlines()
        raise ToolError(detail[-1] if detail else f"git {' '.join(args)} failed")
    return proc.stdout.strip()


def normalize_source(source):
    """Turn common GitHub/GitLab shorthand into a cloneable URL."""
    if "://" in source:
        # Never put URL userinfo in argv or lock output; use the Git credential helper.
        return source_label(source)
    if Path(source).expanduser().exists() or source.startswith("git@"):
        return source
    if source.startswith("github:"):
        return "https://github.com/" + source.split(":", 1)[1].rstrip("/") + ".git"
    if source.startswith("gitlab:"):
        return "https://gitlab.com/" + source.split(":", 1)[1].rstrip("/") + ".git"
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", source):
        return f"https://github.com/{source}.git"
    return source


def clone_git(source, commit=None):
    if commit and not re.fullmatch(r"[0-9a-fA-F]{7,40}", commit):
        raise ToolError(f"invalid Git commit in lock: {commit!r}")
    dest = Path(tempfile.mkdtemp(prefix="skill-tool-git-"))
    run_git(["clone", "--quiet", "--", source, str(dest)])
    if commit:
        run_git(["checkout", "--quiet", commit], cwd=dest)
    return dest


def remote_commit(source):
    output = run_git(["ls-remote", "--", source, "HEAD"])
    return output.split()[0] if output else ""


def discover_skills(source_dir, selectors=None, list_only=False):
    source_dir = Path(source_dir)
    if source_dir.is_file() and source_dir.name == "SKILL.md":
        candidates = [source_dir.parent]
    elif (source_dir / "SKILL.md").is_file():
        candidates = [source_dir]
    else:
        candidates = []
        for dirpath, dirnames, filenames in os.walk(source_dir):
            dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS and not d.startswith(".")]
            if "SKILL.md" in filenames:
                candidates.append(Path(dirpath))
                dirnames[:] = []
    if not candidates:
        raise ToolError(f"no SKILL.md found under {source_dir}")

    selectors = [s for group in (selectors or []) for s in re.split(r"[,\s]+", group) if s]
    if selectors:
        matched = []
        for skill_dir in candidates:
            name = skill_name(skill_dir)
            rel = skill_dir.relative_to(source_dir).as_posix() if skill_dir != source_dir else ""
            if any(fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(rel, pattern)
                   for pattern in selectors):
                matched.append(skill_dir)
        if not matched:
            raise ToolError(f"no skill matched {', '.join(selectors)}")
        candidates = matched
    elif len(candidates) > 1 and not list_only:
        names = ", ".join(sorted(skill_name(p) for p in candidates))
        raise ToolError(f"multiple skills found ({names}); pass --skill <name> or --skill '*'")
    return candidates


def skill_name(skill_dir):
    fields, _ = parse_frontmatter((Path(skill_dir) / "SKILL.md").read_text(encoding="utf-8"))
    return fields.get("name") or Path(skill_dir).name


def source_label(source, absolute=False):
    source = str(source)
    if "://" in source:
        try:
            parts = urllib.parse.urlsplit(source)
            if parts.username is not None or parts.password is not None:
                host = parts.hostname or ""
                if parts.port:
                    host += f":{parts.port}"
                source = urllib.parse.urlunsplit((parts.scheme, host, parts.path, parts.query, parts.fragment))
        except ValueError:
            # Malformed authority: redact conservatively rather than printing userinfo.
            source = re.sub(r"(://)[^/@\s]+@", r"\1", source)
    elif source.startswith("git@") and "@" in source[4:].split(":", 1)[0]:
        # scp-like URL: user@host:path. Keep the conventional git@ user, strip any
        # accidental credential prefix before it.
        user_host, sep, path = source.partition(":")
        if sep and "@" in user_host:
            source = "git@" + user_host.rsplit("@", 1)[1] + ":" + path
    path = Path(source).expanduser() if "://" not in source and not source.startswith("git@") else None
    if path is not None:
        resolved = path.resolve()
        if absolute:
            return str(resolved)
        try:
            return resolved.relative_to(project_root().resolve()).as_posix()
        except (ValueError, OSError):
            return str(resolved)
    return source


# ---------------------------------------------------------------------------
# Install / remove / list
# ---------------------------------------------------------------------------

def safe_child(root, name):
    """Join a lock/CLI-provided name without allowing path traversal."""
    if not SAFE_NAME_RE.fullmatch(name or ""):
        raise ToolError(f"invalid skill name {name!r}; expected letters, digits, '.', '_' or '-'")
    root = Path(root)
    candidate = root / name
    if candidate.parent.resolve() != root.resolve():
        raise ToolError(f"unsafe skill path: {name!r}")
    return candidate


def validate_relative_skill_path(relative):
    relative = (relative or ".").replace("\\", "/")
    rel_path = Path(relative)
    if rel_path.is_absolute() or ".." in rel_path.parts:
        raise ToolError(f"unsafe skillPath in lock: {relative!r}")
    return relative


def safe_source_subpath(root, relative):
    """Resolve skillPath strictly below the recorded source root."""
    root = Path(root).resolve()
    relative = validate_relative_skill_path(relative)
    candidate = (root / relative).resolve()
    if candidate != root and not candidate.is_relative_to(root):
        raise ToolError(f"skillPath escapes its source root: {relative!r}")
    return candidate


def lock_agents(entry, global_):
    values = entry.get("agents") or ["shared"]
    return selected_agents(values, global_)


def copy_skill_tree(source, destination):
    """Copy regular files only; reject links instead of following them outside root."""
    source = Path(source).resolve()

    def walk(src_dir, dst_dir, relative=""):
        for entry in sorted(os.scandir(src_dir), key=lambda e: e.name):
            rel = f"{relative}/{entry.name}" if relative else entry.name
            if entry.name in EXCLUDE_FILES or entry.name in EXCLUDE_DIRS:
                continue
            if entry.is_symlink():
                raise ToolError(f"symbolic link is not allowed inside a skill: {rel}")
            src = Path(entry.path)
            dst = dst_dir / entry.name
            if entry.is_dir(follow_symlinks=False):
                dst.mkdir(parents=True, exist_ok=True)
                walk(src, dst, rel)
            elif entry.is_file(follow_symlinks=False):
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
            # Ignore sockets/FIFOs/devices rather than copying them.

    walk(source, destination)


def remove_path(path):
    path = Path(path)
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def install_skill_tree(skill_dir, name, agents, global_, copy_mode, source, source_type,
                       skill_path=None, commit=None, overwrite=True):
    errors, warnings = check_skill(skill_dir)
    if errors:
        raise ToolError(f"invalid skill {skill_dir}: " + "; ".join(errors))

    source = source_label(source, absolute=global_ and source_type == "local")
    source_resolved = safe_source_subpath(skill_dir, ".")
    canonical = canonical_dir(name, global_)
    canonical_resolved = canonical.resolve()
    if source_resolved != canonical_resolved:
        if source_resolved.is_relative_to(canonical_resolved):
            raise ToolError("refusing to replace a canonical directory that contains the source")
        if canonical.exists() or canonical.is_symlink():
            remove_path(canonical)
        canonical.parent.mkdir(parents=True, exist_ok=True)
        canonical.mkdir(parents=True, exist_ok=True)
        copy_skill_tree(source_resolved, canonical)

    installed_agents = []
    actual_copy = copy_mode
    for agent in agents:
        target_dir = agent_dir(agent, global_)
        target = safe_child(target_dir, name)
        target_resolved = target.resolve()
        if target_resolved == canonical_resolved or target_resolved == source_resolved:
            installed_agents.append(agent)
            continue
        if source_resolved.is_relative_to(target_resolved):
            raise ToolError(f"refusing to remove install target that contains the source: {target}")
        if target.exists() or target.is_symlink():
            if not overwrite:
                raise ToolError(f"{target} already exists; use update or --force")
            remove_path(target)
        target_dir.mkdir(parents=True, exist_ok=True)
        if copy_mode:
            target.mkdir(parents=True, exist_ok=True)
            copy_skill_tree(canonical, target)
        else:
            try:
                target.symlink_to(canonical, target_is_directory=True)
            except OSError:
                target.mkdir(parents=True, exist_ok=True)
                copy_skill_tree(canonical, target)
                actual_copy = True
        installed_agents.append(agent)

    lock = load_lock(global_)
    entry = {
        **lock["skills"].get(name, {}),  # preserve fields owned by other skill tools
        "source": source,
        "sourceType": source_type,
        "computedHash": hash_tree(canonical),
        "agents": installed_agents,
        "installMode": "copy" if actual_copy else "link",
    }
    entry["skillPath"] = skill_path or "."
    if commit:
        entry["commit"] = commit
    else:
        entry.pop("commit", None)  # a local reinstall must not retain a stale Git revision
    lock["skills"][name] = entry
    save_lock(lock, global_)
    for warning in warnings:
        print(f"WARN {warning}", file=sys.stderr)
    return entry


def add_source(source, agents, global_, copy_mode, selectors=None, force=False,
               update=False, json_out=False, list_only=False):
    source = normalize_source(source)
    temp_clone = None
    try:
        if looks_like_git(source) and not Path(source).exists():
            temp_clone = clone_git(source)
            root = temp_clone
            commit = run_git(["rev-parse", "HEAD"], cwd=root)
            source_type = "git"
        else:
            root = Path(source).expanduser()
            if not root.exists():
                raise ToolError(f"source not found: {source}")
            commit = None
            source_type = "local"

        found = discover_skills(root, selectors, list_only=list_only)
        if list_only:
            names = sorted(skill_name(p) for p in found)
            if json_out:
                print(json.dumps({"skills": names}, ensure_ascii=False))
            else:
                for name in names:
                    print(name)
            return [{"name": n} for n in names]

        jobs = []
        for skill_dir in found:
            name = skill_name(skill_dir)
            skill_path = skill_dir.relative_to(root).as_posix() or "."
            lock = load_lock(global_)
            existed = name in lock["skills"]
            overwrite = update or existed or force
            if not overwrite:
                for agent in agents:
                    target = agent_dir(agent, global_) / name
                    if target.exists() or target.is_symlink():
                        raise ToolError(f"{target} already exists; use --force or `update {name}`")
            entry = install_skill_tree(
                skill_dir, name, agents, global_, copy_mode or (existed and lock["skills"][name].get("installMode") == "copy"),
                source_label(source, absolute=global_ and source_type == "local"),
                source_type, skill_path=skill_path, commit=commit, overwrite=overwrite)
            jobs.append({"name": name, "agents": entry["agents"], "hash": entry["computedHash"]})
        if json_out:
            print(json.dumps({"ok": True, "installed": jobs}, ensure_ascii=False))
        else:
            for job in jobs:
                print(f"added {job['name']} -> {', '.join(job['agents'])}")
        return jobs
    finally:
        if temp_clone:
            shutil.rmtree(temp_clone, ignore_errors=True)


def scan_installed(agents, global_):
    rows = {}
    seen_dirs = set()
    for agent in agents:
        directory = agent_dir(agent, global_)
        if directory in seen_dirs or not directory.is_dir():
            continue
        seen_dirs.add(directory)
        for child in directory.iterdir():
            if child.name.startswith(".") or not (child / "SKILL.md").is_file():
                continue
            row = rows.setdefault(child.name, {"name": child.name, "agents": set(), "paths": []})
            row["agents"].add(agent)
            row["paths"].append(str(child))
    return rows


def skill_status(name, entry, row, global_):
    canonical = canonical_dir(name, global_)
    paths = [canonical] if canonical.exists() else []
    seen = {canonical.resolve()} if canonical.exists() else set()
    for raw in (row["paths"] if row else []):
        path = Path(raw)
        if path.resolve() not in seen:
            paths.append(path)
            seen.add(path.resolve())
    if not paths:
        return "missing"
    expected = entry.get("computedHash")
    return "tracked" if all(hash_tree(path) == expected for path in paths) else "modified"


def cmd_list(args):
    agents = selected_agents(args.agent, args.global_, fallback=list(AGENTS))
    installed = scan_installed(agents, args.global_)
    lock = load_lock(args.global_)
    names = set(installed) | set(lock["skills"])
    result = []
    for name in sorted(names):
        entry = lock["skills"].get(name)
        row = installed.get(name)
        if entry:
            status = skill_status(name, entry, row, args.global_)
            agent_names = sorted(set(row["agents"] if row else []) | set(entry.get("agents", [])))
        else:
            status = "untracked"
            agent_names = sorted(row["agents"]) if row else []
        result.append({"name": name, "status": status, "agents": agent_names,
                       "path": row["paths"][0] if row else str(canonical_dir(name, args.global_))})
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for item in result:
            print(f"{item['name']:<28} {item['status']:<9} {', '.join(item['agents'])}")
        if not result:
            print("no skills installed")
    return 0


def entry_source_dir(entry):
    source = entry["source"]
    if entry.get("sourceType") == "git":
        raise ToolError("internal: Git sources require a clone")
    path = Path(source).expanduser()
    if not path.is_absolute():
        path = project_root() / path
    return safe_source_subpath(path, entry.get("skillPath"))


def git_source_dir(root, entry):
    return safe_source_subpath(root, entry.get("skillPath"))


def update_available(name, entry, global_):
    if entry.get("sourceType") == "git":
        return remote_commit(normalize_source(entry["source"])) != entry.get("commit")
    source_dir = entry_source_dir(entry)
    if not source_dir.exists():
        raise ToolError(f"{name}: source missing: {source_dir}")
    return hash_tree(source_dir) != entry.get("computedHash")


def cmd_check(args):
    lock = load_lock(args.global_)
    for name in args.names:
        safe_child(project_root(), name)
    names = args.names or sorted(lock["skills"])
    unknown = [n for n in names if n not in lock["skills"]]
    if unknown:
        raise ToolError(f"not tracked by lock: {', '.join(unknown)}")
    changes = []
    for name in names:
        entry = lock["skills"][name]
        row = scan_installed(lock_agents(entry, args.global_), args.global_).get(name)
        status = skill_status(name, entry, row, args.global_)
        if status in {"modified", "missing"}:
            changes.append({"name": name, "kind": status})
        if update_available(name, entry, args.global_):
            changes.append({"name": name, "kind": "update"})
    if args.json:
        print(json.dumps({"updates": changes}, ensure_ascii=False))
    else:
        for change in changes:
            print(f"{change['kind']:<9} {change['name']}")
        if not changes:
            print("all skills up to date")
    return 1 if changes else 0


def restore_entry(name, entry, global_, force=False, frozen=False, dry_run=False,
                  agents_override=None):
    validate_relative_skill_path(entry.get("skillPath"))
    agents = agents_override or lock_agents(entry, global_)
    copy_mode = entry.get("installMode") == "copy"
    canonical = canonical_dir(name, global_)
    intact = canonical.exists() and hash_tree(canonical) == entry.get("computedHash")
    missing_targets = [a for a in agents if not (agent_dir(a, global_) / name).exists()]
    if not force and intact and not missing_targets:
        return "unchanged"
    if dry_run:
        return "restore"

    if intact and not force:
        # Canonical content is fine; only recreate missing agent links/copies.
        install_skill_tree(canonical, name, agents, global_, copy_mode, entry["source"],
                           entry.get("sourceType", "local"), skill_path=entry.get("skillPath"),
                           commit=entry.get("commit"), overwrite=True)
        if frozen:
            lock = load_lock(global_)
            lock["skills"][name] = entry
            save_lock(lock, global_)
        return "linked"

    temp_clone = None
    try:
        if entry.get("sourceType") == "git":
            temp_clone = clone_git(normalize_source(entry["source"]), entry.get("commit"))
            source_dir = git_source_dir(temp_clone, entry)
            commit = entry.get("commit")
        else:
            source_dir = entry_source_dir(entry)
            commit = None
        if not source_dir.exists():
            raise ToolError(f"{name}: source missing: {source_dir}")
        if frozen and hash_tree(source_dir) != entry.get("computedHash"):
            raise ToolError(f"{name}: source hash does not match the frozen lock")
        install_skill_tree(source_dir, name, agents, global_, copy_mode, entry["source"],
                           entry.get("sourceType", "local"), skill_path=entry.get("skillPath"),
                           commit=commit, overwrite=True)
        if frozen:
            # install_skill_tree rewrote the same entry; restore the original bytes-level intent.
            lock = load_lock(global_)
            lock["skills"][name] = entry
            save_lock(lock, global_)
        return "restored"
    finally:
        if temp_clone:
            shutil.rmtree(temp_clone, ignore_errors=True)


def cmd_update(args):
    lock = load_lock(args.global_)
    for name in args.names:
        safe_child(project_root(), name)
    names = args.names or sorted(lock["skills"])
    unknown = [n for n in names if n not in lock["skills"]]
    if unknown:
        raise ToolError(f"not tracked by lock: {', '.join(unknown)}")
    output = []
    for name in names:
        entry = lock["skills"][name]
        if entry.get("sourceType") == "git":
            temp_clone = clone_git(normalize_source(entry["source"]))
            try:
                source_dir = git_source_dir(temp_clone, entry)
                commit = run_git(["rev-parse", "HEAD"], cwd=temp_clone)
                install_skill_tree(source_dir, name, lock_agents(entry, args.global_),
                                   args.global_, entry.get("installMode") == "copy", entry["source"], "git",
                                   skill_path=entry.get("skillPath"), commit=commit, overwrite=True)
            finally:
                shutil.rmtree(temp_clone, ignore_errors=True)
        else:
            source_dir = entry_source_dir(entry)
            if not source_dir.exists():
                raise ToolError(f"{name}: source missing: {source_dir}")
            install_skill_tree(source_dir, name, lock_agents(entry, args.global_),
                               args.global_, entry.get("installMode") == "copy", entry["source"], "local",
                               overwrite=True)
        output.append({"name": name, "status": "updated"})
        if not args.json:
            print(f"updated {name}")
    if args.json:
        print(json.dumps({"updated": output}, ensure_ascii=False))
    return 0


def cmd_remove(args):
    lock = load_lock(args.global_)
    names = list(args.names)
    if args.all:
        names = sorted(lock["skills"])
    if not names and not args.all:
        raise ToolError("name a skill, or use --all for lock-tracked skills")
    agents = selected_agents(args.agent, args.global_, fallback=list(AGENTS))
    installed = scan_installed(agents, args.global_)

    plan, skipped, missing = [], [], []
    for name in names:
        safe_child(project_root(), name)
        entry = lock["skills"].get(name)
        if args.all and not entry:
            skipped.append(name)
            continue
        row = installed.get(name)
        if not entry and not row:
            missing.append(name)
            continue
        if args.agent:
            targets = set(agents)
        elif entry:
            targets = set(lock_agents(entry, args.global_))
        else:
            targets = set(row["agents"])
        plan.append((name, entry, targets))

    if not plan:
        for name in missing:
            print(f"not installed: {name}", file=sys.stderr)
        if args.json:
            print(json.dumps({"removed": [], "skipped": skipped, "missing": missing}))
        return 1 if missing else 0
    if not args.yes and not sys.stdin.isatty():
        raise ToolError("refusing to remove without -y in a non-interactive session")

    removed = []
    for name, entry, targets in plan:
        for agent in targets:
            try:
                remove_path(agent_dir(agent, args.global_) / name)
            except ToolError:
                continue
        remove_path(canonical_dir(name, args.global_))
        if entry:
            del lock["skills"][name]
        removed.append(name)
    save_lock(lock, args.global_)
    if args.json:
        print(json.dumps({"removed": removed, "skipped": skipped, "missing": missing}, ensure_ascii=False))
    else:
        for name in removed:
            print(f"removed {name}")
        for name in skipped:
            print(f"skipped untracked {name}")
        for name in missing:
            print(f"not installed {name}")
    return 0 if not missing else 1


def cmd_install_restore(args):
    lock = load_lock(args.global_)
    if not lock["skills"]:
        raise ToolError("no skills recorded in the lock file")
    results = []
    for name, entry in sorted(lock["skills"].items()):
        override = selected_agents(args.agent, args.global_) if args.agent else None
        status = restore_entry(name, entry, args.global_, force=args.force,
                                frozen=args.frozen_lockfile, dry_run=args.dry_run,
                                agents_override=override)
        results.append({"name": name, "status": status})
        if not args.json:
            print(f"{status:<9} {name}")
    if args.json:
        print(json.dumps({"skills": results}, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------------------
# Registry search and agent list
# ---------------------------------------------------------------------------

def cmd_find(args):
    if not args.query:
        raise ToolError("a search query is required")
    base = os.environ.get("SKILLS_API_URL", "https://skills.sh").rstrip("/")
    params = urllib.parse.urlencode({"q": args.query, **({"owner": args.owner} if args.owner else {})})
    request = urllib.request.Request(f"{base}/api/search?{params}", headers={"User-Agent": "skill-tool"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ToolError("search response exceeds 2 MiB")
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"search failed: {exc}")
    skills = data.get("skills", [])[:args.limit]
    rows = [{"name": s.get("name", ""), "source": s.get("source", ""),
             "installs": s.get("installs", 0),
             "url": f"https://skills.sh/{s.get('id', '')}"} for s in skills]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False))
    else:
        for row in rows:
            print(f"{row['name']:<28} {row['source']:<45} {row['installs']:>8}")
        if not rows:
            print("no skills found")
    return 0


def cmd_agents(args):
    rows = [{"name": name, "project": paths[0], "global": paths[1]} for name, paths in sorted(AGENTS.items())]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False))
    else:
        for row in rows:
            print(f"{row['name']:<20} {row['project']:<38} {row['global'] or '-'}")
    return 0


# ---------------------------------------------------------------------------
# Init and validation commands
# ---------------------------------------------------------------------------

def title_of(name):
    return " ".join(w.capitalize() for w in re.split(r"[-_.]", name))


def cmd_init(args):
    if not NAME_RE.match(args.name):
        raise ToolError(f"invalid name {args.name!r}; use lowercase letters, digits, hyphens")
    dest = Path(args.root) / args.name
    if (dest / "SKILL.md").exists():
        raise ToolError(f"{dest}/SKILL.md already exists")
    dest.mkdir(parents=True, exist_ok=True)
    template = DISCIPLINE if args.kind == "discipline" else TECHNIQUE
    (dest / "SKILL.md").write_text(template.format(name=args.name, title=title_of(args.name)),
                                   encoding="utf-8")
    print(f"created {dest / 'SKILL.md'}")
    print(f"next: replace placeholders, then run `skill_tool.py validate {dest}`")
    return 0


def cmd_validate(args):
    path = Path(args.path)
    if not path.exists():
        raise ToolError(f"no such path: {path}")
    errors, warnings = check_skill(path)
    lines = len((path / "SKILL.md").read_text(encoding="utf-8").splitlines()) \
        if (path / "SKILL.md").is_file() else 0
    result = {"ok": not errors, "skill": str(path), "lines": lines,
              "errors": errors, "warnings": warnings}
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for item in errors:
            print(f"FAIL {item}")
        for item in warnings:
            print(f"WARN {item}")
        if not errors:
            print(f"ok   {path} ({lines} lines, {len(warnings)} warnings)")
    return 0 if not errors else 1


def cmd_add(args):
    agents = selected_agents(args.agent, args.global_,
                             fallback=list(AGENTS) if args.all else None)
    selectors = args.skill or (["*"] if args.all else None)
    add_source(args.source, agents, args.global_, args.copy, selectors=selectors,
               force=args.force, json_out=args.json, list_only=args.list)
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def add_scope_flags(parser, names=False):
    if names:
        parser.add_argument("names", nargs="*")
    parser.add_argument("-g", "--global", dest="global_", action="store_true", help="use the user scope")
    parser.add_argument("-a", "--agent", action="append", help="target agent; repeat or use '*'")
    parser.add_argument("--json", action="store_true")


def build_parser():
    parser = argparse.ArgumentParser(prog="skill_tool", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create a SKILL.md template")
    p.add_argument("name")
    p.add_argument("--root", default=".")
    p.add_argument("--kind", choices=["technique", "discipline"], default="technique")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("validate", aliases=["lint"], help="validate skill structure and links")
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("add", help="install a local skill directory or Git repository")
    p.add_argument("source")
    p.add_argument("-s", "--skill", action="append", help="select skill name/glob; repeatable")
    p.add_argument("--copy", action="store_true", help="copy instead of symlinking agent targets")
    p.add_argument("-l", "--list", action="store_true", help="list skills in the source without installing")
    p.add_argument("--all", action="store_true", help="select every skill and every compatible agent")
    p.add_argument("-y", "--yes", action="store_true", help="accepted for non-interactive compatibility")
    p.add_argument("--force", action="store_true")
    p.add_argument("-g", "--global", dest="global_", action="store_true")
    p.add_argument("-a", "--agent", action="append")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("list", aliases=["ls"], help="list installed skills")
    add_scope_flags(p)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("check", help="check local modifications and upstream updates")
    add_scope_flags(p, names=True)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("update", help="reinstall from recorded sources")
    add_scope_flags(p, names=True)
    p.set_defaults(func=cmd_update)

    p = sub.add_parser("remove", aliases=["rm"], help="remove installed skills")
    add_scope_flags(p, names=True)
    p.add_argument("--all", action="store_true", help="remove all lock-tracked skills")
    p.add_argument("-y", "--yes", action="store_true")
    p.set_defaults(func=cmd_remove)

    p = sub.add_parser("install", aliases=["i"], help="restore from the lock, or add a source")
    p.add_argument("source", nargs="?", help="optional source; behaves like `add`")
    p.add_argument("-s", "--skill", action="append")
    p.add_argument("--copy", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--frozen-lockfile", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force", action="store_true")
    add_scope_flags(p)
    p.set_defaults(func=cmd_install_restore)

    p = sub.add_parser("find", help="search the skills.sh registry")
    p.add_argument("query", nargs="?")
    p.add_argument("--owner")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_find)

    p = sub.add_parser("agents", help="list supported agent directories")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_agents)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "install" and getattr(args, "source", None):
            return cmd_add(argparse.Namespace(
                source=args.source, skill=args.skill, copy=args.copy, all=args.all,
                force=args.force, global_=args.global_, agent=args.agent,
                json=args.json, list=False))
        return args.func(args)
    except ToolError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
