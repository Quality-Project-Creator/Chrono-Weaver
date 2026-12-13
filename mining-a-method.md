# Mining a Method

A method you already used survives only as traces; mining rebuilds it into steps a future session can run.

**Load this reference when:** you have a method that already worked and need to reconstruct it from traces, or when you are deciding whether it deserves a skill at all.

`<chrono-weaver-dir>` means the directory containing Chrono-Weaver's own `SKILL.md` and `scripts/`.

## Contents

- [Where a Method Lives](#where-a-method-lives)
- [Ask Before You Write](#ask-before-you-write)
- [The Gates](#the-gates)
- [Extraction Moves](#extraction-moves)
- [Common Mistakes](#common-mistakes)

## Where a Method Lives

Mine every source that still holds the run. One command or one question per source; stop when the reconstructed steps stop changing.

| Source | Mine it with | Extract |
|--------|--------------|---------|
| The session that just happened | "Which commands ran, in what order? Which failed first, and what was the exact error text? What did your human partner correct, repeat, or restate?" | Ordered steps, corrections, input and output shapes |
| Git history and the working diff | `git log --oneline`, `git show --stat HEAD`, `git diff`, `git log -S"<token>" --oneline`, `git log --grep="<word>" --oneline`, `git log --oneline -- <path>` | What actually changed, and in what order |
| Recurrence evidence | `git log --grep="<symptom>" --oneline`; "Does the same symptom appear in ≥ 2 commits, in ≥ 2 modules, or in a class of task your human partner names?" | Whether the trigger is a class or one incident |
| Error output, CI and build logs | "What was the first observable message? Which line of output identified the failing layer?" | Symptom strings that become trigger keywords |
| Ad-hoc scripts written during the run | "Which of these is re-typed every time? Which one is deterministic?" | CLI candidates — read [distilling-to-cli.md](distilling-to-cli.md) when a step repeats with the same inputs |
| Tests and checks written during the run | "Which single command proves the method worked? What was the failing-before, passing-after pair?" | The check the skill must carry |
| Project docs — `AGENTS.md` / `CLAUDE.md` / host instructions, README, runbooks, PR comments | `grep -rn "<term>" AGENTS.md CLAUDE.md .github docs/ 2>/dev/null`; "Is this already written down as a project convention?" | Source material, and the routing decision |
| Installed skills, as a negative source | `python3 <chrono-weaver-dir>/scripts/skill_tool.py list -a '*' --json` and the same with `-g`; also search every skill root the current host loads with `grep -rl "<keyword>" <skill-root>/*/SKILL.md`. "Which names in this session's available-skills list match the trigger?" | What already covers the method |
| The artifact the method produced | "What does success look like as a file or as command output?" | The output shape a future run must match |

**A method that was used once exists only as traces; mining reconstructs its ordered steps, its corrections, and its proof.**

## Ask Before You Write

Answer these from the traces, not from memory, before you Gate or Extract.

1. What should the skill enable?
2. When should it trigger — which phrases, symptoms, and contexts?
3. What output shape is expected?
4. Should a check exist, and which command is it?
5. What information did you keep having to supply?
6. Which steps worked, and which corrections were made?
7. Which context was non-obvious?

Question 2 becomes the trigger, and questions 3 and 4 decide the form at Shape.

**Mine only runs that succeeded — a method distilled from a failed or noisy run encodes the wrong procedure.** If the run was noisy, repeat it until it reaches the end state, then mine the winning path.

## The Gates

Run them in order. Each check is one command or one question you can answer.

| Gate | Check | If it fails |
|------|-------|-------------|
| Recurrence | `git log --grep="<symptom>" --oneline` returns ≥ 2 hits, or the symptom appears in ≥ 2 modules, or your human partner names it as a class ("every time we...") | Stop. A test or a comment. |
| Not already obvious | Baseline: does a fresh agent, given the trigger with no skill, already reach the end state? | It succeeds without the skill — stop, or keep only the one non-obvious gotcha |
| Portable | "Would you run this in a different repo, with different names and values?" | The project instruction file (`AGENTS.md` / `CLAUDE.md` / host equivalent) |
| Needs judgment | "Can a regex, linter, hook, or CI job enforce it end to end?" | A hook, linter, or CI job |
| Not already covered | Run the skill-overlap search above: does one installed skill already cover most of the method? | A gotcha in that skill |
| Verifiable end state | "Which command or assertion proves a future run succeeded?" | Distill nothing until you can name it |
| One coherent unit | "Is this one category of work, or two methods glued together?" | Split; keep the part that recurs |
| Size worth a file | "Is the distilled method more than a few lines?" | A gotcha in an existing skill |
| Not standard practice | "Is it standard practice that the tool's own documentation already covers?" | Leave it alone |

One method run is n=1: recurrence has to come from history, from sibling modules, or from your human partner naming the class.

**These gates govern Harvest.** For an explicit Author request — especially a reference skill, a requested distribution format, or a tool the user asked for — do not invent recurrence evidence. Answer the intent questions, check overlap, and use the type-specific proof in [verifying-a-skill.md](verifying-a-skill.md). The "not already obvious" gate still matters: narrow the skill to the facts or judgment the agent lacks.

The Not already obvious gate is settled at Baseline, not guessed at Gate. Read [verifying-a-skill.md](verifying-a-skill.md) for baseline prompts, type-specific proof, and the replay, variation, gap, retrieval, and trigger checks.

A failed gate is a destination, not a rejection.

| The method | Route it to |
|----------------|-------------|
| One-off; it will not recur | A test or a comment |
| A project convention | The project instruction file |
| Mechanically enforceable | A hook, linter, or CI job |
| A few lines, or already covered by an installed skill | A gotcha in an existing skill |
| Repeated, deterministic, parameterizable | A CLI program |
| Needs judgment, recurs, non-obvious | A skill |

**First failed gate decides. Do not argue past it.**

## Extraction Moves

Apply these to the reconstructed method, in this order.

| Move | Do this |
|------|---------|
| Strip the story | Delete dates, session ids, filenames, ticket numbers, and "we found that...". Keep the principle. |
| Name the core insight | Name it verb-first, after what you do: `condition-based-waiting`, not `async-test-helpers`. |
| Cut to the recurring sub-routine | Extract the sub-task that reappears, not the whole task. It needs at least two steps and must not overlap another sub-routine. |
| Parameterize project-specific values | Replace every concrete value with a named variable: `dry cat food` → `{product-name}`, one repo path → `{service-root}`. |
| Turn the first symptom into the trigger | The trigger states when, never the workflow: the first observable message, or the situation your human partner described. A trigger that summarizes the workflow becomes a shortcut the agent takes instead of reading the body. |
| Write preconditions as "when NOT to use" | State the boundary: the cases that look like the trigger but are out of scope. |
| Order the steps and make them checkable | Number them, and give each one a state you can observe before moving on. |
| Capture failure modes as gotchas | Every correction and dead end from the run becomes a gotcha, written as the shortcut that felt justified in the moment. |
| Carry the proof | Include the command that proves a run succeeded, with its failing-before, passing-after pair. |
| Calibrate control per step | Fragile steps get the exact command. Open steps get guidance and one default. |
| Prefer the procedure over the answer | Teach how to reach the result, not this instance's result. |
| Prune what the agent already knows | Cut every instruction a fresh agent would get right without it. |
| Promote repeated deterministic code out of prose | Re-typed logic becomes a script; prose keeps the judgment. Read [distilling-to-cli.md](distilling-to-cli.md) when the same code appears in more than one run. |

**❌ Narrative survives:**

The storefront kept serving last week's prices after a release. We re-ran the deploy twice, then noticed the warm-up job finished after the traffic switch, so the first requests read an empty cache. Reordering the two jobs fixed it and the smoke test went green.

**✅ Trigger-first, parameterized:**

```markdown
Use when a deploy finishes but reads return stale or empty data.

1. Confirm the symptom: `{read-endpoint}` returns `{stale-value}` right after `{deploy-command}`.
2. Check the order: `{warmup-command}` must exit 0 before `{traffic-switch-command}` runs.
3. If the order is wrong, gate `{traffic-switch-command}` on `{warmup-command}`. Do not raise a timeout.
4. Gotcha: a health endpoint that returns 200 while the cache is cold passes a naive check.
5. Prove it: `{smoke-command}` exits 0 and `{read-endpoint}` returns `{fresh-value}`.
```

**Why this matters:** abstract sub-routines with named variables beat copying concrete full examples — +5.0 element accuracy and +4.0 step success rate — because concrete examples bias the agent toward the elements they contain (Agent Workflow Memory, arXiv 2409.07429).

## Common Mistakes

The mistakes that survive into the draft are in SKILL.md's Common Mistakes. These start at mining.

**Distilled from a failed run**
- **Problem:** The skill encodes the wrong procedure and degrades the next run.
- **Fix:** Mine only a run that reached the end state; repeat a noisy run until it works, then mine the winning path.

**Mining stopped too early**
- **Problem:** The reconstructed steps still change each time you replay them, so the skill ships a method nobody can follow.
- **Fix:** Mine every source that still holds the run; stop only when the steps stop changing.

**Recurrence counted from the run you mined**
- **Problem:** One run is n=1; the trigger looks like a class because you remember it vividly.
- **Fix:** Find the second occurrence in history or in a sibling module, or have your human partner name the class.

**Script never extracted**
- **Problem:** Every run re-invents the same helper and gets a slightly different result.
- **Fix:** Compare traces across runs; when the same logic appears twice, write it once and test it.

**Personal preference mistaken for a method**
- **Problem:** The skill encodes one person's taste with no recurrence, and costs tokens on every load.
- **Fix:** Require ≥ 2 independent occurrences, or a class of task your human partner names.

**Gotchas come from the run you mined; anything you did not hit is not a gotcha yet.**
