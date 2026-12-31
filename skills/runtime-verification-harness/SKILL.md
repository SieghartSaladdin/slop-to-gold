---
name: runtime-verification-harness
description: >-
  Build a token-efficient runtime verification harness for AI coding agents: author a
  user-facing Feature Map for shared vocabulary, detect already-installed local browsers
  and drivers (Brave, Chromium, Chrome, Edge, Vivaldi, Opera, Firefox, LibreWolf, Zen,
  Safari, or non-browser CLI/HTTP runners) instead of forcing Chrome or Playwright
  downloads, wrap repetitive checks in reusable testable CLI drivers, and collect
  visual/runtime proof artifacts (screenshots, videos, console/network logs) so code
  review focuses on verification evidence instead of raw diffs. Use when setting up
  agent self-verification, creating a feature map, or shrinking PR review to artifacts.
license: MIT
metadata:
  author: SieghartSaladdin
  version: "1.2.0"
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
- `scenarios`: the situations to prove, each with an `id`, a `kind` (`happy`, `edge`, `failure`, or `load`), and what the user should `expect` to see
- `verify_command`: deterministic command that exercises the feature

Derive the scenarios from what the feature touches, using
[references/deriving-scenarios.md](./references/deriving-scenarios.md). It works for any
stack or kind of app. List errors a `failure` scenario causes on purpose in
`expected_errors`, so the rest of the log can still be required to be clean.

Validate the Feature Map deterministically:

```bash
python <this-skill-dir>/scripts/validate_feature_map.py --file <path-to-feature-map.json> --feature <id-being-built>
```

`--feature` rejects a feature that lacks a `happy`, `edge`, or `failure` scenario. Without
it, older features that have no scenarios are only listed in `features_without_scenarios`.

### 2. Detect Available Browsers and Drivers First

Never assume Google Chrome is installed or download Playwright's bundled browser by default:
1. For API, CLI, library, or native non-browser apps, drive the native runtime directly and skip browser automation.
2. For web/UI apps, run [scripts/detect_browsers.py](./scripts/detect_browsers.py) before choosing a driver:

```bash
python <this-skill-dir>/scripts/detect_browsers.py --root <repo-root>
```

3. Reuse the user's detected browser (`recommended` or `--prefer <id>` / `VERIFY_BROWSER_PATH`):
   - **Chromium-family** (Brave, Chromium, Chrome, Edge, Vivaldi, Opera, Thorium, Arc): all support CDP (`--remote-debugging-port`) and `executablePath` in `playwright-core`, `puppeteer-core`, or direct CDP scripts with zero browser download.
   - **Gecko-family** (Firefox, LibreWolf, Zen, Waterfox, Floorp): drive via WebDriver BiDi (`geckodriver`), Selenium, or Playwright Firefox pointed at the installed binary.
   - **WebKit-family** (Safari, GNOME Web/Epiphany): drive via `safaridriver` or `WebKitWebDriver`.
4. Reuse whatever automation package is already in the repo (`detected_drivers`) or a lightweight direct CDP / WebDriver BiDi script. Only suggest installing a browser or Playwright's managed binary if `detect_browsers.py` returns `"none_found"` or the user asks for cross-browser CI coverage.

### 3. Encapsulate Driving Logic in Reusable Custom CLIs

Instead of letting agents rewrite ad-hoc browser scripts or hardcode Chrome/Playwright on every run:
1. Build a small project CLI (e.g., `scripts/verify-cli.*`) with focused subcommands (`launch`, `navigate <feature-id>`, `assert-invariants`, `capture-artifact`).
2. Read the browser path from `VERIFY_BROWSER_PATH` or `detect_browsers.py` so the same CLI works on Brave, Chromium, Chrome, Edge, Firefox, Safari, and CI without edits.
3. Keep the driver deterministic, unit-testable, and structured-JSON-emitting so agents reuse it across runs with minimal token overhead.
4. Expose human debugging primitives (console errors, uncaught exceptions, failed network calls, performance marks, main-thread long tasks via CDP, WebDriver BiDi, or native app logs).

### 4. Capture Reviewable Verification Artifacts

Read [references/verification-artifacts.md](./references/verification-artifacts.md) for the
evidence bundle standard. For any UI or runtime behavior change, require the agent to
produce:
- One artifact per scenario: a screenshot or recording where there is a screen, a log or output file where there is not
- A `results.json` written by the verification CLI, never by hand
- Zero console errors, uncaught exceptions, or regression warnings beyond `expected_errors` and those already present in a run from before the change

Then check that no scenario was skipped, failed, over budget, or left without proof:

```bash
python <this-skill-dir>/scripts/validate_feature_map.py --file <path-to-feature-map.json> --feature <id> --evidence <path-to-results.json>
```

### 5. Have a Second Agent Try to Break It

Do this when the feature handles money, accounts, private data, saved data, several users at
once, or a paid or streaming external service. Skip it otherwise and say so in the report.

1. Start a fresh agent with the feature map entry and the running app, not the builder's reasoning. Without subagents, do a separate pass yourself and call it a self-check.
2. Ask it to break the feature with the questions in `deriving-scenarios.md` and return the steps to reproduce each break.
3. Add each real break to `scenarios` before fixing it, so it is proven from now on.

### 6. Verify the Harness End-to-End

1. Run `python <this-skill-dir>/scripts/validate_feature_map.py --file <path-to-feature-map.json>` and confirm `"status": "ok"`.
2. Execute the project's verification CLI against a running build using the detected browser/runtime and inspect the generated artifacts to verify they capture real runtime state.
