---
name: chrono-weaver
description: Use when a method, fix, or workflow has already worked and must be captured for reuse - distilling a debugging run, a repeated procedure, or an ad-hoc script into a skill or CLI tool
---

# Chrono-Weaver

## Overview

Take a method you have already used — a debugging run, a repeated procedure, an ad-hoc script — and distill it into a skill a future session can find and apply. When the method is a fixed workflow, distill it into a CLI program instead.

**Core principle:** Distill only what already worked, only what will recur, and only what a fresh agent gets wrong without the skill.

**Violating the letter of this process is violating the spirit of it.**

**Announce at start:** "I'm using the chrono-weaver skill to distill this method."

## The Iron Law

```
NO SKILL WITHOUT A METHOD THAT ALREADY WORKED AND A BASELINE THAT FAILED WITHOUT IT
```

Wrote the draft before the baseline? Delete it. Start over.

**No exceptions:**
- Don't keep the draft as reference
- Don't distill from a plan that has never run
- Not for "simple additions"
- Not for "just adding a section"
- Don't "adapt" the draft while the baseline runs
- Delete means delete

## When to Use

```dot
digraph when_to_use {
    "Did the method already work?" [shape=diamond];
    "Will the trigger recur?" [shape=diamond];
    "Does a fresh agent get it wrong\nwithout the skill?" [shape=diamond];
    "Distill it (The Process)" [shape=box];
    "Route it elsewhere (Step 2)" [shape=box];

    "Did the method already work?" -> "Will the trigger recur?" [label="yes"];
    "Did the method already work?" -> "Route it elsewhere (Step 2)" [label="no - it never ran"];
    "Will the trigger recur?" -> "Does a fresh agent get it wrong\nwithout the skill?" [label="yes"];
    "Will the trigger recur?" -> "Route it elsewhere (Step 2)" [label="no - one-off"];
    "Does a fresh agent get it wrong\nwithout the skill?" -> "Distill it (The Process)" [label="yes"];
    "Does a fresh agent get it wrong\nwithout the skill?" -> "Route it elsewhere (Step 2)" [label="no - it is obvious"];
}
```

**Use when:**
- Your human partner says "remember this" or "don't make me explain this again"
- You ran the same sequence a third time
- You wrote a throwaway script that worked
- A fix needed a non-obvious order of steps
- You corrected the same mistake twice

**Don't use when:**
- The method has never been run
- It is a project convention — `AGENTS.md` owns it
- A regex, linter, hook, or CI job can enforce it
- An installed skill already covers it

## The Process

```dot
digraph process {
    rankdir=TB;
    "Method already worked" [shape=ellipse];
    "1. Mine the traces" [shape=box];
    "2. Gate it" [shape=box];
    "3. Baseline a fresh agent" [shape=box];
    "Did the baseline fail?" [shape=diamond];
    "STOP: ship no skill" [shape=octagon, style=filled, fillcolor=red, fontcolor=white];
    "4. Extract" [shape=box];
    "5. Shape" [shape=box];
    "6. Write SKILL.md" [shape=box];
    "7. Prove" [shape=box];
    "Do replay, variation, gap\nand trigger pass?" [shape=diamond];
    "8. Install" [shape=box];
    "Skill installed" [shape=doublecircle];

    "Method already worked" -> "1. Mine the traces";
    "1. Mine the traces" -> "2. Gate it";
    "2. Gate it" -> "3. Baseline a fresh agent";
    "3. Baseline a fresh agent" -> "Did the baseline fail?";
    "Did the baseline fail?" -> "4. Extract" [label="yes"];
    "Did the baseline fail?" -> "STOP: ship no skill" [label="no - it already succeeds"];
    "4. Extract" -> "5. Shape";
    "5. Shape" -> "6. Write SKILL.md";
    "6. Write SKILL.md" -> "7. Prove";
    "7. Prove" -> "Do replay, variation, gap\nand trigger pass?";
    "Do replay, variation, gap\nand trigger pass?" -> "4. Extract" [label="no - close the gap"];
    "Do replay, variation, gap\nand trigger pass?" -> "6. Write SKILL.md" [label="no - wording wrong"];
    "Do replay, variation, gap\nand trigger pass?" -> "8. Install" [label="yes"];
    "8. Install" -> "Skill installed";
}
```

### Step 1: Mine

Reconstruct the method from its traces: the conversation, git history, logs, scripts, tests, docs. Mine only the run that succeeded — a method distilled from a failed run teaches the failure.

```bash
# Does the trigger exist beyond this run?
git log --grep="<symptom>" --oneline | wc -l
# What actually changed, in order
git log -p -S"<token>" --oneline
# The proof the method produced
<command that failed before and passes now>
```

Read [mining-a-method.md](mining-a-method.md) for the per-source mining protocol.

**Artifact:** ordered steps, the corrections made along the way, the trigger sentence, the proof command.

**Done when:** you can replay the method from your notes alone, without the original run.

### Step 2: Gate

Run the gates in order — recurrence, non-obvious, portable, needs judgment, not already covered, provable, one coherent unit. The first failure routes the method elsewhere. Most candidates fail here, and that is the point: a small library that fires beats a large one that never does.

| Destination | When it wins |
|---|---|
| A test or a comment | One-off; the trigger will not recur |
| `AGENTS.md` | Project convention; useless in another repo |
| A hook, linter, or CI job | Mechanically enforceable; no judgment |
| A gotcha in an existing skill | A few lines, or an installed skill already covers it |
| A CLI program | Repeated, deterministic, parameterizable |
| A skill | Needs judgment, recurs, non-obvious |

The gate checks in full are in [mining-a-method.md](mining-a-method.md).

**Artifact:** one destination, with the reason.

**Done when:** exactly one row wins, and you can say in a sentence why the other five lose.

### Step 3: Baseline

This is the RED of skill TDD. Dispatch a fresh agent with the trigger and the raw situation — no skill, no method notes, no hints from you — and record what it does.

**Why this matters:** you are not a fresh agent. Your context already holds the method, so your success proves nothing.

If the fresh agent already succeeds, stop. The method is obvious, and Step 2 routes it elsewhere.

**Artifact:** the baseline transcript, with the failure and its exact words copied verbatim.

**Done when:** a fresh agent failed on the trigger without the skill, and you have its words.

### Step 4: Extract

Turn the run into a method. Apply the extraction moves:

- Strip the story — dates, filenames, ticket numbers, "we found"
- Name the insight — verb-first, by what you do
- Cut to the recurring sub-routine, not the whole task
- Parameterize every concrete value
- Turn the first symptom into the trigger
- State the boundary — when not to use it
- Order the steps so they can be checked off
- Capture the gotchas from the corrections in the run
- Carry the proof command
- Prune anything the agent would get right anyway

**Artifact:** an outline — trigger, ordered steps, gotchas, proof.

**Done when:** nothing in the outline names this run's dates, paths, or values.

### Step 5: Shape

Three forms. Pick one:

| Form | Use when |
|---|---|
| Numbered steps in prose | The method needs judgment mid-run |
| CLI tool plus a contract | Repeated three times or in two sessions, deterministic, parameterizable |
| A gotcha in an existing skill | The method is a few lines, or a skill already owns the trigger |

The CLI test, in one line: repeated three times or in two sessions, deterministic, parameterizable. Read [distilling-to-cli.md](distilling-to-cli.md) before you write the tool.

**Artifact:** the chosen form, and the one-line reason.

**Done when:** one form is chosen, and the other two are ruled out.

### Step 6: Write

Author `SKILL.md` outside the skill directory. Frontmatter carries exactly two fields: `name` (lowercase, hyphens, equal to the directory name) and `description` (one line, starts with "Use when", triggering conditions only).

```yaml
# ❌ BAD: summarizes the workflow - a future session follows this instead of the body
description: Use when tests are flaky - poll for the condition, then re-run the suite

# ✅ GOOD: triggering conditions only
description: Use when tests pass and fail inconsistently, hang, or depend on timing
```

Sections, in order: Overview → When to Use → the procedure → Quick Reference → Common Mistakes → Red Flags → Integration → The Bottom Line.

Budget:
- Body under 500 lines
- Reference over 100 lines gets its own file with a table of contents
- One excellent example, not five languages

**Artifact:** a draft `SKILL.md` plus its supporting files, outside `.trae/skills/`.

**Done when:** two frontmatter fields, a one-line description, body under 500 lines.

### Step 7: Prove

Six checks. Read [verifying-a-skill.md](verifying-a-skill.md) for how to run each one and when to stop.

- **Baseline** — the recorded failure is the test; the skill must address it
- **Replay** — same trigger, fresh agent, skill loaded: it reaches the original end state and the proof command passes
- **Variation** — a different module, file, or set of values: the method transfers
- **Gap** — a case the skill does not cover: the agent says so instead of inventing steps
- **Trigger** — queries that should load the skill do; near-misses do not
- **Cost** — tokens and duration with and without the skill: you can state the delta

**Artifact:** a pass or fail line per check, with the evidence.

**Done when:** replay, variation, gap and trigger pass, and the cost delta is on record. Any failure sends you back to Step 4 or Step 6.

### Step 8: Install

```bash
mkdir -p .trae/skills/<name>
cp <draft-dir>/SKILL.md <draft-dir>/*.md .trae/skills/<name>/

head -1 .trae/skills/<name>/SKILL.md                                # ---
head -4 .trae/skills/<name>/SKILL.md | grep -cE '^(name|description):' # 2
wc -l .trae/skills/<name>/SKILL.md                                  # under 500
grep -oE '\]\([^)]+\.md\)' .trae/skills/<name>/SKILL.md            # every target exists beside SKILL.md
```

Drafts stay out of the skill directory — a half-written `SKILL.md` under `.trae/skills/` is a live skill. No README, CHANGELOG, or install guide goes inside a skill; git history is the changelog. Delete the draft directory once the copy validates.

**Artifact:** `.trae/skills/<name>/` holding `SKILL.md` and its supporting files.

**Done when:** every validation command prints the expected value, and the workspace holds no draft.

## Quick Reference

| Step | Artifact | Done when |
|---|---|---|
| 1. Mine | Steps, corrections, trigger, proof command | You can replay the method from your notes alone |
| 2. Gate | One destination, with the reason | Exactly one routing row wins |
| 3. Baseline | Verbatim failure from a fresh agent | It failed on the trigger without the skill |
| 4. Extract | Trigger, ordered steps, gotchas, proof | No date, path, or value from the run survives |
| 5. Shape | The chosen form | Prose, CLI plus contract, or a gotcha |
| 6. Write | Draft `SKILL.md` | Two frontmatter fields, body under 500 lines |
| 7. Prove | Pass or fail per check | Replay, variation, gap and trigger pass; cost recorded |
| 8. Install | `.trae/skills/<name>/` | Validation passes, no draft left |

## Common Mistakes

**Narrative survives**
- **Problem:** The skill reads like a session report — one date, one file, one ticket.
- **Fix:** Keep the principle and the parameterized steps. Delete the story.

**Description summarizes the workflow**
- **Problem:** A future session follows the description and skips the body.
- **Fix:** Triggering conditions only. Never the procedure.

**A one-off gets distilled**
- **Problem:** The skill never fires again; the library grows by one dead directory.
- **Fix:** Find a second occurrence or a named class of task, or route it to a test or a comment.

**The obvious gets distilled**
- **Problem:** A fresh agent does the same thing without the skill; the skill only costs tokens.
- **Fix:** Run the baseline first. If it succeeds, stop.

**The whole task instead of the sub-routine**
- **Problem:** The skill matches this exact task and nothing else.
- **Fix:** Extract the sub-routine that reappears — at least two steps, no overlap with the rest.

**Concrete values left in**
- **Problem:** A future session copies this run's paths, names, and numbers into a new context.
- **Fix:** Replace every concrete value with a named parameter. Keep one worked example.

**No gotchas**
- **Problem:** The next run takes the same shortcut that burned the original one.
- **Fix:** Turn every correction from the run into a gotcha or a red flag.

**No proof step**
- **Problem:** A future session follows the skill and nobody knows whether it worked.
- **Fix:** Carry the failing-then-passing command into the skill.

**Restating what the agent already knows**
- **Problem:** Tokens spent, behavior unchanged.
- **Fix:** Cut every line a fresh agent would get right without it.

**Flag dumps in SKILL.md**
- **Problem:** The body bloats and drifts from the tool it documents.
- **Fix:** Keep the contract in the skill — invocation, output shape, exit codes. Point to `--help` for the rest.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I watched it work — that is the baseline" | You are not a fresh agent. Your context holds the method, so your success proves nothing. |
| "I'll write the skill first and test it after" | Tests written after pass immediately. Passing immediately proves nothing. |
| "It is obviously useful, no need to check recurrence" | One run is n=1. Find the second occurrence or the named class, or route it elsewhere. |
| "The description should summarize the steps so it is found faster" | A workflow summary is the shortcut a future session takes. The body gets skipped. |
| "I'll keep the draft as reference" | You will adapt it. That is testing after. Delete means delete. |
| "It is only a few lines, a whole skill is overkill" | Then it is a gotcha in an existing skill. Route it. |
| "A smart agent will figure out the order" | It did not — that is why you are here. Write the order. |
| "I'll add the proof step later" | A skill without a proof step is a story. Nobody can tell whether a future run worked. |
| "Every flag belongs in SKILL.md" | Flag dumps drift from the tool. Keep the contract, point to `--help`. |
| "Testing takes longer than writing" | You are shipping instructions no agent has ever followed. |

## Red Flags - STOP and Run the Baseline

- **"I already know this works — I just watched it work"**
- "The method is clear to me, so it will be clear to a future session"
- "I'll write the skill now and test it after"
- "This is too useful to lose — ship it, refine later"
- "Dispatching a fresh agent is expensive"
- "The description can explain the steps"
- "I'll leave the draft in the skill directory for now"
- "One more example in a second language won't hurt"
- "The baseline failure was the agent's fault, not a gap in the method"

**All of these mean: STOP. Delete the draft and run the baseline.**

## Integration

**Supporting files in this directory:**
- [mining-a-method.md](mining-a-method.md) - Read this at Steps 1 and 2: the per-source mining protocol, the worth-distilling gates, the extraction moves in full
- [distilling-to-cli.md](distilling-to-cli.md) - Read this when Step 5 picks the CLI form: the decision signals, the interface contract, how a skill packages the tool
- [verifying-a-skill.md](verifying-a-skill.md) - Read this at Step 7: the six rungs in detail, and when to stop

**Related, not required:** `superpowers:writing-skills`, if installed, covers skill TDD in depth.

## The Bottom Line

**Distill only what already worked, recurs, and fails without the skill.**

Mine the traces. Gate the result. Watch a fresh agent fail. Write the minimum that fixes that failure.

Prove it on a replay, one variation, one gap, and the trigger.

No baseline, no skill. This is non-negotiable.
