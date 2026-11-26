---
name: codebase-gardening
description: >-
  Audit a codebase through the Inverse Trust Pyramid to find and eliminate AI agent
  "weeds" (anti-patterns, nuance-heavy APIs, comment-justified hacks, timer patches,
  comment-heavy files, and bloated prose rules) and convert recurring agent mistakes into
  deterministic checks. Use when auditing codebase health for AI coding agents, cleaning
  tech debt that agents keep copying, tightening AGENTS.md/rules, or moving from low-trust
  review to high-trust autonomous shipping.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.1.0"
---

# Codebase Gardening

Treat the codebase as the single largest input to AI coding agents. Any workaround,
anti-pattern, or deprecated pattern left in the repo looks like an established convention
and will be replicated rapidly by future agents.

## Workflow

### 1. Run the Deterministic Weed Audit

The scanner lives in this skill's own directory, not in the target project. Run it with the
skill directory path while pointing `--root` at the project:

```bash
python <this-skill-dir>/scripts/audit_weeds.py --root <repo-path> --output weeds-baseline.json
```

It reads files through `git ls-files`, so `.gitignore` is respected, including nested git
repositories under a plain parent folder. Committed third-party code (vendored themes,
generated clients) is still scanned: skip it with `--exclude 'src/assets/*'` (repeatable).

Inspect the JSON report (`summary`, `findings`, `comment_density_top`, `prose_rules`):
- **Imperative timer patches**: `setTimeout`, `setInterval`, `requestAnimationFrame`, `requestIdleCallback`
- **Nuance-heavy APIs**: e.g., `useEffect` in product code
- **Lint/type suppressions**: `eslint-disable`, `@ts-ignore`, `noqa`, `@phpstan-ignore`, `phpcs:ignore`, `rubocop:disable`, and similar
- **Justification comments**: comments containing "workaround", "hack", "for now", "unfortunately", "not ideal", and similar phrases that excuse a quick fix
- **Comment density**: files where prose comments make up a large share of lines; comments go stale and give agents a place to rationalize hacks
- **Bloated prose rules**: `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, and rule folders measured by word count, plus a count of absolute markers (`NEVER`, `ALWAYS`, `MUST`) that often signal one-off corrections hardened into rules

### 2. Classify Findings Using the Inverse Trust Pyramid

Read [references/trust-pyramid.md](./references/trust-pyramid.md) before proposing fixes.
Promote every recurring agent failure as high up the deterministic stack as possible:

1. **Codebase / API design** (best): remove the footgun or wrap it in a safe internal API.
2. **Static & automated checks**: lint rule, type constraint, dependency boundary, or test.
3. **Runtime / formal verification**: executable check that proves invariants at runtime or spec level.
4. **Prose rules (`AGENTS.md` / skills)** (last resort): only for decisions that genuinely require judgment.

### 3. Convert Corrections into Deterministic Checks

For each high-impact weed category found in Step 1, follow the `correction-to-check` skill:
1. **Block new occurrences first**: add a lint rule, compiler flag, or CI ratchet with a root-cause error message (hand off complex boundary rules to the `enforceable-architecture` skill).
2. **Pull existing weeds**: refactor existing instances so agents stop copying bad examples.
3. **Prune stale prose**: delete lines in `AGENTS.md`, rule docs, or code comments that are now enforced by code.

### 4. Verify Improvement Against the Baseline

```bash
python <this-skill-dir>/scripts/audit_weeds.py --root <repo-path> --baseline weeds-baseline.json --fail-on-increase
```

The `comparison.delta` field shows the change per category; exit code `2` means a category
grew. Confirm targeted counts decreased (or hit zero for newly banned patterns) and that the
project's tests and linters pass. The same command works as a CI ratchet: old weeds are
tolerated, new ones fail the build.
