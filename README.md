# Slop to Gold

Open-source Agent Skills that turn recurring AI coding mistakes into lint rules, architecture boundaries, runtime checks, and formal specs.

Follows the [Agent Skills open standard (`agentskills.io`)](https://agentskills.io/) and works with Claude Code, Cursor, OpenAI Codex, Antigravity, and `npx skills`.

Based on Lauren Tan's (`poteto`) AI Engineer talk, [*"All Code Is Slop (Except Mine)"*](https://youtu.be/O_zcc6Xl12g), where the Grok Bot team at SpaceXSI reported shipping 11,000 pull requests in a month with roughly a 0.5% revert rate by building deterministic checks before automating more code generation. This is a community skill suite and is not affiliated with SpaceXSI, Grok Bot, or the speaker.

If you use Cursor, start with Lauren Tan's own skills in [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (including `correct`, `statechart`, `no-comments`, and `create-verification-skill`). Slop to Gold packages the same workflow in the open Agent Skills format for Claude Code, Codex, Antigravity, and `npx skills`, with zero-dependency Python 3 scripts for CI and one orchestrator for both new and existing repositories.

## Included skills

Start with `slop-to-gold` as the single entry point for new projects or existing repositories, or install any of the five specialist skills on its own:

| Skill | Purpose | Bundled files |
| :--- | :--- | :--- |
| [`slop-to-gold`](./skills/slop-to-gold/SKILL.md) | Entry-point orchestrator for new repos, existing repos, and everyday feature requests. Routes work phase by phase to the specialist skills with explicit exit gates. | Router only (loads specialist skills on demand) |
| [`correction-to-check`](./skills/correction-to-check/SKILL.md) | Always-on loop: whenever you correct the agent, turn the mistake class into an API change, lint rule, type, or test, ratchet old instances, and prove the guard fails on the real mistake. | Uses `audit_weeds.py` from `codebase-gardening` |
| [`codebase-gardening`](./skills/codebase-gardening/SKILL.md) | Audits a repo through the Inverse Trust Pyramid to find agent weeds (raw timers, nuance-heavy APIs, lint suppressions, workaround comments, high comment density, bloated rule files). Respects `.gitignore` and supports `--baseline` ratchets. | `scripts/audit_weeds.py`, `references/trust-pyramid.md` |
| [`enforceable-architecture`](./skills/enforceable-architecture/SKILL.md) | Blocks recurring bug classes with explicit runtime directory boundaries, dependency-graph bans, API restrictions, and error messages that name the sanctioned fix. Defines a guard by how it works, so it applies to any stack. | `references/boundary-and-lint-patterns.md` |
| [`runtime-verification-harness`](./skills/runtime-verification-harness/SKILL.md) | Sets up a user-facing Feature Map, detects installed local browsers/drivers (Brave, Chromium, Chrome, Edge, Firefox, Safari, etc.) without forcing Chrome or Playwright, and builds a reusable CLI driver. Requires normal, edge, and failure scenarios, with proof for each. | `assets/feature-map.template.json`, `scripts/detect_browsers.py`, `scripts/validate_feature_map.py`, `references/deriving-scenarios.md`, `references/verification-artifacts.md` |
| [`formal-spec-verification`](./skills/formal-spec-verification/SKILL.md) | Optional verification layer using user-facing Mermaid statecharts, TLA+ model checking, Lean proofs, and UI property-based testing (such as Bombadil) to check invariants and intent. | `references/formal-methods-playbook.md` |

## How to start

### First time with this workflow

Install the suite, open your project, and describe the problem in plain language (any language works):

```text
Use slop-to-gold on my project.
```

```text
My AI keeps making the same mistakes, fix that.
```

By default, `slop-to-gold` runs in guided mode. It inspects your repository without asking setup questions first, lists up to three patterns your AI is most likely to copy, explains each one in plain language, recommends one next step at a time, and replies in the language you wrote in.

### Every time you want a feature

```text
Use slop-to-gold: add image upload to the chat, then show me proof.
```

The agent writes down the normal, edge, and failure cases before coding, runs each one in the real app, and reports one line per case with its screenshot or measured number, including anything that did not pass. You review the look and feel. It works the same way for a website, a game, a chat agent, or a CLI.

### Running the full workflow directly

Name the workflow and stack to switch to expert mode with full phase gates:

```text
Use the slop-to-gold skill to bootstrap this new Next.js project from Day 0 guardrails through our first verified feature.
```

## The Inverse Trust Pyramid

Put engineering effort at the top of the stack first, where checks are deterministic, and spend the least effort on prose at the bottom:

1. Codebase and API design: clean module boundaries and safe abstractions make bad code hard or impossible to write.
2. Static and automated checks: lint rules, strict types, dependency boundaries, and tests catch mistakes automatically.
3. Runtime and formal verification: feature maps, CLI drivers, statecharts, TLA+, Lean, and UI fuzzers prove behavior and intent.
4. Minimal prose: keep `AGENTS.md`, rule files, and skills short, reserving prose for decisions that genuinely require judgment.

## Installation

Skills cost little until they are needed: agents see only each name and description, and load the rest on demand. The Claude Code and Antigravity plugins also add a three-line reminder (about 75 tokens) to every session, so the agent remembers the workflow when you forget to name it.

| Install method | Reminder |
| :--- | :--- |
| Claude Code plugin | Automatic (`hooks/hooks.json`) |
| Antigravity plugin | Automatic (`rules/AGENTS.md`) |
| `npx skills` or copied folders | The agent offers once to add it to your `AGENTS.md` or `CLAUDE.md` |

### Claude Code (plugin)

```bash
claude plugin marketplace add SieghartSaladdin/slop-to-gold
claude plugin install slop-to-gold@slop-to-gold-marketplace
```

### Universal (`npx skills`)

Install all skills or pick a single skill:

```bash
# Install all skills from this repo
npx skills add SieghartSaladdin/slop-to-gold

# Or install a specific skill
npx skills add SieghartSaladdin/slop-to-gold --skill codebase-gardening
```

### Copying into a project (Claude Code, Cursor, or Codex)

Copy the skill folders you want into your project's `.agents/skills/` (or `.claude/skills/` / `.codex/skills/`) directory:

```bash
git clone https://github.com/SieghartSaladdin/slop-to-gold.git /tmp/slop-to-gold
mkdir -p .agents/skills
cp -r /tmp/slop-to-gold/skills/* .agents/skills/
```

### Antigravity

Clone into `~/.gemini/config/plugins/slop-to-gold` to get the reminder too, or copy only `skills/*` into your workspace's `.agents/skills/` directory.

## Validating this repository

Run the Python 3 validator (standard library only) to check every `SKILL.md`, frontmatter field, local relative link, JSON asset, plugin manifest, and helper script:

```bash
python scripts/validate_skills.py
```

### Running the helper scripts on any repo

You can also run the bundled scripts directly against another repository:

```bash
# Audit a repository for AI-agent codebase weeds and save a baseline
python skills/codebase-gardening/scripts/audit_weeds.py --root /path/to/your-repo --exclude 'src/vendor-theme/*' --output weeds-baseline.json

# In CI: fail only when a weed category grows (existing weeds tolerated, new ones blocked)
python skills/codebase-gardening/scripts/audit_weeds.py --root . --baseline weeds-baseline.json --fail-on-increase

# Validate a project's feature-map.json
python skills/runtime-verification-harness/scripts/validate_feature_map.py --file skills/runtime-verification-harness/assets/feature-map.template.json

# Check that every scenario of one feature was run, passed, and has proof
python skills/runtime-verification-harness/scripts/validate_feature_map.py --file feature-map.json --feature <id> --evidence results.json

# Detect installed browsers (Brave, Chromium, Chrome, Edge, Firefox, etc.) and existing drivers
python skills/runtime-verification-harness/scripts/detect_browsers.py --root /path/to/your-repo
```

## Repository structure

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
├── hooks/hooks.json                  # Claude Code: loads the reminder each session
├── rules/AGENTS.md                   # Antigravity: the same reminder
├── scripts/
│   └── validate_skills.py
├── tests/
│   ├── test_validate_feature_map.py
│   └── test_validate_reminder.py
└── skills/
    ├── slop-to-gold/                  # Entry-point orchestrator (greenfield & brownfield)
    ├── correction-to-check/           # Always-on loop from user corrections to checks
    ├── codebase-gardening/
    ├── enforceable-architecture/
    ├── runtime-verification-harness/
    └── formal-spec-verification/
```

## License

MIT. See [LICENSE](./LICENSE).
