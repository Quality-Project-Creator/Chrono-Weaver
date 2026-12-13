# Chrono-Weaver

A portable skill for turning proven workflows, fixes, and repeatable procedures into reusable skills — including CLI extraction, multi-agent installation, and verification.

This repository root is the skill: [`SKILL.md`](SKILL.md), reference files, and [`scripts/`](scripts/) are directly accessible. There is intentionally **no second copy or project-level `.trae` symlink** in the workspace.

## Use globally in Trae

Register this directory once at user level:

```bash
mkdir -p "${TRAE_USER_DATA_DIR:-$HOME/.trae}/skills"
ln -s "$PWD" "${TRAE_USER_DATA_DIR:-$HOME/.trae}/skills/chrono-weaver"
```

In this sandbox, `TRAE_USER_DATA_DIR=/data/user`, so the active link is `/data/user/skills/chrono-weaver -> /workspace`. Start a new Trae session after creating it; the skill list is loaded at session start.

## Install for other agents

```bash
python3 scripts/skill_tool.py add . --copy                 # shared .agents/skills
python3 scripts/skill_tool.py add . -a claude-code --copy   # or another host
python3 scripts/skill_tool.py agents                        # all supported targets
```

## Verify

```bash
python3 scripts/skill_tool.py validate .
python3 scripts/test_skill_tool.py
```
