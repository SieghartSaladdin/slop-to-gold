# Slop to Gold

Open-source **AI Agent Skills** for turning high-volume AI-generated code into high-trust, maintainable software engineering.

Built on the [Agent Skills open standard (`agentskills.io`)](https://agentskills.io/) and compatible with **Claude Code**, **Cursor**, **OpenAI Codex**, **Antigravity**, and `npx skills`.

> **Inspiration:** Distilled from Lauren Tan's (`poteto`) AI Engineer talk, [*"All Code Is Slop (Except Mine)"*](https://youtu.be/O_zcc6Xl12g), on how the Grok Bot team at SpaceXSI scaled to 11,000+ PRs/month with a ~0.5% revert rate by investing in deterministic foundations and verification before automating software factories. *(Community-built skill suite; not officially affiliated with SpaceXSI or Grok Bot.)*

---

## Included Skills

Start with **`slop-to-gold`** as a single entry point for new projects (or full repo upgrades), or install/use any of the four specialist skills individually:

| Skill | Role | Bundled Assets / Scripts |
| :--- | :--- | :--- |
| **[`slop-to-gold`](./skills/slop-to-gold/SKILL.md)** | **Entry-point orchestrator** for starting new projects (*greenfield*) or upgrading existing repos. Bridges phase-by-phase to the four specialist skills below with explicit exit gates—zero duplication. | Lightweight router (delegates on demand) |
| **[`codebase-gardening`](./skills/codebase-gardening/SKILL.md)** | Audit a codebase via the **Inverse Trust Pyramid** to find agent "weeds" (imperative timer hacks, nuance-heavy APIs, escape-hatch comments, bloated prose rules) and promote recurring corrections into deterministic checks. | `scripts/audit_weeds.py`, `references/trust-pyramid.md` |
| **[`enforceable-architecture`](./skills/enforceable-architecture/SKILL.md)** | Eliminate entire classes of AI agent bugs structurally using explicit runtime directory boundaries, dependency-graph bans, nuance-heavy API bans, and root-cause lint error messages instead of stale comments. | `references/boundary-and-lint-patterns.md` |
| **[`runtime-verification-harness`](./skills/runtime-verification-harness/SKILL.md)** | Build a token-efficient runtime verification harness with a user-facing **Feature Map**, reusable testable CLI drivers (e.g., Chrome DevTools Protocol), and reviewable proof artifacts (screenshots, videos, logs). | `assets/feature-map.template.json`, `scripts/validate_feature_map.py`, `references/verification-artifacts.md` |
| **[`formal-spec-verification`](./skills/formal-spec-verification/SKILL.md)** | Apply user-facing **statecharts**, **TLA+** model checking, **Lean** proofs, and **UI property-based testing** (e.g., Bombadil) to verify invariants and confirm agents understood user intent. | `references/formal-methods-playbook.md` |

### Quick Start: New Project (1 Prompt)

After installing the suite, just invoke the entry-point skill:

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
# Audit any repository for AI-agent codebase weeds
python skills/codebase-gardening/scripts/audit_weeds.py --root /path/to/your-repo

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
    ├── codebase-gardening/
    ├── enforceable-architecture/
    ├── runtime-verification-harness/
    └── formal-spec-verification/
```

---

## License

MIT — see [LICENSE](./LICENSE).
