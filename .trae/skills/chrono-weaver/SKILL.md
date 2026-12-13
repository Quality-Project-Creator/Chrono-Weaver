---
name: chrono-weaver
description: Use when creating, improving, or installing a skill - "turn this into a skill", skill-creator, SKILL.md, AGENTS.md, Claude Code/Codex/Cursor skills, or CLI extraction
---

# Chrono-Weaver

## Overview

Turn proven methods into skills a future session can find and run. Three entries: **Harvest** a method that already worked, **Author** a new skill from an explicit request or a body of reference material, **Improve** an existing skill that failed or stopped triggering. When repeated deterministic operations are part of the method, shape them as a CLI tool bundled with the skill.

**Core principle:** A skill is a trigger plus a verified method — not a record of what happened, and not documentation that restates what a fresh agent already knows.

**A draft is not a skill until a fresh session can find it and apply it.**

**Announce at start:** "I'm using chrono-weaver to harvest / author / improve this skill."

## The Iron Law

```
NO SKILL WITHOUT A CHECK THAT A FRESH SESSION CAN FIND AND APPLY IT
```

Wrote the draft before checking the gap? Keep it outside the live skill directory until the check exists.

**No exceptions:**
- Don't install because "it is obviously clear"
- Don't skip the Harvest baseline because you watched the run work
- Don't skip retrieval testing for a reference skill — "it is just docs" is the same excuse
- Don't ship an improvement without replaying the failure it fixes
- "Just a small addition" and "only a description tweak" are edits; verify the changed behavior
- A half-written file under any live skill root (`.agents/skills/`, `.claude/skills/`, `.trae/skills/`, or the host equivalent) is already a live skill — draft outside it

## When to Use

```dot
digraph when_to_use {
    "Skill work requested" [shape=ellipse];
    "Does an installed skill already own this trigger?" [shape=diamond];
    "Did the method already run successfully?" [shape=diamond];
    "Improve: reproduce and patch the existing skill" [shape=box];
    "Harvest: mine the run and baseline a fresh agent" [shape=box];
    "Author: capture intent, choose type, outline" [shape=box];

    "Skill work requested" -> "Does an installed skill already own this trigger?";
    "Does an installed skill already own this trigger?" -> "Improve: reproduce and patch the existing skill" [label="yes - same trigger"];
    "Does an installed skill already own this trigger?" -> "Did the method already run successfully?" [label="no"];
    "Did the method already run successfully?" -> "Harvest: mine the run and baseline a fresh agent" [label="yes"];
    "Did the method already run successfully?" -> "Author: capture intent, choose type, outline" [label="no - new or reference"];
}
```

**Use when:**
- Your human partner asks to create, add, or improve a skill, or says "turn this into a skill" / "remember this for next time"
- A debugging run, fix, procedure, or throwaway script already worked and should survive the session
- You ran the same sequence a third time, or corrected the same mistake twice
- A fixed or deterministic process contains repeated operations that belong in a CLI program
- A skill never loads, loads on the wrong tasks, gives incomplete steps, or has gone stale

**Do not use this skill to:**
- Run an existing skill — invoke that skill instead of rewriting it
- Move a project-specific convention into a global skill — the project instruction file (`AGENTS.md`, `CLAUDE.md`, or the host equivalent) owns it
- Encode a mechanically enforceable rule as prose — a hook, linter, test, or CI job owns it
- Preserve a one-off story that will never recur — a test, comment, or commit is enough

## The Process

| Path | Entry | Evidence required before Write |
|---|---|---|
| **Harvest** | The method already ran | Traces, routing decision, fresh-agent baseline failure |
| **Author** | Explicit request, or new reference material | Intent answers, overlap check, skill type, outline; baseline gap for techniques when feasible |
| **Improve** | Existing skill misfires or misses a case | Snapshot, reproduced failure on the old version, one-line diagnosis |

All three converge: **Establish the gap → Extract or outline → Shape → Write → Prove → Install.**

### Step 1: Orient

Choose the path and do its first action.

- **Harvest:** reconstruct the run from traces. Read [mining-a-method.md](mining-a-method.md). Check whether an installed skill already covers the trigger — if so, switch to Improve.
- **Author:** answer four intent questions: what should the skill enable; when should it trigger; what output shape or lookup result is expected; what proves it worked. Search the host's available-skill list and run `skill_tool.py list -a '*' --json` (plus `-g` for global skills) for overlap, then choose the type: technique, pattern, reference, or discipline.
- **Improve:** read the existing `SKILL.md` and the reference named by the failure. Copy it to a snapshot outside the workspace, reproduce the exact failure with the old version, and classify it:

| Symptom | Diagnosis | Edit surface |
|---|---|---|
| Never loads, or loads on the wrong request | Trigger/description | `description` keywords and negative triggers |
| Loads but the agent takes a wrong shortcut | Missing rule or gotcha | Procedure, Iron Law, rationalizations |
| Agent cannot find the needed fact | Organization or missing reference | Move content earlier; split or add a lookup file |
| Commands or paths no longer work | Stale content | Replace with verified current steps |
| Works here but misfires next door | Missing boundary | "When NOT to use" and gap examples |
| Two skills fight over one trigger | Overlap | Merge, narrow, or reference by name |

**Artifact:** one sentence: "Path H/A/I; the gap is ___."

**Done when:** you can name the evidence that this skill or edit is needed.

### Step 2: Establish the Gap

**Harvest:** run the gates in [mining-a-method.md](mining-a-method.md) — recurrence, portability, judgment, overlap, verifiability, size. A failed gate is a destination:

| The method is… | Route it to |
|---|---|
| One-off; no recurrence | A test or comment |
| A project convention | The project instruction file (`AGENTS.md` / `CLAUDE.md` / host equivalent) |
| Mechanically enforceable | Hook, linter, or CI |
| A few lines, or already covered | A gotcha in the existing skill |
| Repeated, deterministic, parameterizable | A CLI tool plus its contract |
| Needs judgment, recurs, non-obvious | A skill |

Then dispatch a fresh coding agent with the trigger and no method notes. If it already reaches the end state, do not write a procedure that restates its default behavior — keep only the non-obvious gotcha, or stop. Record the failure and its exact words.

**Author:** an explicit request does not require recurrence evidence, but it still requires the overlap check and a real outline. For a technique, run the same baseline when feasible; if the agent already succeeds, narrow the skill to the missing judgment call rather than writing a tutorial. For a reference skill, collect the actual questions future sessions will ask and the authoritative answers.

**Improve:** keep the old version as the baseline. The edit must target the reproduced failure; do not rewrite working sections just because the style could be nicer.

**Artifact:** the gap statement plus baseline evidence (Harvest/Improve), or the intent and question list (Author).

**Done when:** you can point to a specific failure, missing fact, or user requirement that the draft addresses.

### Step 3: Extract or Outline

**Harvest:** apply the extraction moves:

- Strip the story — dates, filenames, ticket numbers, "we found"
- Name the insight — verb-first, by what the agent does
- Cut to the recurring sub-routine, not the whole task
- Parameterize every concrete value
- Turn the first symptom into the trigger
- State the boundary — when NOT to use it
- Order the steps so each has an observable result
- Capture corrections as gotchas and rationalizations
- Carry the proof command or assertion
- Prune anything a fresh agent would get right anyway

**Author:** choose the shape that matches the type:

| Type | Minimum content |
|---|---|
| Technique | Preconditions, ordered steps, one complete example, gotchas, proof |
| Pattern | Recognition signals, when NOT to apply, trade-offs, counter-examples |
| Reference | Lookup order, tables or command maps, edge cases, authoritative sources |
| Discipline | Iron Law, forbidden workarounds, rationalization table, red flags |

For reference material, put the lookup table before prose. If the request names two types, choose the primary type from the main job and borrow only one element of the other — for example, a technique with a command lookup table. Prefer primary documentation and record versions only where they affect behavior; do not copy time-sensitive claims that will rot.

**Improve:** write the smallest delta that closes the diagnosed gap. Add the failing case as a gotcha, a step, a boundary, or a description symptom — not a new essay.

**Artifact:** an outline or diff where every item maps to the gap.

**Done when:** no section exists merely because it was in the source material.

### Step 4: Shape

| Form | Use when |
|---|---|
| Numbered procedure | The method needs judgment mid-run |
| CLI tool plus a contract | Repeated, deterministic, parameterizable operations |
| Reference/lookup file | Facts, API tables, command maps, or long syntax |
| Gotcha or minimal edit | A few lines, or an existing skill already owns the trigger |

The CLI test: repeated at least three times or in two sessions, same inputs to same outputs, and the agent keeps re-deriving the steps. Read [distilling-to-cli.md](distilling-to-cli.md) before writing the tool. It must ship with an invocation, expected output shape, exit-code meanings, failure path, and a runnable check.

**Artifact:** chosen form and a one-line reason.

**Done when:** the other forms are ruled out explicitly.

### Step 5: Write

Draft **outside every live skill root** — for example `/tmp/chrono-weaver-drafts/<name>/`. For an improvement, copy the existing skill tree into that draft directory so supporting files and `scripts/` survive installation. `<chrono-weaver-dir>` below is the directory containing this `SKILL.md`, wherever the current host installed it.

Scaffold a new skill with this skill's `scripts/skill_tool.py`:

```bash
python3 <chrono-weaver-dir>/scripts/skill_tool.py init <name> \
  --root /tmp/chrono-weaver-drafts --kind technique   # or discipline
```

That creates `/tmp/chrono-weaver-drafts/<name>/SKILL.md`, outside the live directory. For a reference or pattern skill, follow the skeleton in [skill-format.md](skill-format.md).

Frontmatter rules:

- Exactly `name` and `description` for ordinary skills; `name` is lowercase-hyphen and equals the directory name
- `description` is **one line**, starts with `Use when`, names triggers only, stays under ~200 chars for display
- Never use a folded `>` description block

```yaml
# ❌ BAD: summarizes the workflow - the agent follows this instead of reading the body
description: Use when tests are flaky - poll for the condition, then re-run the suite

# ✅ GOOD: triggering conditions only
description: Use when tests pass and fail inconsistently, hang, or depend on timing
```

Budget and structure:

- `SKILL.md` under 500 lines; move reference material over ~100 lines into a linked file with a contents list
- Link every supporting file one level deep with a "read this when" cue; never `@`-link
- One excellent runnable example, not five languages
- No README, CHANGELOG, creation log, or test transcript inside the skill
- See [skill-format.md](skill-format.md) for the full field table, layouts, and type-specific skeletons

Run the structural check before proving behavior:

```bash
python3 <chrono-weaver-dir>/scripts/skill_tool.py validate <draft-dir>
```

**Done when:** `validate` exits 0 and every placeholder is replaced.

### Step 6: Prove

Choose the proof that matches the skill. Read [verifying-a-skill.md](verifying-a-skill.md) for prompts, pressure scenarios, trigger-rate protocol, and the verification record.

| If the skill is… | Minimum proof |
|---|---|
| Harvested technique | Recorded baseline failure addressed; replay; one variation; one gap probe; trigger check |
| Authored technique or pattern | Replay/application or recognition test; one variation or counter-example; trigger check |
| Reference | At least five real questions: the agent finds the right section and applies the answer; plus one near-miss |
| Discipline | Combined-pressure scenario and the rationalization loop |
| An improvement | The old failure now passes; one previous case still passes; trigger check if the description changed |
| Shipping a CLI | Happy path, failure path, usage error, and a repeat run that is safe |

A report of "I followed the skill" is not proof. Use the method's own command, assertion, or observable end state.

**Artifact:** pass/fail/N-A per applicable check, with evidence. N/A requires a reason.

**Done when:** every applicable check passes and no new rationalization appeared. Mark a check N/A only with a concrete reason; if the harness cannot spawn fresh sessions or measure retrieval, say so and get your human partner's explicit approval to install without that evidence. A failure sends you back to Extract or Write.

### Step 7: Install

```bash
python3 <chrono-weaver-dir>/scripts/skill_tool.py validate <draft-dir>
python3 <chrono-weaver-dir>/scripts/skill_tool.py add <draft-dir> --copy
```

`add` validates first and copies the **whole tree** — including `scripts/`. With no `-a`, it installs to the vendor-neutral `.agents/skills/<name>` target. It records the source, agent targets, install mode, and content hash in `skills-lock.json`; project installs keep a canonical copy in `.agents/skills/<name>` and are linked or copied into each selected agent directory. Use `-g` for the user scope and `-a <host>` (repeatable) or `-a '*'` for specific agents. Run `agents` for the shared target and every supported host path.

If the project is a Git repository, review `git status --short` so you know exactly what changed. Commit or push only when your human partner asks. Keep drafts and old-version snapshots outside the workspace; delete them when the work is verified.

**Artifact:** `<target-skill-root>/<name>/` with `SKILL.md`, linked references, and any scripts. The default target is `.agents/skills/<name>/`; a host-specific `-a` selects its documented directory.

**Done when:** `list --json` reports the skill as `tracked`, `validate` passes on the installed copy, and no half-written draft remains in the live directory.

## Quick Reference

| Situation | First move | Before install |
|---|---|---|
| Method just worked | Mine traces; find recurrence | Baseline failure + replay + variation + trigger |
| User asks for a new skill | Answer intent questions; check overlap; choose type | Structural check + type-specific proof |
| Existing skill misses a case | Snapshot and reproduce on the old version | Old failure fixed + one regression case passes |
| Skill never loads / overfires | Test queries, not the body | Description trigger/negative-trigger check |
| Repeated deterministic operation | Apply the CLI test | Tool contract + happy/failure/idempotency runs |
| API or command reference | Collect real lookup questions | Retrieval + application test |

## Common Mistakes

**A skill with no gap**
- **Problem:** It restates default behavior and costs context on every load.
- **Fix:** Baseline or retrieval-test first; keep only the non-obvious delta. An explicit user request still gets the smallest useful skill.

**Narrative survives**
- **Problem:** The skill reads like a session report — one date, one file, one ticket.
- **Fix:** Keep the principle and parameterized steps. Delete the story.

**Description summarizes the workflow**
- **Problem:** A future session follows the one-line summary and skips the body.
- **Fix:** Triggering conditions only. Never the procedure.

**A one-off gets distilled**
- **Problem:** The skill never fires again; the library grows by one dead directory.
- **Fix:** Find a second occurrence or a named class of task, or route it to a test or comment.

**The whole task instead of the sub-routine**
- **Problem:** The skill matches this exact task and nothing else.
- **Fix:** Extract the recurring sub-routine — at least two steps, no overlap with another.

**Concrete values left in**
- **Problem:** A future session copies this run's paths, names, and numbers into a new context.
- **Fix:** Replace every project-specific value with a named parameter; keep one worked example.

**Reference forced into the process skeleton**
- **Problem:** Facts are buried in narrative steps and retrieval fails.
- **Fix:** Put lookup tables, command maps, and edge cases first; test with real questions.

**Improvement becomes a rewrite**
- **Problem:** The fix lands, but sections that worked are restructured and new regressions appear.
- **Fix:** Minimal delta against the reproduced diagnosis; regression-check a previous case.

**No proof step**
- **Problem:** A future session follows the skill and nobody knows whether it worked.
- **Fix:** Carry the failing-then-passing command or an observable end state into the skill.

**Install copies only Markdown**
- **Problem:** `cp *.md` leaves `scripts/` behind; the documented command does not exist.
- **Fix:** Use `skill_tool.py add <draft> --copy`, which copies the entire skill tree.

**Flag dumps in SKILL.md**
- **Problem:** The body bloats and drifts from the tool.
- **Fix:** Keep invocation, output shape, exit codes, and failure path in the skill; point to `--help` for the rest.

**Stale or time-sensitive facts**
- **Problem:** Commands and paths that no longer exist are served with confidence.
- **Fix:** Verify against current sources, version only what changes behavior, and update the skill in the same operation as the code it describes.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I watched it work — that is the baseline" | You are not a fresh agent. Your context holds the method, so your success proves nothing. |
| "The user asked for a skill, so testing is optional" | The request proves intent, not usefulness. Prove the draft can be found and applied. |
| "It is obviously useful, no need to check recurrence" | One run is n=1. Find the second occurrence or the named class, or keep it as a gotcha. |
| "Reference skills are just docs" | Retrieval is their job. Ask real questions and watch a fresh agent find and apply the answer. |
| "I'll write the skill first and test it after" | Tests written after the draft pass immediately. Establish the gap first. |
| "It is only a small edit" | Small edits change trigger and behavior. Replay the failing case and one regression case. |
| "The description should summarize the steps so it is found faster" | A workflow summary is the shortcut a future session takes. The body gets skipped. |
| "I'll keep the draft as reference" | You will adapt it to fit the draft. Keep it outside the live directory until proven. |
| "Every flag belongs in SKILL.md" | Flag dumps drift from the tool. Keep the contract, point to `--help`. |
| "Testing takes longer than writing" | You are shipping instructions no fresh session has ever followed. |

## Red Flags - STOP and Establish the Evidence

- **"I already know this works — I just watched it work"**
- "The method is clear to me, so it will be clear to a future session"
- "I'll write the skill now and test it after"
- "This is too useful to lose — ship it, refine later"
- "It is just a description change; no need to test triggering"
- "Dispatching a fresh agent is expensive"
- "The description can explain the steps"
- "I'll leave the draft in the skill directory for now"
- "One more example in a second language won't hurt"
- "The old skill works most of the time; I will rewrite it from scratch"

**All of these mean: STOP. Establish the missing evidence before installing.**

## Integration

**Supporting files in this directory:**
- [skill-format.md](skill-format.md) - Read this at Write: frontmatter, description rules, layouts, skill types, progressive disclosure, and the validator
- [mining-a-method.md](mining-a-method.md) - Read this at Harvest Steps 1–3: trace sources, the full gate table, and extraction moves
- [distilling-to-cli.md](distilling-to-cli.md) - Read this at Shape when the method may become a CLI: extraction signals, agent-facing contract, implementation, packaging
- [verifying-a-skill.md](verifying-a-skill.md) - Read this at Prove: baseline prompts, replay/variation/gap, retrieval tests, pressure scenarios, improvement regression

**Tool:** `scripts/skill_tool.py` is a dependency-free Python subset of the Vercel `skills` CLI plus `init`: `add`, `list`, `check` (updates), `update`, `remove`, `install` (restore), `find`, `agents`, `validate`, and `init`. Use `--json` for concise machine output. Run `python3 <chrono-weaver-dir>/scripts/skill_tool.py --help`, or read [skill-format.md](skill-format.md), for examples.

**Format baseline:** [skill-format.md](skill-format.md) defines the portable `SKILL.md` contract. If the current host provides a mandatory `skill-creator` skill, invoke it too and follow any host-specific fields it requires; this skill adds gap-finding, extraction, multi-agent installation, CLI shaping, and verification. A skill-authoring TDD guide such as `superpowers:writing-skills`, if installed, covers pressure testing in greater depth — related, not required.

## The Bottom Line

**Find the gap. Encode the minimum. Prove a fresh session can find and use it. Install the whole tree.**

Harvest needs a baseline failure; Author needs intent and type-specific proof; Improve needs the old failure fixed and a regression checked.

No evidence, no install. This is non-negotiable.
