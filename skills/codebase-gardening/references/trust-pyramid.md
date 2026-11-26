# The Inverse Trust Pyramid

Inspired by Lauren Tan's (`poteto`) talk *"All Code Is Slop (Except Mine)"*, trust in
high-velocity AI coding agents is built by investing in the **agent's environment**, not
by hoping models will obey longer prompts.

## Investment Priority (Most -> Least)

```text
+-------------------------------------------------------------------+
| 1. Codebase & API Design (Deterministic)                          |
|    Clean architecture, safe abstractions, unambiguous conventions |
+-------------------------------------------------------------------+
   +-------------------------------------------------------------+
   | 2. Static & Automated Checks (Deterministic)                |
   |    Lint rules, strict types, compilers, dependency graphs   |
   +-------------------------------------------------------------+
       +-----------------------------------------------------+
       | 3. Runtime & Formal Verification                    |
       |    CDP runners, feature maps, TLA+, Lean, fuzzers   |
       +-----------------------------------------------------+
           +---------------------------------------------+
           | 4. Minimal Prose                            |
           |    AGENTS.md, skills, judgment-only rules   |
           +---------------------------------------------+
```

## The Prose-to-Code Promotion Ladder

Whenever you correct an agent during review, ask in order:

1. **Can we delete or redesign the API so the bad call is unrepresentable?**
   - Example: Wrap lifecycle logic inside a framework primitive and ban raw `useEffect` in product code.
2. **Can a linter, type system, or dependency graph analyzer reject it automatically?**
   - Example: Ban imports from `main/` inside `renderer/`, or ban raw `setTimeout` in UI components.
3. **Can a runtime or formal verifier catch it before a human reviews?**
   - Example: Property-based UI test or TLA+ model check for cross-device notification state.
4. **Does it genuinely require human taste or contextual judgment?**
   - Only then add a concise rule to `AGENTS.md` or a skill.

## Why Prose Alone Fails at Scale

- **Non-enforceable:** Comments and markdown docs cannot fail CI.
- **Over-rotation:** Agents often latch onto a tiny prose correction and apply it dogmatically everywhere.
- **Escape-hatch comments:** When fixing a root cause is hard, agents write persuasive comments justifying a hack (`// temporary workaround for race condition`), which future agents read as gospel and copy.
- **Garden weed effect:** One bad pattern left in the repo becomes the default template for the next 100 agent PRs.
