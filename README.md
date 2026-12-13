# Chrono-Weaver

A portable skill for turning proven workflows, fixes, and repeatable procedures into reusable skills — including CLI extraction, multi-agent installation, and verification.

This repository root is the skill: [`SKILL.md`](SKILL.md), reference files, and [`scripts/`](scripts/) are directly accessible. There is intentionally no second copy or host-specific adapter inside the repository.

## Install

```bash
# Project scope: shared .agents/skills directory
python3 scripts/skill_tool.py add . --copy

# User scope
python3 scripts/skill_tool.py add . --global --copy

# A specific agent, or every compatible target
python3 scripts/skill_tool.py add . -a <agent> --copy
python3 scripts/skill_tool.py add . -a '*' --copy
python3 scripts/skill_tool.py agents
```

For manual installation, copy or symlink this directory into the skill directory documented by your agent, then start a new session so the skill list is loaded.

## Verify

```bash
python3 scripts/skill_tool.py validate .
python3 scripts/test_skill_tool.py
```
