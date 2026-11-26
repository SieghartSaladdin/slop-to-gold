# Slop to Gold

Open-source **AI Agent Skills** for turning high-volume AI-generated code into high-trust, maintainable software engineering.

Built on the [Agent Skills open standard (`agentskills.io`)](https://agentskills.io/) and compatible with **Claude Code**, **Cursor**, **OpenAI Codex**, **Antigravity**, and `npx skills`.

> **Inspiration:** Distilled from Lauren Tan's (`poteto`) AI Engineer talk, [*"All Code Is Slop (Except Mine)"*](https://youtu.be/O_zcc6Xl12g), on how the Grok Bot team at SpaceXSI shipped 11,000 pull requests in a single month with a revert rate of about 0.5% by investing in deterministic foundations and verification before automating software factories. *(Community-built skill suite; not officially affiliated with SpaceXSI, Grok Bot, or the speaker.)*

> **Relation to `pstack`:** The speaker publishes her own skills in [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (for example `correct`, `statechart`, `no-comments`, and `create-verification-skill`). If you use Cursor, start there. Slop to Gold is an independent take on the same ideas, packaged for the open Agent Skills format across agents (Claude Code, Codex, Antigravity, `npx skills`), with zero-dependency Python helpers you can run in CI and one orchestrator for both new and existing repositories.

---

## Included Skills

Start with **`slop-to-gold`** as a single entry point for new projects (or full repo upgrades), or install/use any of the five specialist skills individually:

| Skill | Role | Bundled Assets / Scripts |
| :--- | :--- | :--- |
| **[`slop-to-gold`](./skills/slop-to-gold/SKILL.md)** | **Entry-point orchestrator** for starting new projects (*greenfield*) or upgrading existing repos. Bridges phase-by-phase to the specialist skills below with explicit exit gates—zero duplication. | Lightweight router (delegates on demand) |
| **[`correction-to-check`](./skills/correction-to-check/SKILL.md)** | The always-on loop from the talk: every time the user corrects the agent, turn the mistake class into an API change, lint rule, type, or test, ratchet old violations, and prove the guard fails on the real mistake. | Uses `codebase-gardening`'s audit script as a CI ratchet |
| **[`codebase-gardening`](./skills/codebase-gardening/SKILL.md)** | Audit a codebase via the **Inverse Trust Pyramid** to find agent "weeds" (imperative timer hacks, nuance-heavy APIs, suppressions, justification comments, comment density, bloated prose rules) and promote recurring corrections into deterministic checks. Respects `.gitignore`, supports `--baseline` ratchets. | `scripts/audit_weeds.py`, `references/trust-pyramid.md` |
| **[`enforceable-architecture`](./skills/enforceable-architecture/SKILL.md)** | Eliminate entire classes of AI agent bugs structurally using explicit runtime directory boundaries, dependency-graph bans, nuance-heavy API bans, and root-cause lint error messages instead of stale comments. | `references/boundary-and-lint-patterns.md` |
| **[`runtime-verification-harness`](./skills/runtime-verification-harness/SKILL.md)** | Build a token-efficient runtime verification harness with a user-facing **Feature Map**, reusable testable CLI drivers (e.g., Chrome DevTools Protocol), and reviewable proof artifacts (screenshots, videos, logs). | `assets/feature-map.template.json`, `scripts/validate_feature_map.py`, `references/verification-artifacts.md` |
| **[`formal-spec-verification`](./skills/formal-spec-verification/SKILL.md)** | Optional layer: apply user-facing **statecharts**, **TLA+** model checking, **Lean** proofs, and **UI property-based testing** (e.g., Bombadil) to verify invariants and confirm agents understood user intent. | `references/formal-methods-playbook.md` |

### Quick Start: Never Heard of Any of This?

Install the suite, open your project, and say it in your own words, in any language:

> *"Use slop-to-gold on my project."*
> *"My AI keeps making the same mistakes, fix that."*

`slop-to-gold` starts in **guided mode**: it asks nothing up front, inspects your project,
shows the three patterns your AI is most likely to copy, explains each in plain language,
and recommends one next step at a time. It replies in the language you write in.

### Quick Start: Experienced Users

Name the workflow directly to get expert mode with full phase gates:

> *"Use the `slop-to-gold` skill to bootstrap this new [Next.js / FastAPI / Electron] project from Day 0 guardrails through our first verified feature."*

---

## Core Philosophy: The Inverse Trust Pyramid

Invest agent-engineering time from top (highest leverage) to bottom (lowest leverage):

1. **Codebase & API Design (Deterministic):** Clean architecture and safe abstractions make bad code hard or impossible to write.
2. **Static & Automated Checks (Deterministic):** Lint rules, strict types, dependency boundaries, and tests enforce constraints automatically.
3. **Runtime & Formal Verification:** Feature maps, CLI drivers, statecharts, TLA+, Lean, and UI fuzzers prove behavior and intent.
4. **Minimal Prose:** Keep `AGENTS.md`, rules, and skills small—reserve prose strictly for decisions that require judgment.

---

## Installation

### Universal (`npx skills`)

Install all skills or pick an individual skill:

```bash
# Install all skills from this repo
npx skills add SieghartSaladdin/slop-to-gold

# Or install a specific skill
npx skills add SieghartSaladdin/slop-to-gold --skill codebase-gardening
```

### Claude Code / Cursor / Codex (Project Workspace)

Copy the desired skill folders into your project's `.agents/skills/` (or `.claude/skills/` / `.codex/skills/`) directory:

```bash
git clone https://github.com/SieghartSaladdin/slop-to-gold.git /tmp/slop-to-gold
mkdir -p .agents/skills
cp -r /tmp/slop-to-gold/skills/* .agents/skills/
```

### Antigravity

Clone into your global plugins folder (`~/.gemini/config/plugins/slop-to-gold`) or copy `skills/*` into your workspace's `.agents/skills/`.

---

## Deterministic Validation (Eating Our Own Dogfood)

This repository validates every `SKILL.md`, frontmatter field, local relative link, JSON asset, plugin manifest, and Python helper script deterministically via zero-dependency Python 3:

```bash
python scripts/validate_skills.py
```

### Standalone Helper CLIs

You can also run the bundled helper scripts directly against any repository:

```bash
# Audit any repository for AI-agent codebase weeds and save a baseline
python skills/codebase-gardening/scripts/audit_weeds.py --root /path/to/your-repo --exclude 'src/vendor-theme/*' --output weeds-baseline.json

# In CI: fail only when a weed category grows (old weeds tolerated, new ones blocked)
python skills/codebase-gardening/scripts/audit_weeds.py --root . --baseline weeds-baseline.json --fail-on-increase

# Validate a project's feature-map.json
python skills/runtime-verification-harness/scripts/validate_feature_map.py --file skills/runtime-verification-harness/assets/feature-map.template.json
```

---

## Repository Structure

```text
slop-to-gold/
├── .antigravity-plugin/plugin.json
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── .github/workflows/validate.yml
├── AGENTS.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── scripts/
│   └── validate_skills.py
└── skills/
    ├── slop-to-gold/                  # Entry-point orchestrator (greenfield & brownfield)
    ├── correction-to-check/           # Always-on loop: user correction -> deterministic guard
    ├── codebase-gardening/
    ├── enforceable-architecture/
    ├── runtime-verification-harness/
    └── formal-spec-verification/
```

---

## License

MIT — see [LICENSE](./LICENSE).
