# Skill Format

The exact shape a Trae skill must have, and the writing rules that decide whether a future session finds and reads it.

**Load this reference when:** you are authoring a new `SKILL.md`, choosing its frontmatter, deciding whether to split content into supporting files, or a validation error mentions name, description, links, or layout.

## Contents

- [Minimal Valid Skill](#minimal-valid-skill)
- [Frontmatter](#frontmatter)
- [Description Rules](#description-rules)
- [Directory Layout](#directory-layout)
- [Skill Types and Body Shape](#skill-types-and-body-shape)
- [Progressive Disclosure](#progressive-disclosure)
- [Validation](#validation)

## Minimal Valid Skill

```
.trae/skills/<skill-name>/
  SKILL.md
```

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
| `name` | yes | Lowercase letters, digits, single hyphens; ≤ 64 chars; equal to the directory name. Trae is lenient with existing names, but the Agent Skills spec and cross-platform loaders are not — follow this. |
| `description` | yes | **One single line**, 1–1024 chars. Trae displays it best under ~200 chars. Do not use a folded `>` or block `|` scalar: some indexers store the literal `>` as the description. |
| `license`, `compatibility`, `metadata`, `allowed-tools` | no | Spec-level optional fields. Trae may ignore unknown fields; omit them unless the target harness documents support. Runtime requirements can go in `compatibility` (≤ 500 chars) for spec-compatible loaders. |

Trae-only avatar fields (`mode`, `context`, `skills`, `custom-tools`, `allowed-tools` as a whitelist) belong to autonomous subagent personas, not ordinary process skills. Do not add `mode: agent` unless the user explicitly asked for an avatar/subagent.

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
skill-name/
  SKILL.md                 # required: trigger, workflow, contract
  skill-format.md          # heavy reference: read on demand
  scripts/
    <verb>-<object>.py     # executable tool: run, do not paste into context
  references/              # optional only if the harness convention uses it
    ...
  assets/                  # templates and output artifacts, not instructions
```

- Keep references **one level deep** from `SKILL.md`. Do not chain `A.md → B.md → C.md`; an agent that reads only the first file never reaches the third.
- Link every supporting file from `SKILL.md` with a relative Markdown link and a **read-this-when** cue: `[cli-contract.md](cli-contract.md) - Read this when the method ships a command-line tool.`
- Do **not** put `README.md`, `CHANGELOG.md`, `INSTALLATION_GUIDE.md`, creation logs, or test transcripts inside the skill. Git history is the changelog; those belong outside the deliverable.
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
python3 scripts/skill_tool.py init <name> --kind technique   # or discipline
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
python3 <chrono-weaver-dir>/scripts/skill_tool.py check <skill-dir>          # exit 1 on errors
python3 <chrono-weaver-dir>/scripts/skill_tool.py check <skill-dir> --json   # machine-readable
```

`check` verifies: `SKILL.md` exists, name syntax, single-line description, description length warnings, line-count warning, and relative file links in every bundled Markdown file (code examples ignored). It cannot judge whether the method is correct — that is what [verifying-a-skill.md](verifying-a-skill.md) is for.

Install the whole directory tree (including `scripts/`) with:

```bash
python3 <chrono-weaver-dir>/scripts/skill_tool.py install <draft-dir> [--root .trae/skills]
```

The installer validates first, derives the destination from `name`, copies recursively, and reports files that exist only in the installed copy instead of deleting them silently.

After changing `skill_tool.py`, run its one dependency-free check:

```bash
python3 <chrono-weaver-dir>/scripts/test_skill_tool.py
```
