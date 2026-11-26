---
name: codebase-gardening
description: >-
  Audit a codebase through the Inverse Trust Pyramid to find and eliminate AI agent
  "weeds" (anti-patterns, nuance-heavy APIs, comment-justified hacks, timer patches,
  and bloated prose rules) and convert recurring agent mistakes into deterministic
  checks. Use when auditing codebase health for AI coding agents, cleaning tech debt
  that agents keep copying, tightening AGENTS.md/rules, or moving from low-trust
  review to high-trust autonomous shipping.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.0.0"
---

# Codebase Gardening

Treat the codebase as the single largest input to AI coding agents. Any workaround,
anti-pattern, or deprecated pattern left in the repo looks like an established convention
and will be replicated rapidly by future agents.

## Workflow

### 1. Run the Deterministic Weed Audit

Execute the bundled scanner against the target repository root:

```bash
python scripts/audit_weeds.py --root <repo-path>
```

Inspect the JSON report (`summary` and `findings`) covering:
- **Imperative timer patches**: `setTimeout`, `requestAnimationFrame`, `requestIdleCallback`
- **Nuance-heavy APIs**: e.g., `useEffect` in product code
- **Escape-hatch comments**: `eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `noqa`, `HACK`, `WORKAROUND`, `TEMP`
- **Bloated prose rules**: oversized `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, or rule markdown files

### 2. Classify Findings Using the Inverse Trust Pyramid

Read [references/trust-pyramid.md](./references/trust-pyramid.md) before proposing fixes.
Promote every recurring agent failure as high up the deterministic stack as possible:

1. **Codebase / API design** (best): remove the footgun or wrap it in a safe internal API.
2. **Static & automated checks**: lint rule, type constraint, dependency boundary, or test.
3. **Runtime / formal verification**: executable check that proves invariants at runtime or spec level.
4. **Prose rules (`AGENTS.md` / skills)** (last resort): only for decisions that genuinely require judgment.

### 3. Convert Corrections into Deterministic Checks

For each high-impact weed category found in Step 1:
1. **Block new occurrences first** — add a lint rule, compiler flag, or CI check with a root-cause error message (hand off complex boundary rules to the `enforceable-architecture` skill).
2. **Pull existing weeds** — refactor existing instances so agents stop copying bad examples.
3. **Prune stale prose** — delete any lines in `AGENTS.md` or rule docs that are now enforced by code.

### 4. Verify Improvement

Re-run the audit script and the project's test/lint suite:

```bash
python scripts/audit_weeds.py --root <repo-path>
```

Confirm that targeted finding counts decreased (or hit zero for newly banned patterns) and that all existing tests and linters pass.
