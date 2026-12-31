# Contributing to Slop to Gold

Contributions are welcome: new skills, sharper deterministic scripts, language-specific lint recipes, or verification harness templates.

## Skill Standard

All skills follow the [Agent Skills open specification](https://agentskills.io/):

- One directory per skill under `skills/<skill-name>/`
- Required `SKILL.md` with YAML frontmatter (`name`, `description`, `license`, `metadata`)
- `name` must match the folder name (`a-z`, `0-9`, `-`, max 64 chars)
- `description` must be <= 1024 chars, written in third person, and state both **what** the skill does and **when** to trigger it
- Keep `SKILL.md` body concise (<= 500 lines); place deep documentation in `references/`, templates in `assets/`, and deterministic helpers in `scripts/`

## Local Verification

Before opening a pull request, run the deterministic validator and the helper script tests:

```bash
python scripts/validate_skills.py
python -m unittest discover -s tests
```

All checks must pass with zero errors.
