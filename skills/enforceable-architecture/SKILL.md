---
name: enforceable-architecture
description: >-
  Eliminate recurring AI agent bug classes structurally using directory-level context
  boundaries, dependency graph rules, bans on nuance-heavy APIs, and custom lint rules
  with root-cause error messages instead of explanatory comments. Use when agents keep
  violating layer boundaries, misusing tricky APIs (such as React useEffect or raw timers),
  leaving workaround comments, or when encoding architectural constraints in CI.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.2.0"
---

# Enforceable Architecture

Turn architectural lessons into hard, machine-enforced walls so agents do the right thing
by default and entire classes of defects disappear from human code review.

## Core Principles

1. **Ban nuance-heavy APIs in product code.** If an API requires subtle mental models to
   use safely (e.g., `useEffect`, raw `setTimeout`, direct SQL/IPC calls), restrict it to
   a tiny vetted framework/infrastructure layer and ban it everywhere else.
2. **Encode context in directory structure.** Name top-level boundaries explicitly by
   runtime or trust zone (e.g., `electron-main/` vs `electron-renderer/`, `server/` vs
   `client/`, `domain/` vs `infra/`) and forbid cross-boundary imports statically.
3. **Replace comments with lint rules.** Comments go stale, cannot fail CI, are rarely
   read, and give agents a place to rationalize hacks. Treat comments in product code as
   the exception: keep only the rare *why* that the code cannot show, and move every
   "don't do X here" note into a lint rule whose error message explains *why* and points
   directly to the sanctioned fix.

## What Counts as a Guard

"Lint rule" in this suite means a way of working, not a tool. Anything that does these four
things is a guard, in any language, engine, or file type:

1. **Detect:** recognizes the mistake by machine, without anyone reading the work.
2. **Block:** runs on its own and stops the work before it reaches the user.
3. **Redirect:** its message names the right way to do it.
4. **Prove:** has been seen failing on the real mistake and passing once it is fixed.

Build it with the strongest thing the project already has, in this order: the compiler or
type system, the linter it already uses, its test runner or build step, then a small script
that scans the files and exits non-zero. A missing linter is never a reason to skip the guard.

The mistake does not have to be code. The same four steps guard colors outside the design
tokens, scenes or assets over a size limit, prompts over a token budget, missing
translations, or files in the wrong folder.

## Workflow

### 1. Identify the Bug Class to Eliminate

Pick one concrete failure mode observed in agent PRs (e.g., main-thread code imported into
renderer, timer hacks masking state bugs, direct DB access from route handlers, or
comment-justified lint suppressions).

### 2. Design the Structural Constraint

Consult [references/boundary-and-lint-patterns.md](./references/boundary-and-lint-patterns.md)
for worked examples in ESLint, dependency-cruiser, Ruff, and a plain file scan. For any other stack, keep the
rule and the message, and express them with that stack's own checker.

Every rule you introduce must include:
- **Exact forbidden surface** (import path, symbol, or comment pattern).
- **Allowed escape hatch scope** (only inside the dedicated framework/adapter folder, never ad-hoc inline ignores).
- **Actionable root-cause error message** telling the agent *which sanctioned API or pattern to use instead*.

### 3. Enforce Before Refactoring

1. Add the guard where it runs on its own: the project's CI, lint config, build step, or pre-commit hook. Without CI, also call it from the command agents already run to verify work, because a hook fires only on commit, can be skipped, and must be enabled in each clone.
2. If legacy violations exist, scope a temporary allowlist file or baseline; never weaken the rule for new files.
3. Refactor existing violations and remove the baseline allowlist.

### 4. Verify Enforcement Negatively and Positively

1. **Negative check (must fail):** Reintroduce a real past occurrence of the mistake (from a revert, review comment, or the code you just refactored), or write a unit test for a custom lint rule using that occurrence, and run the linter to confirm the error triggers with your root-cause message. A made-up violation proves less than the one agents actually wrote.
2. **Positive check (must pass):** Remove the temporary violation and run the full lint, typecheck, and test commands to verify green CI.
