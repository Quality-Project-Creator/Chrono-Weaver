#!/usr/bin/env python3
"""skill_tool - scaffold, validate, and install a Trae / Agent Skills skill.

Usage:
  skill_tool.py init <name> [--root DIR] [--kind technique|discipline]
  skill_tool.py check <skill-dir-or-SKILL.md> [--json]
  skill_tool.py install <draft-dir> [--root DIR] [--json]

Exit: 0 success or all checks pass | 1 validation failed | 2 usage or input error.
Zero third-party dependencies.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(([^)]+)\)")
IGNORE = {"__pycache__", ".git", ".DS_Store"}
MAX_BODY_LINES = 500
DESC_DISPLAY = 200
DESC_HARD = 1024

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


def title_of(name):
    return " ".join(w.capitalize() for w in name.split("-"))


def strip_code(text):
    """Remove fenced and inline code so examples are not scanned as links."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`]*`", "", text)


def parse_frontmatter(text):
    """Return (fields, errors). Only single-line scalar fields are accepted."""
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
    """Validate one skill directory or SKILL.md. Returns (errors, warnings)."""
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
    if name and root.name != name:
        warnings.append(f"directory is {root.name!r}; spec requires it to match name {name!r} "
                        f"(install will place it at <root>/{name})")

    desc = fields.get("description", "")
    if not desc:
        errors.append("frontmatter has no single-line `description` "
                      "(a folded `>` or `|` block is not accepted here)")
    elif desc in {">", "|", ">-", "|-"}:
        errors.append("`description` is a block scalar; write it on one line")
    elif len(desc) > DESC_HARD:
        errors.append(f"`description` is {len(desc)} chars; hard limit is {DESC_HARD}")
    elif len(desc) > DESC_DISPLAY:
        warnings.append(f"`description` is {len(desc)} chars; Trae displays it best under {DESC_DISPLAY}")

    body_lines = len(text.splitlines())
    if body_lines > MAX_BODY_LINES:
        warnings.append(f"SKILL.md is {body_lines} lines; recommended maximum is {MAX_BODY_LINES}")

    if re.search(r"<(?:specific |What |Symptom|Action|The |ONE |another |Excuses?)[^>\n]{0,80}>",
                 strip_code(text)):
        warnings.append("template placeholder remains outside code examples; replace it before install")

    docs = [skill_md] + [
        p for p in sorted(root.rglob("*.md"))
        if p.resolve() != skill_md.resolve() and not any(part in IGNORE for part in p.parts)
    ]
    for doc in docs:
        doc_text = text if doc.resolve() == skill_md.resolve() else doc.read_text(encoding="utf-8")
        for target in LINK_RE.findall(strip_code(doc_text)):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            if rel and not (doc.parent / rel).exists():
                where = doc.relative_to(root) if doc != skill_md else "SKILL.md"
                errors.append(f"broken relative link in {where}: {target}")

    for extra in ("README.md", "CHANGELOG.md", "INSTALLATION_GUIDE.md"):
        if (root / extra).exists():
            warnings.append(f"{extra} inside the skill; keep process docs out of the skill directory")

    return errors, warnings


def emit(result, as_json):
    if as_json:
        print(json.dumps(result, ensure_ascii=False))
        return
    for item in result.get("errors", []):
        print(f"FAIL {item}")
    for item in result.get("warnings", []):
        print(f"WARN {item}")
    if result.get("ok"):
        print(f"ok   {result['skill']} ({result.get('lines', '?')} lines, "
              f"{len(result.get('warnings', []))} warnings)")


def cmd_init(args):
    if not NAME_RE.match(args.name):
        print(f"error: invalid name {args.name!r}; use lowercase letters, digits, hyphens", file=sys.stderr)
        return 2
    root = Path(args.root)
    dest = root / args.name
    if (dest / "SKILL.md").exists():
        print(f"error: {dest}/SKILL.md already exists; edit it or run `check`", file=sys.stderr)
        return 2
    dest.mkdir(parents=True, exist_ok=True)
    template = DISCIPLINE if args.kind == "discipline" else TECHNIQUE
    (dest / "SKILL.md").write_text(template.format(name=args.name, title=title_of(args.name)),
                                   encoding="utf-8")
    print(f"created {dest / 'SKILL.md'} ({args.kind} template)")
    print("Next: replace every <placeholder>, then run `skill_tool.py check " + str(dest) + "`.")
    return 0


def cmd_check(args):
    path = Path(args.path)
    if not path.exists():
        print(f"error: no such path: {path}", file=sys.stderr)
        return 2
    errors, warnings = check_skill(path)
    lines = len((path / "SKILL.md").read_text(encoding="utf-8").splitlines()) \
        if (path / "SKILL.md").is_file() else 0
    result = {"ok": not errors, "skill": str(path), "lines": lines,
              "errors": errors, "warnings": warnings}
    emit(result, args.json)
    return 0 if not errors else 1


def cmd_install(args):
    src = Path(args.draft_dir)
    if not (src / "SKILL.md").is_file():
        print(f"error: {src}/SKILL.md not found", file=sys.stderr)
        return 2
    errors, warnings = check_skill(src)
    if errors:
        emit({"ok": False, "skill": str(src), "errors": errors, "warnings": warnings}, args.json)
        print("install aborted: fix the validation errors first", file=sys.stderr)
        return 1

    fields, _ = parse_frontmatter((src / "SKILL.md").read_text(encoding="utf-8"))
    name = fields["name"]
    dest = Path(args.root) / name
    if src.resolve() == dest.resolve():
        print(f"ok   already installed at {dest}")
        return 0

    def ignore(dir_path, names):
        return [n for n in names if n in IGNORE or n.endswith(".pyc")]

    if dest.exists():
        src_files = {str(p.relative_to(src)) for p in src.rglob("*") if p.is_file()}
        orphans = sorted(str(p.relative_to(dest)) for p in dest.rglob("*")
                         if p.is_file() and str(p.relative_to(dest)) not in src_files
                         and not any(part in IGNORE for part in p.parts))
        if orphans:
            warnings.append("files already installed but absent from the draft (left in place): "
                             + ", ".join(orphans))

    shutil.copytree(src, dest, dirs_exist_ok=True, ignore=ignore)
    errors, check_warnings = check_skill(dest)
    warnings += check_warnings
    if errors:
        emit({"ok": False, "skill": str(dest), "errors": errors, "warnings": warnings}, args.json)
        return 1

    copied = sorted(str(p.relative_to(dest)) for p in dest.rglob("*")
                    if p.is_file() and not any(part in IGNORE for part in p.parts))
    result = {"ok": True, "skill": str(dest), "name": name,
              "files": copied, "errors": [], "warnings": warnings}
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for f in copied:
            print(f"installed {f}")
        print(f"ok   {name} -> {dest} ({len(copied)} files, {len(warnings)} warnings)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="skill_tool",
                                     description="Scaffold, validate, and install a skill.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="create a SKILL.md skeleton")
    p_init.add_argument("name")
    p_init.add_argument("--root", default=".trae/skills")
    p_init.add_argument("--kind", choices=["technique", "discipline"], default="technique")
    p_init.set_defaults(func=cmd_init)

    p_check = sub.add_parser("check", help="validate one skill directory or SKILL.md")
    p_check.add_argument("path")
    p_check.add_argument("--json", action="store_true")
    p_check.set_defaults(func=cmd_check)

    p_install = sub.add_parser("install", help="validate a draft and copy the whole skill tree into <root>/<name>")
    p_install.add_argument("draft_dir")
    p_install.add_argument("--root", default=".trae/skills")
    p_install.add_argument("--json", action="store_true")
    p_install.set_defaults(func=cmd_install)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
