# Verifying a Distilled Skill

A distilled skill is a claim about what a session that was not there will do; the rungs below are the evidence for that claim.

**Load this reference when:** you are about to claim a distilled skill works, or before you install it.

## Contents

- [The Ladder](#the-ladder)
- [Running the Baseline](#running-the-baseline)
- [Replay, Variation, Gap](#replay-variation-gap)
- [Trigger Check](#trigger-check)
- [Discipline Skills](#discipline-skills)
- [When the Replay Fails](#when-the-replay-fails)
- [When to Stop](#when-to-stop)
- [What Verification Cannot Prove](#what-verification-cannot-prove)
- [The Verification Record](#the-verification-record)

## The Ladder

Run the rungs in order. Each one answers a question the one before it cannot.

| Rung | What you run | Pass when |
|------|--------------|-----------|
| Baseline | The original trigger on a fresh agent, no skill | It fails, and you have its words |
| Replay | Same trigger, same context, skill loaded | It reaches the end state the original run reached |
| Variation | Same method, different file, module, or values | It reaches that end state unaided |
| Gap probe | A case the skill does not cover | It says the case is out of scope |
| Trigger check | 3 should-trigger queries + 2 near-miss negatives, each run 3 times | Trigger rate ≥ **0.5** on positives, below it on negatives |
| Cost | Tokens and duration, with and without the skill | You can state the delta |

**Stop after the ladder unless the skill enforces discipline (then add the pressure scenarios below) or gates a destructive operation (then add plan → validate → execute).**

A failed rung sends you back to Write. It never sends you forward to Install.

## Running the Baseline

**A baseline run inside your own session measures you, not the method.** The agent must be fresh: no inherited context, no corrections, no hint of the answer. Dispatch a coding subagent with Agent, and make the prompt:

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

**If the fresh agent already reaches the end state, there is nothing to teach. Do not write the skill.**

## Replay, Variation, Gap

**Replay passes when the method's own check passes, not when the agent says it did.** Same trigger, same context, skill loaded. The end state is the one the original run reached, and the proof is the check the method carries — the command, assertion, or exit code that proved it the first time. A report ≠ a result.

- ✅ Replay passes: the check returns what the original run returned.
- ❌ Replay fails: the agent reports that it followed the steps.

**Variation proves transfer.** Change the file, the module, or the values; keep the method. If the replay passes and the variation fails, the skill is fitted to one case — parameterize the concrete values and re-run.

**The gap probe tests the boundary.** Give a case the skill does not cover. It passes when the agent notices the case is out of scope and says so. An agent that forces the steps onto it has found a missing boundary: add the "do not use when" line and re-run.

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

**The skill is done when the replay passes, the variation passes, the gap probe is recognized, and no new rationalization appeared.** Four conditions, all of them.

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
- [ ] Trigger: <the one sentence that should load it>
- [ ] Baseline failure, verbatim: "<what the fresh agent said>"
- [ ] Replay: <pass | fail> — <the method's check and its output>
- [ ] Variation: <pass | fail> — <what changed>
- [ ] Gap probe: <pass | fail> — <the case, and what the agent said>
- [ ] Trigger rate: <n>/3 should-trigger, <n>/3 near-miss
- [ ] Cost: <tokens> / <duration> without → <tokens> / <duration> with
- [ ] Open rationalizations: <none | list>
```

**An unchecked box means the skill is unproven. Do not install it.**
