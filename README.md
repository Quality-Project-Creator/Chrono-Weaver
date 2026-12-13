# Chrono-Weaver

A portable skill for turning proven workflows, fixes, and repeatable procedures into reusable skills — including CLI extraction, multi-agent installation, and verification.

This repository root is the skill: [`SKILL.md`](SKILL.md), reference files, and [`scripts/`](scripts/) are directly accessible. `.trae/skills/chrono-weaver` is a relative symlink to `../..` for Trae discovery; other agents can install from the repository root with:

```bash
python3 scripts/skill_tool.py add . --copy                 # shared .agents/skills
python3 scripts/skill_tool.py add . -a claude-code --copy   # or another host
python3 scripts/skill_tool.py validate .
python3 scripts/test_skill_tool.py
```

Run `python3 scripts/skill_tool.py agents` for all supported targets.
