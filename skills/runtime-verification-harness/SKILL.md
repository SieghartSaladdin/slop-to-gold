---
name: runtime-verification-harness
description: >-
  Build a token-efficient runtime verification harness for AI coding agents: author a
  user-facing Feature Map for shared vocabulary, wrap repetitive browser/app checks in
  reusable testable CLI drivers (e.g., over Chrome DevTools Protocol), and collect
  visual/runtime proof artifacts (screenshots, videos, console/network logs) so code
  review focuses on verification evidence instead of raw diffs. Use when setting up
  agent self-verification, creating a feature map, or shrinking PR review to artifacts.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.0.1"
---

# Runtime Verification Harness

Give AI agents the same runtime feedback loops human engineers rely on (running the live
app, driving it deterministically, and producing inspectable artifacts) so reviewers check
proof of behavior rather than reading thousands of diff lines.

## Workflow

### 1. Create or Update the User-Facing Feature Map

Agents waste tokens guessing what "the thingy in the left sidebar" refers to.
Create a canonical `feature-map.json` at the repo root (or `docs/feature-map.json`) by
adapting [assets/feature-map.template.json](./assets/feature-map.template.json).

Each feature entry must define:
- `id`: stable kebab-case identifier shared between humans, prompts, and tests
- `user_name`: the exact label or phrase a user would say
- `entry_point`: route, command, or UI surface to reach it
- `selectors_or_anchors`: stable `data-testid` / ARIA roles / CLI subcommands
- `key_invariants`: observable assertions that must hold after interaction
- `verify_command`: deterministic command that exercises the feature

Validate the Feature Map deterministically:

```bash
python <this-skill-dir>/scripts/validate_feature_map.py --file <path-to-feature-map.json>
```

### 2. Encapsulate Driving Logic in Reusable Custom CLIs

Instead of letting agents rewrite ad-hoc Playwright/CDP scripts on every run:
1. Build a small project CLI (e.g., `scripts/verify-cli.*`) with focused subcommands (`launch`, `navigate <feature-id>`, `assert-invariants`, `capture-artifact`).
2. Keep the driver deterministic, unit-testable, and structured-JSON-emitting so agents reuse it across runs with minimal token overhead.
3. Expose human debugging primitives (Chrome DevTools Protocol console errors, failed network calls, performance marks, main-thread long tasks).

### 3. Capture Reviewable Verification Artifacts

Read [references/verification-artifacts.md](./references/verification-artifacts.md) for the
evidence bundle standard. For any UI or runtime behavior change, require the agent to
produce:
- Before/after screenshots or a short interaction recording
- Structured pass/fail JSON from the verification CLI
- Zero unexpected console errors, uncaught exceptions, or regression warnings

### 4. Verify the Harness End-to-End

1. Run `python <this-skill-dir>/scripts/validate_feature_map.py --file <path-to-feature-map.json>` and confirm `"status": "ok"`.
2. Execute the project's verification CLI against a running build and inspect the generated artifacts to verify they capture real runtime state.
