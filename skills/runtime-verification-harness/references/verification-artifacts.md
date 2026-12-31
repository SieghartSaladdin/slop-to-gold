# Runtime Verification Artifacts & CLI Driver Guidelines

When agents ship hundreds of PRs, human reviewers should spend time reviewing **proof of
correctness**, not line-by-line boilerplate diffs.

## Why Reusable Custom CLIs Beat Ad-Hoc Agent Scripts

| Approach | Token Cost | Reliability | Testability |
| :--- | :--- | :--- | :--- |
| Agent writes fresh browser script per run | High (repeated boilerplate) | Flaky selectors & timing | None |
| Reusable CLI driver + Feature Map | Low (single short command) | Deterministic & consistent | Unit-testable |

## Browser and Driver Selection (No Forced Chrome or Playwright)

Run `scripts/detect_browsers.py --root <repo-root>` before creating a web verification CLI.
Reuse the browser already installed on the machine instead of downloading bundled binaries
with `npx playwright install chromium`.

| Browser / Target Family | Examples | Protocols & Reuse Path |
| :--- | :--- | :--- |
| Chromium-based | Brave, Chromium, Google Chrome, Microsoft Edge, Vivaldi, Opera, Thorium, Arc | Direct CDP (`--headless=new --remote-debugging-port=0`) or pass `executablePath` to `playwright-core` / `puppeteer-core` / Selenium (`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`) |
| Gecko-based | Firefox, LibreWolf, Zen Browser, Waterfox, Floorp | WebDriver BiDi via `geckodriver`, Selenium, WebDriverIO, or Playwright Firefox with `executablePath` |
| WebKit-based | Safari, GNOME Web (Epiphany) | `safaridriver` (macOS) or `WebKitWebDriver` (Linux) |
| Non-browser runtime | REST/GraphQL APIs, CLIs, workers, games, native desktop/mobile apps | Direct process/HTTP CLI driver, or the engine's own scripting + structured logs (skip browser automation) |

Override auto-detection at any time with `VERIFY_BROWSER_PATH=/path/to/browser` or
`detect_browsers.py --prefer brave` (or `firefox`, `edge`, `chromium`, etc.).

## Recommended Verification Evidence Bundle per PR

1. **Scenario Proof**: One screenshot, recording, or log per scenario in `feature-map.json`, plus a "before" shot when existing behavior changed.
2. **Runtime Health Proof (Browser Console/Network or App Logs)**:
   - Zero uncaught exceptions or unhandled promise rejections (captured via CDP, WebDriver BiDi, or native app logs)
   - Zero unexpected HTTP 4xx/5xx responses in any scenario (those listed in `expected_errors` are expected)
   - Performance budget check (e.g., startup time, interaction latency, no long main-thread tasks)
3. **Behavioral Proof**: Structured JSON output from the feature's `verify_command` showing every invariant in `feature-map.json` passed.
4. **Measured Budgets**: The recorded number for every scenario with a `budget`. A screenshot cannot prove speed, memory, or cost.
5. **State Visualization (when changing flows)**: Pair runtime artifacts with a user-facing statechart (see the `formal-spec-verification` skill).

## `results.json` Format

The project's verification CLI writes this file. Artifact paths are relative to it.
`status` is `pass`, `fail`, or `not-run`; `measured` is required when the scenario has a `budget`.

```json
{
  "results": [
    {
      "feature": "sidebar-chat-switcher",
      "scenario": "five-hundred-conversations",
      "status": "pass",
      "artifacts": ["five-hundred-conversations.png"],
      "measured": 112
    }
  ]
}
```

## Scaling Toward an Outer Verification Loop

Once the inner loop (codebase + lint + runtime verification) is clean:
- Trigger automated release fuzzing where an agent boots each candidate build, walks the Feature Map like a real user, files bug reports or fix PRs, and re-verifies against the same artifacts.
- Never automate this outer loop before the inner loop is reliable; automating a noisy inner loop only multiplies slop and burns verification tokens.
