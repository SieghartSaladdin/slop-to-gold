# AGENTS.md

Minimal judgment guidelines for contributors and AI agents working on `slop-to-gold`.
Everything enforceable lives in `scripts/validate_skills.py`. Run it instead of guessing.

## Deterministic Verification

After any change to `skills/`, plugin manifests, or helper scripts, run:

```bash
python scripts/validate_skills.py
python -m unittest discover -s tests
```

## Judgment Rules (Prose Only Where Static Checks Cannot Decide)

1. Keep each `SKILL.md` concise and procedural; move deep examples, templates, and rubrics into `references/` or `assets/`.
2. Every helper script in `scripts/` must use Python 3 standard library only, support `--help`, and emit machine-readable JSON on stdout.
3. Prefer deterministic checks over prose rules: if a formatting or structure mistake repeats, add a check to `scripts/validate_skills.py` rather than expanding this file.
