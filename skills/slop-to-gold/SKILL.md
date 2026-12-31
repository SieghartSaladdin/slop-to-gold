---
name: slop-to-gold
description: >-
  Single entry-point orchestrator for starting a new AI-assisted project (greenfield)
  or upgrading an existing repository with automated checks, architecture boundaries,
  and runtime verification. Routes work phase by phase to the specialist skills
  (correction-to-check, enforceable-architecture, runtime-verification-harness,
  codebase-gardening, and formal-spec-verification) without duplicating their rules.
  Use when starting a new project from scratch, bootstrapping an agent-ready repo, or
  running the full Slop-to-Gold workflow with one prompt. Use when the user asks to
  build a feature or change how an app behaves, in any stack, even if they do not mention
  proof or screenshots. Also use when a non-expert
  says things like "my AI keeps making the same mistakes", "clean up my AI-written
  code", "make my project ready for AI agents", or "I saw this workflow online, set
  it up for me", in any language.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.4.0"
---

# Slop to Gold (Orchestrator)

This skill is a **lightweight bridge**. It decides the right phase order and exit gates,
then delegates execution to the specialist skills on demand. Never rewrite or improvise
their procedures here.

## Specialist Skills Directed by This Bridge

| Skill | Role |
| :--- | :--- |
| `correction-to-check` | The always-on loop: every user correction becomes a deterministic guard |
| `enforceable-architecture` | Directory boundaries, API bans, root-cause lint rules |
| `runtime-verification-harness` | User-facing Feature Map, reusable CLI driver, visual/runtime proof |
| `codebase-gardening` | Inverse Trust Pyramid audit, weed removal, CI ratchet baseline |
| `formal-spec-verification` | Optional: statecharts, invariants, TLA+ / Lean / UI property checks |

> **Progressive Loading Rule:** Activate only the specialist skill for the **current phase**.
> Do not load all of them into context up front.

> **Missing Skill Rule:** If a phase's specialist skill is not installed, tell the user
> which one is missing and how to add it
> (`npx skills add SieghartSaladdin/slop-to-gold --skill <name>`). Do not improvise its
> procedure from memory; skip the phase, mark its gate as "not run", and continue.

---

## Always On: The Correction Loop

In every phase and after the workflow ends, whenever the user corrects the agent or the
same review comment appears twice, run `correction-to-check` before continuing. This loop,
more than any phase below, is what removes slop over time. If the message was only a
correction, stop after the loop and report; do not start a path.

## Always On: The Reminder

Installed as a plugin, this suite puts a short reminder in every session. Installed as
copied skills, it cannot. After the first finished phase or feature, if no slop-to-gold
reminder is in your context, offer once to add [assets/reminder.md](./assets/reminder.md)
to the project's `AGENTS.md` or `CLAUDE.md`, and add it only if the user agrees.

---

## Step 0: Pick Guided or Expert Mode

**Guided mode is the default.** Switch to expert mode only when the user already uses
terms like lint rules, CI, baselines, or invariants, or asks for the full workflow.

In guided mode:
1. **Speak the user's language.** Reply in the language the user writes in. Translate
   the plain-language phrases below; never show the jargon in the right column unless
   the user asks.
2. **Ask nothing up front.** Detect the project type, stack, and mode from the files.
   Ask only when an action would change their CI or delete code.
3. **Start with one small win:** run Phase 1 of the matching path, then show at most
   three findings as "the patterns your AI is most likely to copy", each with one
   sentence on why it matters and one file location.
4. **One phase per turn (Paths A and B).** Finish a phase, explain in one or two sentences what changed
   and what it protects against, then recommend exactly one next step and wait.
5. **Teach the loop once:** after the first phase, tell the user that whenever they
   correct the AI, they can say "make this a check" (in their own words) and the
   correction will be turned into an automatic guard.

| Say this to the user | Instead of |
| :--- | :--- |
| "automatic check that stops the AI from repeating this" | lint rule, deterministic guard |
| "a snapshot of today's problems, so only new ones fail" | baseline, ratchet |
| "proof it works: screenshots and a pass/fail result" | runtime verification artifacts |
| "a map of your app's features in your own words" | feature map |
| "a diagram of the steps a user goes through" | statechart |
| "this step passed / did not pass" | exit gate |

---

## Step 1: Detect Project Mode

If the user asked for a feature or a change to one, follow **Path C**, whether or not the
project has been set up. Otherwise inspect the workspace root:
- **Greenfield (New / Empty Project):** No existing application source code yet → follow **Path A**.
- **Brownfield (Existing Repository):** Active codebase already exists → follow **Path B**.

---

## Path A: Starting a New Project (Greenfield)

Execute phases in order. Do not advance until the current phase gate passes.

1. **Phase 1: Day 0 Guardrails** → Activate `enforceable-architecture`
   - **Goal:** Establish explicit runtime/layer directories, strict lint & boundary rules, and a minimal `AGENTS.md` before writing product features.
   - **Exit Gate:** Negative lint test fails as expected; clean repo passes lint/typecheck.
2. **Phase 2: Runtime Proof on Feature #1** → Activate `runtime-verification-harness`
   - **Goal:** Create `feature-map.json` and a reusable verification CLI as soon as the first feature runs.
   - **Exit Gate:** `validate_feature_map.py` returns `"status": "ok"` and the CLI emits pass/fail JSON + visual/runtime proof.
3. **Phase 3: Gardening Baseline** → Activate `codebase-gardening`
   - **Goal:** Record the first weed baseline and wire the audit ratchet into CI.
   - **Exit Gate:** `audit_weeds.py --baseline ... --fail-on-increase` exits `0` in CI.
4. **Optional: Prove Critical Flows** → Activate `formal-spec-verification`
   - **When:** Only if a flow is concurrent, multi-device, or algorithmically tricky, or the user asks for a statechart.
   - **Exit Gate:** User reviewed the statechart and invariants; any model/proof/property check ran with zero counterexamples or documented bounds.

---

## Path B: Upgrading an Existing Repository (Brownfield)

When dropped into an existing codebase, clear weeds before automating, so agents stop
copying them:

1. **Phase 1: Baseline Audit** → Activate `codebase-gardening`
   - **Exit Gate:** Weed report saved as a baseline file, with third-party paths excluded, and the top weed classes listed for the user.
2. **Phase 2: Block Recurring Bug Classes** → Activate `enforceable-architecture`
   - **Exit Gate:** For each chosen class, a rule exists, its negative check fails on a real past occurrence, and the ratchet blocks new occurrences in CI.
3. **Phase 3: Shift Review to Artifacts** → Activate `runtime-verification-harness`
   - **Exit Gate:** Feature map validates and the verification CLI produces proof for at least one existing critical feature.
4. **Optional: Prove Critical Flows** → Activate `formal-spec-verification`
   - **When and Exit Gate:** Same as Path A.

---

## Path C: Building a Feature (Every Request)

For users who direct the product and review what they can see. They judge the look and feel;
this path covers what a screenshot hides. It is the same for every stack and kind of app.
Run all steps in one turn, in guided mode too.

1. **Scenarios first** → Activate `runtime-verification-harness`
   - Add or update the feature in `feature-map.json`, with scenarios derived from what it touches.
   - **Exit Gate:** `validate_feature_map.py --feature <id>` returns `"status": "ok"` before any feature code is written.
2. **Build** the feature, then run every guard the project already has (compiler, linter, tests).
   - **Exit Gate:** All pass with no new suppressions. If the project has none, confirm it at least compiles or parses, and list the missing guards under "not checked" in the report.
3. **Prove** each scenario against the running app with the verification CLI (build it now if the project has none), and send in a second agent when that skill calls for it.
   - **Exit Gate:** `validate_feature_map.py --feature <id> --evidence <results.json>` returns `"status": "ok"`.
4. **Report** in the user's language, in this order:
   - What was built, in one sentence.
   - One line per scenario: what was tried, passed or did not pass, and its screenshot or measured number.
   - What was not checked, and why.
   - What to look at for taste: the one or two screens that need the user's eye.
5. **After the review:** visual changes go back to step 2. A repeated correction goes to `correction-to-check`.

If the same check still fails after three different fixes, stop fixing it, finish the other
scenarios, and send the report with that scenario marked as not passed, what was tried, and
the likely cause. Never drop the scenario, loosen its budget, or hold back the report to
make it look finished.

---

## Handoff Summary

Path C uses its own report above. For Paths A and B:

In guided mode, give this as three short plain-language sentences in the user's language:
what changed, whether it passed, and the one next step. In expert mode, after completing
any phase (or pausing between phases), report:
1. Current mode (`greenfield` or `brownfield`) and phase completed
2. Deterministic gate result (pass/fail evidence, or "not run" with the reason)
3. Corrections promoted to checks during this phase
4. Next recommended phase and specialist skill
