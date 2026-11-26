---
name: formal-spec-verification
description: >-
  Apply lightweight formal verification, user-facing statecharts, and UI property-based
  testing to prove system invariants and confirm AI agents understood product intent
  before shipping. Covers Mermaid statecharts for human review, TLA+ model checking for
  distributed/multi-device flows, Lean proofs for critical algorithms, and property-based
  UI testing (e.g., Bombadil). Use when the user asks for a statechart, invariants, model
  checking, or proofs, or when designing a new multi-step, concurrent, or multi-device
  flow whose bugs ordinary tests keep missing. Not for routine debugging or simple CRUD
  screens.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.1.0"
---

# Formal Specification & State Verification

AI coding agents dramatically lower the cost of writing and maintaining formal specs,
turning historically expensive verification tools into practical everyday guardrails.
Use formal methods as an **additional verification layer**—never a silver bullet—to prove
invariants and verify that the agent actually understood user intent.

## Workflow

### 1. Pick the Right Verification Layer

Read [references/formal-methods-playbook.md](./references/formal-methods-playbook.md) to
match the problem to the lightest tool that catches the bug class:

- **User-facing Statechart (Mermaid)**: The lightest option and a review aid, not a gate.
  Draw states from the user's point of view so a reviewer can check the agent understood
  the intent, alongside screenshots/videos. Skip it for single-screen or CRUD changes.
- **TLA+ Model Checking**: Use for concurrent, asynchronous, or multi-device flows (e.g.,
  cross-device notifications, sync engines, auth token refresh, distributed queues).
- **Lean Proofs**: Use for pure, tricky algorithms where edge cases cause subtle defects
  (e.g., list virtualization math without flicker/jitter, CRDT merge rules, schedulers).
- **UI Property-Based Testing (e.g., Bombadil / fast-check)**: Use to fuzz interactive UI
  sequences against temporal invariants ("no blank screen", "no stuck loading state").

### 2. Write Explicit Invariants Before Code

State 3–7 concrete invariants in plain language first, then encode them formally:
- **Safety invariants** ("bad thing never happens": e.g., never deliver duplicate unread badge counts across devices; viewport scroll offset never produces negative item heights).
- **Liveness properties** ("good thing eventually happens": e.g., every pending upload reaches `synced` or `failed` with a retry path).

### 3. Model, Check, and Map Counterexamples to Code

1. Generate the user-facing statechart diagram and verify transitions with the user/reviewer.
2. Run the model checker (`tlc`), proof checker (`lean` / `lake build`), or property-based test runner.
3. For every counterexample or failing trace found:
   - Fix the spec if the intent was underspecified, **or**
   - Fix the implementation and add a regression test reproducing the exact counterexample trace.

### 4. Attach Proof to Review Artifacts

Include in the PR or report:
- The user-facing statechart diagram
- The list of verified invariants
- Exact checker command and zero-counterexample output (or any explicitly documented assumptions/bounds)
