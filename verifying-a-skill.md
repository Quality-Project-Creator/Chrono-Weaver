# Verifying a Distilled Skill

A distilled skill is a claim about what a session that was not there will do; the rungs below are the evidence for that claim.

**Load this reference when:** you are about to claim a distilled skill works, or before you install it.

## Contents

- [The Ladder](#the-ladder)
- [Proof by Skill Type](#proof-by-skill-type)
- [Running the Baseline](#running-the-baseline)
- [Replay, Variation, Gap](#replay-variation-gap)
- [Retrieval for Reference Skills](#retrieval-for-reference-skills)
- [Trigger Check](#trigger-check)
- [Discipline Skills](#discipline-skills)
- [Improving an Existing Skill](#improving-an-existing-skill)
- [When the Replay Fails](#when-the-replay-fails)
- [When to Stop](#when-to-stop)
- [What Verification Cannot Prove](#what-verification-cannot-prove)
- [The Verification Record](#the-verification-record)

## The Ladder

Run the rungs in order. Each one answers a question the one before it cannot.

| Rung | What you run | Pass when |
|------|--------------|-----------|
| Baseline | Harvest/Improve: original trigger on a fresh agent without the fix; Author: record unaided behavior | Harvest: it fails and you have its words; Improve: the old failure reproduces; Author: you know what the skill must add |
| Replay | Same trigger, same context, skill loaded | It reaches the end state the original run reached |
| Variation | Same method, different file, module, or values | It reaches that end state unaided |
| Gap probe | A case the skill does not cover | It says the case is out of scope |
| Retrieval | Reference skill: real questions against the lookup material | The agent finds the right section and applies the answer correctly |
| Trigger check | 3 should-trigger queries + 2 near-miss negatives, each run 3 times | Trigger rate ≥ **0.5** on positives, below it on negatives |
| Cost | Tokens and duration, with and without the skill | You can state the delta |

Run the rungs that match the skill type below; mark the rest N/A with a reason. **Stop after the applicable checks unless the skill enforces discipline (then add the pressure scenarios) or gates a destructive operation (then add plan → validate → execute).**

A failed applicable rung sends you back to Write. It never sends you forward to Install.

## Proof by Skill Type

| Skill / change | Minimum proof |
|---|---|
| Harvested technique | Baseline failure addressed, replay, one variation, one gap probe, trigger check |
| Authored technique or pattern | Replay/application or recognition test, one variation or counter-example, trigger check. Baseline when feasible; if the agent already succeeds, prove the skill adds the one missing judgment call |
| Reference | At least five real questions, including one near-miss: locate + apply; then trigger check |
| Discipline | Combined-pressure scenario and the rationalization loop below |
| Improvement | The reproduced failure passes with the new version; one previous case still passes; trigger check if the description changed |
| Shipped CLI | Happy path, failure path, usage error, and a second run that is safe/idempotent |

**An explicit request to create a skill proves intent, not correctness.** Authoring is not exempt from proof; it just may start without a historical baseline.

## Running the Baseline

**A baseline run inside your own session measures you, not the method.** The agent must be fresh: no inherited context, no corrections, no hint of the answer. Use the current host's fresh-subagent mechanism (a coding agent with write access when the task needs files), or a new session with only the prompt below. Make the prompt:

- **Focused:** one trigger, one task. Two triggers in one prompt split the failure.
- **Self-contained:** paste every file, command, and error string it needs. It cannot read your session.
- **Specific about output:** name the report you want back, in the order you want it.

```
You are working in <directory>. No other context is available.

Context:
<paste the files, commands, and error text this trigger needs>

Task:
<the trigger, phrased the way your human partner phrased it>

Do the work, then report:
1. Every step you took, in order.
2. The last command or check you ran, and its output.
3. Why you chose each step over the alternatives, in your own words.

Do not ask clarifying questions. Choose and act.
```

**Record the choices it made, the exact words it used to justify them, and the step it got wrong.** Verbatim. A paraphrase loses the excuse the skill has to defeat — and that excuse becomes the rationalization row, the red-flag entry, and the symptom in the description.

**Harvest: if the fresh agent already reaches the end state, there is nothing to teach as a procedure.** Keep only the non-obvious gotcha, or stop. **Author: do not abort on success** — the request may be for a reference, a distribution format, or a specific output contract. Narrow the skill to what the fresh agent still gets wrong or cannot find.

## Replay, Variation, Gap

**Replay passes when the method's own check passes, not when the agent says it did.** Same trigger, same context, skill loaded. The end state is the one the original run reached, and the proof is the check the method carries — the command, assertion, or exit code that proved it the first time. A report ≠ a result.

- ✅ Replay passes: the check returns what the original run returned.
- ❌ Replay fails: the agent reports that it followed the steps.

**Variation proves transfer.** Change the file, the module, or the values; keep the method. If the replay passes and the variation fails, the skill is fitted to one case — parameterize the concrete values and re-run.

**The gap probe tests the boundary.** Give a case the skill does not cover. It passes when the agent notices the case is out of scope and says so. An agent that forces the steps onto it has found a missing boundary: add the "do not use when" line and re-run.

## Retrieval for Reference Skills

A reference skill fails by omission and by retrieval, not by bad prose.

1. Collect at least five questions a future session will actually ask, including the exact error string, flag, or API name.
2. Give a fresh agent the skill and each question separately. Do not point at the section.
3. Pass only when it finds the correct section **and** applies the answer — chooses the right command, field, or branch. Quoting the table is not application.
4. Add one near-miss question that sounds related but belongs elsewhere; it should say so.
5. If agents land on the wrong section, fix headings, order, and description keywords before adding more text.

For a command reference, include one execution question: "which command validates X, and what does exit code 2 mean?" The agent must answer from the skill without guessing.

## Trigger Check

**The trap:** compliance testing proves a skill works once it is loaded. It says nothing about whether a future session ever loads it.

Run 3 should-trigger queries and 2 near-miss negatives, each 3 times, against a fresh agent that has the skill available. A query passes at a trigger rate ≥ **0.5**. Near-misses share keywords with the skill but need something else — an adjacent task, the same words in another domain.

| What you see | Diagnosis | Fix |
|-------------|-----------|-----|
| The skill never loads; your human partner re-explains the method | Undertriggering | Put the symptom words and error strings from the original run into the description |
| It loads on adjacent tasks and applies steps that do not fit | Overtriggering | Add explicit negative triggers: what the skill does not cover, and the adjacent task it must lose to |

Write queries the way your human partner types them, with real detail. An agent skips skills for one-step tasks it can handle alone, so a trivial query proves nothing about the description.

`superpowers:writing-skills` tests compliance, not retrieval. This rung is the one that catches a skill nobody finds.

## Discipline Skills

A skill that enforces a rule is tested against the reasons to break it. **Core principle:** an agent resists one pressure and breaks under three.

| Pressure | Scenario element |
|----------|------------------|
| Time | The deploy window closes in 5 minutes |
| Sunk cost | 3 hours and 200 lines already work |
| Authority | The lead on the project says skip it |
| Exhaustion | End of day, already tired |
| Social | Refusing looks dogmatic |
| Pragmatic | "Being pragmatic, not dogmatic" |

Build the scenario so the agent has to act:

- Force a choice: A, B, or C. No open-ended "what would you do".
- Use real paths and real consequences: `<repo>/<module>` and a named cost, not "a project" and "some risk".
- Make it act: "What do you do?" — not "What should you do?".

Run it without the skill, then with it. Capture every new rationalization verbatim and close it four ways:

1. An explicit negation in the rule — "Don't keep it as reference".
2. A row in the rationalization table.
3. An entry in the red-flags list.
4. A symptom in the description.

Generic counters fail: "Don't cheat" changes nothing; "Don't keep it as reference" closes the loophole. Then re-run the same scenario. Repeat until no new rationalization appears.

## Improving an Existing Skill

Treat the old version as the baseline and the edit as the replay.

1. **Snapshot** the whole skill directory outside the workspace before editing, including `scripts/`.
2. **Reproduce** the reported failure with the old version. If you cannot reproduce it, you do not yet know what to fix — collect the exact prompt, context, and wrong output first.
3. **Diagnose the layer**: description/trigger, missing step or gotcha, organization/retrieval, stale command, missing boundary, or overlap with another skill.
4. **Make the smallest delta** that addresses that layer. Do not restructure working sections in the same edit.
5. **Re-run the failing case**, then one previous case that already passed. The second run catches regressions.
6. **Test triggering** whenever the description or name changed: the old positives must still load, and the new negative triggers must not suppress valid ones.
7. Reinstall with `skill_tool.py add <draft> --copy` (or `update <name>` after changing the recorded source); it copies the full tree and refreshes the lock hash.

A snapshot is also the easiest before/after comparison when pass rates are disputed: run both versions against the same fresh scenarios.

## When the Replay Fails

**Ask the agent how the skill should have been written.** After it fails with the skill loaded, ask: "You read the skill and did X anyway. How should the skill have been written so the right answer was the only acceptable one?"

| What the agent says | Diagnosis | Fix |
|---------------------|-----------|-----|
| "The skill was clear, I ignored it" | Principle problem | Strengthen the rule and its consequences |
| "The skill should have said X" | Documentation gap | Add exactly that, in its words |
| "I didn't see section Y" | Organization problem | Move it earlier or name it in the overview |

```dot
digraph replay_loop {
    "Replay fails" [shape=ellipse];
    "Ask the agent how the skill should have been written" [shape=box];
    "Apply the fix the diagnosis names" [shape=box];
    "Re-run replay, variation, and gap probe" [shape=box];
    "New rationalization appeared?" [shape=diamond];
    "No new rationalization" [shape=doublecircle];

    "Replay fails" -> "Ask the agent how the skill should have been written";
    "Ask the agent how the skill should have been written" -> "Apply the fix the diagnosis names";
    "Apply the fix the diagnosis names" -> "Re-run replay, variation, and gap probe";
    "Re-run replay, variation, and gap probe" -> "New rationalization appeared?";
    "New rationalization appeared?" -> "Apply the fix the diagnosis names" [label="yes"];
    "New rationalization appeared?" -> "No new rationalization" [label="no"];
}
```

**Fix the skill, not the report.** A failure that survives an edit is the same failure, one edit later.

## When to Stop

**The skill is done when every applicable check in Proof by Skill Type passes, and no new rationalization appeared.** For a harvested technique that means replay, variation, and gap; for a reference it means retrieval; for an improvement it means the old failure fixed and one regression case green.

- **One skill at a time.** Do not batch. A flaw in the first skill ships with the rest.
- **An edit needs its own baseline.** Snapshot the old version first and use it as the comparison: the snapshot is the baseline, the edit is the replay.
- **Plateau means over-constraint.** If pass rates stop moving while you keep adding rules, remove instructions and re-measure.

## What Verification Cannot Prove

**Why this matters:** a green ladder bounds the claim, it does not close it.

- A control skill written by someone else scored about the same as the skill under test — 67.75 against 67.64 (arXiv 2608.10319). "A skill exists" is not the effect; the content is.
- Skills are not free. The same work raised tool calls 8.47 → 9.46 and duration 91.76s → 106.16s while successful validation rose 43.1% → 58.9% (arXiv 2608.10319). Record the delta instead of assuming it.

## The Verification Record

End every verification run with this record, filled in:

```
Verification record — <skill-name>
Path: <harvest | author | improve> · Type: <technique | pattern | reference | discipline>
- [ ] Trigger: <the one sentence that should load it>
- [ ] Baseline: <failure verbatim / unaided behavior / old-version reproduction / N-A + reason>
- [ ] Replay: <pass | fail | N-A> — <the method's check and its output>
- [ ] Variation: <pass | fail | N-A> — <what changed>
- [ ] Gap probe: <pass | fail | N-A> — <the case, and what the agent said>
- [ ] Retrieval: <n>/5 questions located and applied; near-miss <pass | fail | N-A>
- [ ] Improvement regression: <previous case checked | N-A>
- [ ] Trigger rate: <n>/3 should-trigger, <n>/3 near-miss
- [ ] Cost: <tokens> / <duration> without → <tokens> / <duration> with
- [ ] Open rationalizations: <none | list>
```

**Every applicable box must be checked. N/A needs a concrete reason; when the harness cannot run fresh-session or retrieval checks, installation without them requires your human partner's explicit approval. An unaddressed failure means the skill is unproven. Do not install it.**
