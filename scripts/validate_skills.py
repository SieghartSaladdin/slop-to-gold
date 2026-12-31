#!/usr/bin/env python3
"""Validate all skills and plugin manifests against the agentskills.io specification."""

from __future__ import annotations

import json
import py_compile
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LOCAL_LINK_RE = re.compile(r"\[[^\]]+\]\((\./[^)#]+|(?!(?:https?:|mailto:|#))[a-zA-Z0-9_./-]+\.(?:md|py|json|sh|ts|js))\)")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_BODY_LINES = 500
MAX_REMINDER_WORDS = 80
PLUGIN_PATH_RE = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"'\s]+)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, str] = {}
    current_key: str | None = None
    multiline_parts: list[str] = []

    def flush() -> None:
        nonlocal current_key, multiline_parts
        if current_key is not None:
            data[current_key] = " ".join(p.strip() for p in multiline_parts if p.strip())
            current_key = None
            multiline_parts = []

    for raw in fm_lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("  ") or raw.startswith("\t"):
            if current_key is not None:
                multiline_parts.append(raw.strip())
            continue
        flush()
        if ":" not in raw:
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">", ">-", "|", "|-", ""):
            current_key = key
            multiline_parts = []
        else:
            data[key] = val.strip('"').strip("'")
    flush()
    return data, body


def validate_skill_dir(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{skill_dir.name}: missing SKILL.md"]

    raw_text = skill_md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(raw_text)
    except ValueError as exc:
        return [f"{skill_dir.name}: {exc}"]

    name = fm.get("name", "")
    desc = fm.get("description", "")

    if not name:
        errors.append(f"{skill_dir.name}: frontmatter missing required 'name'")
    else:
        if name != skill_dir.name:
            errors.append(f"{skill_dir.name}: frontmatter name '{name}' does not match folder name")
        if len(name) > MAX_NAME_LEN or not NAME_RE.match(name):
            errors.append(f"{skill_dir.name}: invalid name '{name}' (lowercase, digits, hyphens, max {MAX_NAME_LEN})")

    if not desc:
        errors.append(f"{skill_dir.name}: frontmatter missing required 'description'")
    elif len(desc) > MAX_DESC_LEN:
        errors.append(f"{skill_dir.name}: description exceeds {MAX_DESC_LEN} chars ({len(desc)})")

    body_lines = body.strip().splitlines()
    if len(body_lines) > MAX_BODY_LINES:
        errors.append(f"{skill_dir.name}: body exceeds {MAX_BODY_LINES} lines ({len(body_lines)})")

    for match in LOCAL_LINK_RE.finditer(body):
        rel_target = match.group(1)
        resolved = (skill_dir / rel_target).resolve()
        if not resolved.exists():
            errors.append(f"{skill_dir.name}: broken relative link '{rel_target}'")

    for py_file in skill_dir.rglob("*.py"):
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"{skill_dir.name}: syntax error in {py_file.name}: {exc}")

    for json_file in skill_dir.rglob("*.json"):
        try:
            json.loads(json_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{skill_dir.name}: invalid JSON in {json_file.name}: {exc}")

    return errors


def validate_manifests(repo_root: Path) -> list[str]:
    errors: list[str] = []
    manifests = [
        repo_root / ".antigravity-plugin" / "plugin.json",
        repo_root / ".claude-plugin" / "plugin.json",
        repo_root / ".claude-plugin" / "marketplace.json",
    ]
    for path in manifests:
        if not path.is_file():
            errors.append(f"Missing manifest: {path.relative_to(repo_root)}")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {path.relative_to(repo_root)}: {exc}")
    return errors


def validate_reminder(repo_root: Path) -> list[str]:
    """The reminder is loaded in every session, so keep it short and its copies identical."""
    source = repo_root / "skills" / "slop-to-gold" / "assets" / "reminder.md"
    rule = repo_root / "rules" / "AGENTS.md"
    hooks = repo_root / "hooks" / "hooks.json"
    missing = [str(p.relative_to(repo_root)) for p in (source, rule, hooks) if not p.is_file()]
    if missing:
        return [f"Missing reminder file: {name}" for name in missing]

    errors: list[str] = []
    text = source.read_text(encoding="utf-8")
    if rule.read_text(encoding="utf-8") != text:
        errors.append("rules/AGENTS.md differs from skills/slop-to-gold/assets/reminder.md; copy the latter over it")
    words = len(text.split())
    if words > MAX_REMINDER_WORDS:
        errors.append(f"reminder.md has {words} words, limit {MAX_REMINDER_WORDS}; every session pays for it, so move detail into a skill")

    hooks_text = hooks.read_text(encoding="utf-8")
    try:
        json.loads(hooks_text)
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in hooks/hooks.json: {exc}")
    for rel in PLUGIN_PATH_RE.findall(hooks_text.replace('\\"', '"')):
        if not (repo_root / rel).is_file():
            errors.append(f"hooks/hooks.json points to a missing file: {rel}")
    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    skills_root = repo_root / "skills"
    if not skills_root.is_dir():
        print(json.dumps({"status": "error", "errors": ["Missing skills/ directory"]}, indent=2))
        return 1

    skill_dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    errors = validate_manifests(repo_root) + validate_reminder(repo_root)
    checked_skills: list[str] = []

    for skill_dir in skill_dirs:
        checked_skills.append(skill_dir.name)
        errors.extend(validate_skill_dir(skill_dir))

    result = {
        "status": "ok" if not errors else "error",
        "skills_checked": checked_skills,
        "error_count": len(errors),
        "errors": errors,
    }
    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
