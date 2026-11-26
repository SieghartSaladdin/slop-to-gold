---
name: slop-to-gold
description: >-
  Single entry-point orchestrator for starting a new AI-assisted project (greenfield)
  or upgrading an existing repository into a high-trust, deterministic engineering
  environment. Routes work phase-by-phase to the specialist skills
  (correction-to-check, enforceable-architecture, runtime-verification-harness,
  codebase-gardening, and formal-spec-verification) without duplicating their rules.
  Use when starting a new project from scratch, bootstrapping an agent-ready repo, or
  running the full Slop-to-Gold workflow with one prompt.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.2.0"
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
more than any phase below, is what removes slop over time.

---

## Step 1: Detect Project Mode

Inspect the workspace root first:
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

## Handoff Summary

After completing any phase (or pausing between phases), report to the user:
1. Current mode (`greenfield` or `brownfield`) and phase completed
2. Deterministic gate result (pass/fail evidence, or "not run" with the reason)
3. Corrections promoted to checks during this phase
4. Next recommended phase and specialist skill
