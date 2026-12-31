---
name: correction-to-check
description: >-
  Turn a correction the user just gave an AI coding agent into a deterministic guard
  (API redesign, type, lint rule with a root-cause message, or test) instead of another
  line of prose, using a ratchet so existing violations do not block CI. Use when the
  user corrects the agent ("don't do X", "we never use Y here", "you did this again"),
  when the same review comment appears a second time, or when about to add a rule to
  AGENTS.md, CLAUDE.md, or code comments.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.1.0"
---

# Correction to Check

The core loop of the Slop to Gold approach: every time a human corrects an agent, the
repository should change so the next agent cannot make the same mistake. A correction
that only lives in chat, a comment, or `AGENTS.md` will be forgotten or over-applied.

## Workflow

### 1. Name the Mistake Class

Write one sentence describing the class, not the instance: "UI components schedule work
with raw timers" rather than "line 42 uses setTimeout". Then decide whether it is a class
yet:

- **Seen twice or more** (this correction, earlier reviews, reverts, existing code): treat it
  as a class, fix the instance, and continue.
- **Seen once:** fix the instance, note it in the handoff, and stop. Do not turn a single
  correction into a repo-wide rule; agents over-rotate on one-off feedback.

Search the codebase for existing occurrences so you know how large the class is.

### 2. Pick the Highest Guard That Works

Try each level in order and stop at the first one that makes the mistake impossible or
immediately loud:

1. **Remove it by design:** delete the old way, give the task one sanctioned API, hide the
   internal so the wrong import fails.
2. **Reject it statically:** type constraint, compiler flag, dependency-boundary rule, or a
   lint rule whose error message names the sanctioned alternative. If the stack has no
   linter for it, a small script that scans the files and fails does the same job. See
   "What Counts as a Guard" in the `enforceable-architecture` skill.
3. **Catch it at runtime:** a test that exercises the behavior, not the implementation.
4. **Prose, last:** only when the decision needs judgment. Add one short line with an
   example of the failure, never a paragraph.

### 3. Ratchet Existing Violations

If the pattern already appears many times, do not weaken the rule and do not block the
change on a full cleanup. Make the check fail only when the count grows:

```bash
python <codebase-gardening-skill-dir>/scripts/audit_weeds.py --root . --output weeds-baseline.json
python <codebase-gardening-skill-dir>/scripts/audit_weeds.py --root . --baseline weeds-baseline.json --fail-on-increase
```

or use the linter's own baseline/allowlist file. `audit_weeds.py` only covers its own
patterns in code files; for any other guard, save today's number per file and fail when a
number grows or a new file breaks the rule. Lower the baseline as old instances are
cleaned up.

### 4. Prove the Guard Catches the Real Mistake

1. Reintroduce the exact mistake the user corrected (or revert to the commit that had it)
   and confirm the check fails with your root-cause message.
2. Remove it and confirm the guard and every other check the project has pass.

A guard that has never failed on the real mistake is not proven.

### 5. Prune the Prose

Delete any line in `AGENTS.md`, rule files, or code comments that the new guard now
enforces. Report to the user: the mistake class, the guard level chosen, the negative-check
output, and which prose lines were removed.
