# Runtime Verification Artifacts & CLI Driver Guidelines

When agents ship hundreds of PRs, human reviewers should spend time reviewing **proof of
correctness**, not line-by-line boilerplate diffs.

## Why Reusable Custom CLIs Beat Ad-Hoc Agent Scripts

| Approach | Token Cost | Reliability | Testability |
| :--- | :--- | :--- | :--- |
| Agent writes fresh browser script per run | High (repeated boilerplate) | Flaky selectors & timing | None |
| Reusable CLI driver + Feature Map | Low (single short command) | Deterministic & consistent | Unit-testable |

## Recommended Verification Evidence Bundle per PR

1. **Visual Proof**: Before/after screenshots or short screen recording covering the changed user flow.
2. **Runtime Health Proof (CDP / App Logs)**:
   - Zero uncaught exceptions or unhandled promise rejections
   - Zero unexpected HTTP 4xx/5xx responses during the happy path
   - Performance budget check (e.g., startup time, interaction latency, no long main-thread tasks)
3. **Behavioral Proof**: Structured JSON output from the feature's `verify_command` showing every invariant in `feature-map.json` passed.
4. **State Visualization (when changing flows)**: Pair runtime artifacts with a user-facing statechart (see the `formal-spec-verification` skill).

## Scaling Toward an Outer Verification Loop

Once the inner loop (codebase + lint + runtime verification) is clean:
- Trigger automated release fuzzing where an agent boots each candidate build, walks the Feature Map like a real user, files bug reports or fix PRs, and re-verifies against the same artifacts.
- Never automate this outer loop before the inner loop is reliable; automating a noisy inner loop only multiplies slop and burns verification tokens.
