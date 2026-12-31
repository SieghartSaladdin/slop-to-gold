# Boundary & Lint Rule Patterns

Concrete, adaptable recipes for encoding organic architecture into deterministic checks.

## 1. Ban Nuance-Heavy APIs in Product Code (ESLint Flat Config)

Ban `useEffect` and imperative timers in product code while permitting them inside your
vetted framework/primitives directory:

```js
// eslint.config.js
export default [
  {
    files: ["src/**/*.{ts,tsx}"],
    ignores: ["src/framework/**"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "react",
              importNames: ["useEffect"],
              message:
                "Direct useEffect is banned in product code. Use a framework primitive from src/framework/ (derived state, event handlers, or data hooks) to fix the root cause.",
            },
          ],
        },
      ],
      "no-restricted-globals": [
        "error",
        {
          name: "setTimeout",
          message:
            "Imperative timers cause race conditions and GC churn. Model state transitions declaratively or use src/framework/scheduler.",
        },
        {
          name: "requestAnimationFrame",
          message:
            "Do not patch layout/render timing with requestAnimationFrame in product code. Use src/framework/animation.",
        },
      ],
    },
  },
];
```

## 2. Enforce Runtime Directory Boundaries (Electron / Full-Stack)

Encode runtime context in top-level folder names (`electron-main/`, `electron-renderer/`,
`shared/`) and ban illegal cross-imports with `dependency-cruiser` or ESLint:

```js
// .dependency-cruiser.cjs
module.exports = {
  forbidden: [
    {
      name: "no-main-in-renderer",
      comment:
        "Renderer code must never import Electron main-thread modules. Expose a typed IPC contract in src/shared/ipc/ instead.",
      severity: "error",
      from: { path: "^src/electron-renderer" },
      to: { path: "^src/electron-main" },
    },
    {
      name: "no-renderer-in-main",
      comment:
        "Main-thread code must never import renderer UI modules. Move shared types to src/shared/.",
      severity: "error",
      from: { path: "^src/electron-main" },
      to: { path: "^src/electron-renderer" },
    },
  ],
};
```

## 3. Block Escape-Hatch Comments & Lint Suppressions

Stop agents from writing comments to excuse workarounds instead of fixing root causes:

- **ESLint**: Enable `@eslint-community/eslint-comments/no-use` (`allow: []`) so inline
  `eslint-disable` comments fail CI outside explicitly allowlisted framework files.
- **TypeScript**: Enable `@typescript-eslint/ban-ts-comment` with `ts-ignore: true` and
  `ts-nocheck: true`.
- **Python (Ruff)**: Enable `PGH003` (blanket `# type: ignore`), `PGH004` (blanket `# noqa`),
  and `TID251` (`flake8-tidy-imports.banned-api`) for banned internal/nuance-heavy APIs.

## 4. Writing Agent-Friendly Lint Error Messages

Every custom lint message should contain three parts:
1. **What** is forbidden (`Direct setTimeout in UI components is banned`).
2. **Why** it hurts the system (`masks state races and causes GC jank`).
3. **Where** the sanctioned root-cause fix lives (`use src/framework/scheduler or derive state directly`).

Agents read lint output verbatim during their inner loop. Clear error messages steer them
to the right fix in one iteration without burning tokens on retries.

## 5. When No Linter Fits: Scan the Files

This one limits prompt length. Swap the file pattern and the test to guard asset sizes, raw
colors, scene names, or missing translations in any project.

```python
# scripts/check_prompts.py
import sys
from pathlib import Path

LIMIT = 800
files = sorted(Path("prompts").rglob("*.txt"))
if not files:
    sys.exit("No prompt files found in prompts/. Fix the path in this check.")

bad = [(f, n) for f in files if (n := len(f.read_text(encoding="utf-8").split())) > LIMIT]
for f, n in bad:
    print(f"{f}: {n} words, limit {LIMIT}. Long prompts bury the key rules. Merge overlapping rules; do not raise the limit or split the file.")
sys.exit(1 if bad else 0)
```

Fail when nothing matches the pattern, as above. Otherwise a renamed folder turns the guard
off without anyone noticing.
