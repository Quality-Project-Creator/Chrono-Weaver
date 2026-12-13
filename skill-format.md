# Skill Format

The portable shape an Agent Skills-compatible coding agent reads, and the writing rules that decide whether a future session finds and uses it. Host-specific directories and fields are adapters, not the default.

**Load this reference when:** you are authoring a new `SKILL.md`, choosing its frontmatter, deciding whether to split content into supporting files, or a validation error mentions name, description, links, or layout.

`<chrono-weaver-dir>` means the directory containing Chrono-Weaver's own `SKILL.md` and `scripts/`.

## Contents

- [Minimal Valid Skill](#minimal-valid-skill)
- [Frontmatter](#frontmatter)
- [Description Rules](#description-rules)
- [Directory Layout](#directory-layout)
- [Skill Types and Body Shape](#skill-types-and-body-shape)
- [Progressive Disclosure](#progressive-disclosure)
- [Validation](#validation)
- [Portability Checklist](#portability-checklist)
- [Multi-Agent Lifecycle](#multi-agent-lifecycle)

## Minimal Valid Skill

```
.agents/skills/<skill-name>/
  SKILL.md
```

`.agents/skills/` is the vendor-neutral project location used by the shared Agent Skills convention. Many hosts also read their own directory — `.claude/skills/`, `.trae/skills/`, `.cursor/skills/`, and others. Run `skill_tool.py agents` for the full project/global table, or pass `-a <host>` to `add`; the same `SKILL.md` applies everywhere.

```markdown
---
name: skill-name
description: Use when <specific triggers, symptoms, and contexts>
---

# Skill Title

<Instructions.>
```

That is the whole requirement. Everything below improves discovery, reliability, or token cost — add it only when the method needs it.

## Frontmatter

| Field | Required | Rule |
|---|---|---|
| `name` | yes | Lowercase letters, digits, single hyphens; ≤ 64 chars; equal to the directory name. Some hosts are lenient with existing names, but the Agent Skills specification and cross-platform loaders are not — follow this for portability. |
| `description` | yes | **One single line**, 1–1024 chars. Most host skill lists show the first ~200 chars, so put the trigger early. Do not use a folded `>` or block `|` scalar: some indexers store the literal `>` as the description. |
| `license`, `compatibility`, `metadata`, `allowed-tools` | no | Spec-level optional fields. Hosts may ignore unknown fields; omit them unless every intended loader supports them or the target host documents them. Runtime requirements can go in `compatibility` (≤ 500 chars) for spec-compatible loaders. |

Host-specific fields such as `mode`, `context`, `skills`, `custom-tools`, or `allowed-tools` as a tool whitelist are **not portable**. Add them only when the target host's own documentation requires them; never assume another agent honors them, and never add `mode: agent` to an ordinary process skill unless the user explicitly requested that host's subagent/avatar form.

## Description Rules

The description decides **whether the skill loads**. The body decides **what the agent does after that**.

- Start with `Use when ...` and name concrete situations, symptoms, error strings, tools, or user phrases.
- Write in the third person. It is injected into the session's skill list.
- State triggers only. **Never summarize the workflow.** A description like "dispatches a subagent per task with review between tasks" lets the agent follow the one-line summary and skip the two-stage review in the body.
- Add an outcome/stance tail after ` - ` only when it changes selection ("... before committing", "... requires evidence before success claims").
- Cover synonyms the user actually says: "flaky / intermittent / race condition", "cleanup / teardown", "turn this into a skill / remember this".
- Add negative triggers when the skill overfires: name the adjacent task it must lose to.

```yaml
# ❌ BAD: workflow summary — the agent follows this and skips the body
description: Use when tests are flaky - poll for the condition, then re-run the suite

# ❌ BAD: vague and first person
description: I help with async tests when they fail sometimes

# ✅ GOOD: symptoms only
description: Use when tests pass and fail inconsistently, hang, or depend on timing

# ✅ GOOD: explicit user phrases for a capture skill
description: Use when creating or improving a skill, or when the user says "turn this into a skill" or "remember this for next time"
```

## Directory Layout

```
<agent-skill-root>/skill-name/
  SKILL.md                 # required: trigger, workflow, contract
  skill-format.md          # heavy reference: read on demand
  scripts/
    <verb>-<object>.py     # executable tool: run, do not paste into context
  references/              # optional; keep one level below SKILL.md
    ...
  assets/                  # templates and output artifacts, not instructions
```

`<agent-skill-root>` is `.agents/skills` for the neutral/shared target, or the selected host's project/global skill directory from `agents`.

**Repository-root layout:** a skill repository may place `SKILL.md`, references, and `scripts/` directly at its root. The validator permits the Git repository directory name to differ from `name` when `.git/` is present. `add .` excludes `.git/`, host adapter directories, `.agents/`, caches, and `skills-lock.json` so a root source cannot recursively package its own install state. For a workspace that also contains unrelated projects, keep the skill in its own directory instead; the root layout is for a repository whose content is the skill.

- Keep references **one level deep** from `SKILL.md`. Do not chain `A.md → B.md → C.md`; an agent that reads only the first file never reaches the third.
- Link every supporting file from `SKILL.md` with a relative Markdown link and a **read-this-when** cue: `[cli-contract.md](cli-contract.md) - Read this when the method ships a command-line tool.`
- Do **not** put a second `README.md`, `CHANGELOG.md`, `INSTALLATION_GUIDE.md`, creation logs, or test transcripts inside an installed skill directory. A skill repository may use its root `README.md` as the repository landing page; Git history is the changelog.
- Never use `@path/to/file` links: they force-load the file and burn context before it is needed.

## Skill Types and Body Shape

| Type | Teaches | Body emphasis | Proof |
|---|---|---|---|
| **Technique** | How to do one kind of work | Preconditions, ordered steps, one complete example, gotchas, proof command | Replay on a new case + variation |
| **Pattern** | How to think about a class of problems | Recognition signals, when NOT to apply, trade-offs, counter-examples | Recognition + counter-example probes |
| **Reference** | Where to find facts and how to use them | Scope, lookup order, exact syntax/API tables, edge cases | Retrieval + application test: ask a real question, then use the answer |
| **Discipline** | A rule the agent must not rationalize away | Iron Law, explicit forbidden workarounds, rationalization table, red flags | Pressure scenarios; see [verifying-a-skill.md](verifying-a-skill.md) |

A usable default skeleton for a technique or discipline is generated by:

```bash
python3 <chrono-weaver-dir>/scripts/skill_tool.py init <name> \
  --root /tmp/chrono-weaver-drafts --kind technique   # or discipline
```

For a reference skill, use:

```markdown
# <Reference Title>

**Load this reference when:** <which question or task needs these facts>

## Contents
- ...

## <Lookup section>
| Field / command | Meaning | Example |
|---|---|---|

## Gotchas
- <The misunderstanding that produces wrong answers>
```

Do not force a reference skill into the process-skill skeleton. Its job is retrieval: put the decision table or command map first, and keep prose out of lookup paths.

## Progressive Disclosure

The loader sees the description at session start, the body when the skill is invoked, and supporting files only when the agent reads them. Budget accordingly.

| Content size | Where it goes |
|---|---|
| Trigger, core principle, workflow, routing, proof | `SKILL.md` |
| Principles and code patterns under ~50 lines | Inline in `SKILL.md` |
| Reference material over ~100 lines (API tables, exhaustive command maps) | A linked `.md` file with a table of contents |
| Deterministic repeated logic | `scripts/`, executed rather than re-derived |

- Keep `SKILL.md` under **500 lines**; aim far lower. Superpowers' stated ideal is under 500 words for ordinary skills, though its own files run longer — treat 500 lines as the hard ceiling and every repeated paragraph as a candidate for deletion.
- One excellent, complete, runnable example beats one example in five languages.
- State the command, expected output shape, exit-code meanings, and failure path for any shipped tool. Do not dump every flag into `SKILL.md`; point to `--help`.

## Validation

```bash
python3 <chrono-weaver-dir>/scripts/skill_tool.py validate <skill-dir>
python3 <chrono-weaver-dir>/scripts/skill_tool.py validate <skill-dir> --json
```

`validate` verifies: `SKILL.md` exists, name syntax, single-line description, description length warnings, line-count warning, placeholders, and relative file links in every bundled Markdown file (code examples ignored). It cannot judge whether the method is correct — that is what [verifying-a-skill.md](verifying-a-skill.md) is for.

## Portability Checklist

Run this before publishing a skill that claims to work across agents:

- [ ] The minimal layout and default install target are `.agents/skills/<name>/`, not one vendor's directory.
- [ ] Every vendor path appears only as an optional `-a <host>` adapter or an explicitly labeled example.
- [ ] Instructions say "the host's skill list", "fresh subagent or new session", and "project instruction file" instead of requiring one vendor's tool names.
- [ ] Frontmatter uses only portable fields; host-specific fields are isolated and marked optional.
- [ ] The description contains the words a user would actually say: create/add/improve skill, "turn this into a skill", `skill-creator`, `SKILL.md`, relevant host names, and the problem's symptoms.
- [ ] Commands use `python3` and stdlib-only scripts, or declare their runtime requirements; no shell-specific flag is presented as universal without a portability note.
- [ ] Supporting-file links are relative and one level deep; no `@`-force-load links.
- [ ] Verify once with the shared target and once with a vendor adapter (`-a claude-code`, `-a trae`, ...), using `--json` where supported.

Audit leftover assumptions directly:

```bash
grep -nEi 'trae|claude|codex|cursor|gemini|copilot|TodoWrite|Skill tool|future Claude' \
  SKILL.md *.md scripts/*.py
```

For every hit, ask: **is this a required default, or an optional adapter/example?** If it is a requirement, rewrite it in neutral terms or gate it behind host detection. Vendor names in the agent catalog and adapter tests are expected; vendor names in the main workflow are not.

## Multi-Agent Lifecycle

`skill_tool.py` implements the local core of the Vercel `skills` CLI in Python, with no third-party packages. It supports the neutral `shared` target plus every adapter listed by `agents`; vendor paths follow `vercel-labs/skills/docs/agents.md`. `init` creates `./<name>/` unless `--root` is given. `add` defaults to project scope and the shared `.agents/skills` target; `-g` uses global directories and `-a <host>` adds a vendor-specific target.

```bash
# Discover and install from a local folder or Git repository
python3 <chrono-weaver-dir>/scripts/skill_tool.py add <source> --list
python3 <chrono-weaver-dir>/scripts/skill_tool.py add <source> -s <name> --copy
python3 <chrono-weaver-dir>/scripts/skill_tool.py add owner/repo --skill '*' -a claude-code -y

# Inspect and maintain
python3 <chrono-weaver-dir>/scripts/skill_tool.py list
python3 <chrono-weaver-dir>/scripts/skill_tool.py list -a shared --json
python3 <chrono-weaver-dir>/scripts/skill_tool.py check          # exit 1 if updates/local changes exist
python3 <chrono-weaver-dir>/scripts/skill_tool.py update [name...]
python3 <chrono-weaver-dir>/scripts/skill_tool.py remove <name> -y
python3 <chrono-weaver-dir>/scripts/skill_tool.py install        # restore from skills-lock.json
python3 <chrono-weaver-dir>/scripts/skill_tool.py install --frozen-lockfile
python3 <chrono-weaver-dir>/scripts/skill_tool.py find "<query>"
python3 <chrono-weaver-dir>/scripts/skill_tool.py agents
```

- Canonical project copies live in `.agents/skills/<name>` and are symlinked into each agent by default; `--copy` makes independent copies. Global canonical copies live in `~/.agents/skills/`.
- `skills-lock.json` (project) or `~/.agents/.skill-lock.json` (global) records `source`, `sourceType`, `skillPath`, `commit`, `agents`, `installMode`, and a v2 `computedHash`. The hash matches the documented Vercel algorithm and its test vectors.
- `list` reports `tracked`, `modified`, `untracked`, or `missing`. `check` is read-only and exits 1 on changes, making it usable in CI. `update` reinstalls from the recorded local path or Git commit tip.
- `remove --all` deletes only lock-tracked skills; hand-written untracked skills are skipped.
- Names and `skillPath` values are validated against traversal; symlinks inside a source skill are rejected rather than followed; URL credentials are stripped before a source is written to the lock. Unknown lock fields are preserved.
- `find` searches `skills.sh`; set `SKILLS_API_URL` to override the registry base. Registry security audits, npm sync, and launching an agent via `use` are out of scope for this single file.

After changing `skill_tool.py`, run its dependency-free lifecycle test:

```bash
python3 <chrono-weaver-dir>/scripts/test_skill_tool.py
```
