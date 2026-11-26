---
name: slop-to-gold
description: >-
  Single entry-point orchestrator for starting a new AI-assisted project (greenfield)
  or upgrading an existing repository into a high-trust, deterministic engineering
  environment. Routes work phase-by-phase to the four specialist skills
  (enforceable-architecture, formal-spec-verification, runtime-verification-harness,
  and codebase-gardening) without duplicating their rules. Use when starting a new
  project from scratch, bootstrapping an agent-ready repo, or running the full
  Slop-to-Gold workflow with one prompt.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.1.0"
---

# Slop to Gold (Orchestrator)

This skill is a **lightweight bridge**. It decides the right phase order and exit gates,
then delegates execution to the four specialist skills on demand—never rewrite or
improvise their procedures here.

## Specialist Skills Directed by This Bridge

| Skill | Role |
| :--- | :--- |
| `enforceable-architecture` | Directory boundaries, API bans, root-cause lint rules |
| `formal-spec-verification` | User-facing statecharts, invariants, TLA+ / Lean / UI property checks |
| `runtime-verification-harness` | User-facing Feature Map, reusable CLI driver, visual/runtime proof |
| `codebase-gardening` | Inverse Trust Pyramid audit, weed removal, prose-to-code promotion |

> **Progressive Loading Rule:** Activate only the specialist skill for the **current phase**.
> Do not load all four skills into context up front.

---

## Step 1: Detect Project Mode

Inspect the workspace root first:
- **Greenfield (New / Empty Project):** No existing application source code yet → follow **Path A**.
- **Brownfield (Existing Repository):** Active codebase already exists → follow **Path B**.

---

## Path A: Starting a New Project (Greenfield)

Execute phases in order. Do not advance until the current phase gate passes.

1. **Phase 1 — Day 0 Guardrails** → Activate `enforceable-architecture`
   - **Goal:** Establish explicit runtime/layer directories, strict lint & boundary rules, and a minimal `AGENTS.md` before writing product features.
   - **Exit Gate:** Negative lint test fails as expected; clean repo passes lint/typecheck.
2. **Phase 2 — Core Flow Intent** → Activate `formal-spec-verification`
   - **Goal:** Model the first critical user flow as a user-facing statechart with explicit safety/liveness invariants before coding it.
   - **Exit Gate:** User approves the statechart and invariants (plus formal/property check if the flow is async, multi-device, or algorithmic).
3. **Phase 3 — Runtime Proof on Feature #1** → Activate `runtime-verification-harness`
   - **Goal:** Create `feature-map.json` and a reusable verification CLI as soon as the first feature runs.
   - **Exit Gate:** `validate_feature_map.py` returns `"status": "ok"` and the CLI emits pass/fail JSON + visual/runtime proof.
4. **Phase 4 — Ongoing Gardening** → Activate `codebase-gardening`
   - **Goal:** Run periodic weed audits after shipping milestones; promote any repeated agent correction into deterministic code or lint checks.
   - **Exit Gate:** Weed audit report shows zero unmanaged regressions and `AGENTS.md` stays concise.

---

## Path B: Upgrading an Existing Repository (Brownfield)

When dropped into an existing codebase, reverse the entry order so weeds are cleared before automation:

1. **Phase 1 — Baseline Audit** → Activate `codebase-gardening`
2. **Phase 2 — Block Recurring Bug Classes** → Activate `enforceable-architecture`
3. **Phase 3 — Shift Review to Artifacts** → Activate `runtime-verification-harness`
4. **Phase 4 — Prove Critical Flows** → Activate `formal-spec-verification`

---

## Handoff Summary

After completing any phase (or pausing between phases), report to the user:
1. Current mode (`greenfield` or `brownfield`) and phase completed
2. Deterministic gate result (pass/fail evidence)
3. Next recommended phase and specialist skill
