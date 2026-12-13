# Distilling a Workflow into a CLI Program

A method you have already run is a candidate for a program; this reference decides when that is true and what the program must guarantee.

**Load this reference when:** the method is a fixed or repeated workflow, or a repeated operation inside a larger one, and you are deciding whether to extract it into a CLI program — and how to write it.

`<chrono-weaver-dir>` means the directory containing Chrono-Weaver's own `SKILL.md` and `scripts/`.

## Contents

- [When to Extract](#when-to-extract)
- [The Contract](#the-contract)
- [Writing the Program](#writing-the-program)
- [One Worked Example](#one-worked-example)
- [Packaging It in the Skill](#packaging-it-in-the-skill)
- [Failure Modes](#failure-modes)
- [The Cautionary Tale](#the-cautionary-tale)

## When to Extract

At Shape, pick the form; this file covers the CLI one. Decide it with these signals.

| Signal | Check |
|---|---|
| Repeated | You ran the same sequence ≥ 3 times, or it recurred in ≥ 2 sessions. |
| Deterministic | Same inputs → same outputs; no step asks you to judge. |
| Fragile or order-dependent | ≥ 1 step fails silently, or the steps must run in an exact order. |
| Parameterizable | Every input is a file, a string or a flag; every output is a file or stdout. |
| Project-agnostic | No step names one repo's paths, conventions or tooling. |
| Worth the build | Time saved per run, times the runs ahead, exceeds the time to write and maintain it. |

**Keep it inline as prose when:**

- A step needs judgment mid-run — its output decides the next step.
- The steps encode one project's convention → put them in the project instruction file (`AGENTS.md`, `CLAUDE.md`, or the host equivalent).
- There are fewer than about three steps, or it is one pipeline you can already compose from installed tools.
- It is a one-off.
- It changes shape every time — you would be maintaining a CLI with no stable interface.

```dot
digraph extract_to_cli {
    rankdir=TB;
    "Workflow just worked" [shape=ellipse];
    "Will it run again ≥3 times\nor in ≥2 sessions?" [shape=diamond];
    "Are inputs and outputs files or strings,\nwith no judgment mid-run?" [shape=diamond];
    "Is it project-agnostic?" [shape=diamond];
    "Extract: write the CLI,\nkeep one paragraph in the skill" [shape=box];
    "Keep inline as numbered steps" [shape=box];
    "Keep it in the project\n(instructions or a project script)" [shape=box];

    "Workflow just worked" -> "Will it run again ≥3 times\nor in ≥2 sessions?";
    "Will it run again ≥3 times\nor in ≥2 sessions?" -> "Are inputs and outputs files or strings,\nwith no judgment mid-run?" [label="yes"];
    "Will it run again ≥3 times\nor in ≥2 sessions?" -> "Keep inline as numbered steps" [label="no"];
    "Are inputs and outputs files or strings,\nwith no judgment mid-run?" -> "Is it project-agnostic?" [label="yes"];
    "Are inputs and outputs files or strings,\nwith no judgment mid-run?" -> "Keep inline as numbered steps" [label="no - needs judgment"];
    "Is it project-agnostic?" -> "Extract: write the CLI,\nkeep one paragraph in the skill" [label="yes"];
    "Is it project-agnostic?" -> "Keep it in the project\n(instructions or a project script)" [label="no"];
}
```

**Extract when it is repeated AND deterministic AND parameterizable, plus at least one of fragile, project-agnostic, or worth the build.** Below that threshold, write numbered steps in the skill body. Read [mining-a-method.md](mining-a-method.md) when you have not yet decided whether the method itself is worth distilling.

## The Contract

These rules are the ones clig.dev states for human users, tightened for a reader that cannot see a terminal.

| Guarantee | Rule |
|---|---|
| Inputs | Flags over positional args. Read stdin only when `-` is passed. Never prompt when stdin is not a terminal — fail and name the flag. Provide `--yes` for anything that would prompt. Never take a secret from a flag; read it from a file or stdin. Accept an explicit project root (`--project-dir`) instead of assuming the working directory. |
| Outputs | stdout carries the result only; progress, warnings, logs and errors go to stderr. Print at least one confirmation line on success. No colour, animation or aligned columns when stdout is not a terminal. One stable machine-readable mode (`--json`). |
| Exit codes | 0 success. 1 the tool ran and the answer is no, or a check failed. 2 usage or input error. Document every code. Never print an error and exit 0. Reserve codes above 125. |
| Side effects | `--dry-run` runs the same validation path and writes nothing. Destructive scope is narrow and documented. Already in the desired state counts as success. Report which steps completed on partial failure. |
| Bounded execution | A timeout on every I/O call and a `--timeout` flag. Periodic progress lines. Honour SIGTERM. |
| Stable interface | Changes are additive only. An unknown flag is a hard failure, not a suggestion. `--help` goes to stdout, one flag per line, at least one example, stable across patch versions. |

**The trap:** extraction alone does not produce a reliable tool — the contract does.

A search tool may legitimately exit 1 when it finds nothing to match, the way `grep` does. Whatever convention you pick, document it.

## Writing the Program

| Language | Use when | Watch for |
|---|---|---|
| bash | The steps are mostly calls to other CLI tools and hold no data structures | Zero dependencies; start with `set -euo pipefail` or a failing pipeline looks like success; `/bin/sh` is not bash — no bashisms under a `sh` shebang |
| Python | Files, JSON, text, parsing or arithmetic | stdlib `argparse` already exits 2 on usage errors; never assume a third-party parser or test framework is installed |
| Node | The workflow already lives in a JS repo, or needs async | Hand-rolled parsing is fine for 5 flags or fewer; a parser package needs `node_modules` the skill must ship or avoid |

**Solve, don't punt.** Handle the error in the program and name the fix; do not leave a future session to guess.

**Preflight every dependency.** Run `command -v <tool>` before the first use; on failure print the install hint and exit non-zero.

**Header comment before any code:** purpose, `Usage:`, `Exit:`, one `Example:`.

**Leave one runnable check behind.** A happy path, a failure path, and a second run that must be a no-op that still exits 0. No framework — an assert-based self-check or one small test file. Read [verifying-a-skill.md](verifying-a-skill.md) when you need to prove the tool holds under replay and variation.

## One Worked Example

<Bad>
```markdown
## Check a doc's links before you ship it

1. Read the file and collect every markdown link.
2. Drop anchors, `http://`, `https://` and `mailto:` targets.
3. Resolve each remaining target next to the file, not the working directory.
4. Report every target that does not exist, with its line number.
5. Print how many links you checked.
6. If the file is missing, say so and stop.
```
The agent re-derives steps 2-4 every session, and step 3 is the one it gets wrong.
</Bad>

<Good>
```python
#!/usr/bin/env python3
# check-links — report relative markdown links in one file that do not resolve on disk.
# Usage: check-links --file <path/to/doc.md> [--json]
# Exit:  0 every relative link resolves | 1 at least one is broken | 2 usage or input error
# Example: check-links --file docs/guide.md --json
import argparse, json, re, sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")   # capture the target; the label never decides resolution


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="check-links",
        description="Report relative markdown links in one file that do not resolve on disk.",
        epilog="Example: check-links --file docs/guide.md --json\n"
               "Exit: 0 all resolve, 1 broken link, 2 usage or input error",
        formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    p.add_argument("--file", required=True, metavar="PATH", help="markdown file to check")
    p.add_argument("--json", action="store_true", help="print one JSON object instead of text")
    args = p.parse_args(argv)            # unknown flag or missing --file exits 2 before any I/O

    doc = Path(args.file)
    if not doc.is_file():
        print(f"error: not a file: {doc}", file=sys.stderr)
        return 2

    base = doc.parent                    # resolve next to the file, never against the caller's cwd
    checked, broken = 0, []
    for n, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
        for target in LINK.findall(line):
            if target.startswith(("#", "http://", "https://", "mailto:")):
                continue                 # anchors and URLs are not files; a network check is a different tool
            checked += 1
            if not (base / target.split("#")[0]).exists():
                broken.append({"line": n, "target": target})

    if args.json:
        print(json.dumps({"file": str(doc), "checked": checked, "broken": broken}))
    else:
        for b in broken:
            print(f"broken {b['target']} (line {b['line']})")
        # always print a summary: a silent success is indistinguishable from a crash
        print(f"links checked: {checked}, broken: {len(broken)}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
```
One program, one language, zero dependencies.
</Good>

**Why this matters:** the same six steps written as prose cost a re-derivation every session; written as a program they cost one command.

The contract the skill states about it:

```markdown
Run `scripts/check-links.py --file <doc.md>` to list the relative links that do not resolve.
stdout: one `broken <target> (line N)` line per break, then `links checked: N, broken: M`.
`--json` prints one object: {"file": ..., "checked": N, "broken": [{"line": N, "target": ...}]}.
Exit: 0 every relative link resolves | 1 at least one is broken | 2 usage or input error.
On 1: fix or remove each listed target. On 2: correct the path or the flag and run it again.
```

Observed behaviour:

| Invocation | stdout | stderr | Exit |
|---|---|---|---|
| `--file docs/guide.md` | `links checked: 1, broken: 0` | empty | 0 |
| `--file docs/draft.md` | `broken reference/gone.md (line 3)`, then `links checked: 2, broken: 1` | empty | 1 |
| `--file docs/nope.md` | empty | `error: not a file: docs/nope.md` | 2 |
| `--file docs/guide.md --format json` | empty | usage, then `check-links: error: unrecognized arguments: --format json` | 2 |
| `--help` | usage, one flag per line, one example | empty | 0 |

`--help` wins over an invalid flag and over a missing file, an abbreviated flag (`--fil`) is a hard failure, a second run is byte-identical (0 on a clean file, 1 on a broken one), the tool writes nothing, and it never reads stdin.

## Packaging It in the Skill

**Core principle:** skill = when + exact command + expected output + exit-code meanings + what to do on failure; tool = the steps.

At Write, the skill body carries that contract and nothing more.

The tool lives at `scripts/<verb>-<object>.<ext>`, one level deep, referenced by a path relative to the skill root. Never nest deeper. Install with `python3 <chrono-weaver-dir>/scripts/skill_tool.py add <draft-dir> --copy` — it copies `scripts/` as part of the whole tree; a Markdown-only `cp` does not.

Make the intent explicit. "Run `scripts/check-links.py` to list broken links" means execute. "See `scripts/check-links.py` for the resolution algorithm" means read. A future session must not have to guess.

```markdown
# ❌ BAD: flag dump in SKILL.md — drifts from the tool, costs tokens on every load
check-links supports --file PATH, --json, --help, and exits 2 on usage errors.

# ✅ GOOD: contract in the skill, detail in the tool
Run `scripts/check-links.py --file <doc.md>`; it exits 0 clean, 1 broken link, 2 bad input.
Run it with `--help` for the full flag list.
```

A skill that ships a tool states all of this:

- [ ] The exact command, with its flags.
- [ ] The literal expected stdout.
- [ ] What each exit code means.
- [ ] What to do next on failure.
- [ ] The working directory the command assumes.
- [ ] Its dependencies.
- [ ] Whether to run it or read it.
- [ ] A pointer to `--help` instead of a flag list.

Can't state one of these? The tool is not ready to ship.

## Failure Modes

**A broken contract fails silently: the agent reads the exit code, not your intent.**

| Failure mode | Symptom | Fix |
|---|---|---|
| Exit 0 after printing an error | The agent proceeds on garbage; `set -e` and conditionals pass anyway | Non-zero on every failure; document every code |
| Errors on stdout | The data channel is polluted; a downstream parse picks the error as a value | stdout = result only; errors, warnings, progress → stderr |
| Silent success | "Done" is indistinguishable from "did nothing" and from a crash | Print at least one confirmation line; say what changed |
| Prompt when stdin is not a terminal | The command hangs until the outer timeout; the session loses context | Detect a non-terminal, fail fast naming the flag; provide `--yes` |
| Implicit stdin read | Blocks forever when stdin is `/dev/null` | Read stdin only when `-` is passed |
| Decorative output on stdout | Colour codes, spinners and aligned columns break line parsers and vary with width | No colour or animation off-terminal; `--json` for machines |
| Undiscoverable or unstable flags | The agent guesses flags, gets `unrecognized arguments`, and loops | `--help` on stdout, one flag per line, an example, stable across patch versions |
| No machine-readable mode | The agent regex-parses aligned tables, units and plurals | `--json`; suppress decoration in that mode |
| Non-idempotent mutation | A retry after a timeout duplicates resources or corrupts state | Already in the desired state = success; report completed steps; `--dry-run` |
| Unbounded runtime | The outer agent times out with no idea how far it got | Timeouts on I/O, `--timeout`, periodic progress, honour SIGTERM |
| Assumes a working directory | Run from elsewhere it finds no config and silently uses defaults | State the expected directory in `--help`; accept `--project-dir`; fail explicitly |
| Undeclared dependency | Cryptic mid-run failure; the agent retries the same command | Preflight with `command -v`, print install hints, exit non-zero |
| Inverted or undocumented exit semantics | A successful search reads as a tool failure | Document every code; say what "found" means in the output |
| Shell quoting and `set -e` gaps | Silent wrong answers: skipped files, wrong counts, re-expanded globs | Quote every expansion; `set -euo pipefail`; lint the script |
| Flag dump in SKILL.md | The skill bloats and drifts from the tool; the agent reads stale flags | Keep the contract in the skill, the flags in `--help` |

## The Cautionary Tale

A debugging workflow was correctly extracted into a bisection script: run each test alone, watch whether a stray file appears, stop at the first test that creates it. The extraction was right. The contract was wrong three times over.

- The documented example passed a path pattern that matched zero files, so the documented command ran no tests at all.
- An empty result was counted as one, so the tool reported a file it had never found.
- When the stray file already existed before the run, every test was skipped — and the tool still printed "all clean" and exited 0.

Every one of those failures looks like success to an agent reading the output.

**A tool that lies is worse than the prose it replaced, because the agent stops checking.**
