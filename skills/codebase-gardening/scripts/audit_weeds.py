#!/usr/bin/env python3
"""Scan a repository for common AI-agent codebase weeds and emit structured JSON."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "target",
    "vendor",
    ".venv",
    "venv",
    "__pycache__",
    "coverage",
}

CODE_EXTS = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".py", ".go", ".rs", ".java", ".kt", ".cs", ".swift", ".vue", ".svelte",
}

PROSE_RULE_NAMES = {
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".windsurfrules",
}

PATTERNS: dict[str, re.Pattern[str]] = {
    "imperative_timer": re.compile(r"\b(setTimeout|setInterval|requestAnimationFrame|requestIdleCallback)\s*\("),
    "nuance_heavy_use_effect": re.compile(r"\buseEffect\s*\("),
    "lint_or_type_suppression": re.compile(
        r"(eslint-disable|@ts-ignore|@ts-nocheck|@ts-expect-error|#\s*type:\s*ignore|#\s*noqa|nolint)"
    ),
    "hack_justification_comment": re.compile(
        r"(//|#|/\*)\s*.*\b(workaround|hack|quick fix|temporary fix|kludge|band-?aid|don'?t touch)\b",
        re.IGNORECASE,
    ),
}

PROSE_LINE_WARN = 150
SELF_PATH = Path(__file__).resolve()


def scan_repo(root: Path, max_samples: int) -> dict[str, object]:
    counts = {key: 0 for key in PATTERNS}
    samples: dict[str, list[dict[str, object]]] = {key: [] for key in PATTERNS}
    prose_files: list[dict[str, object]] = []
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        base = Path(dirpath)
        for fname in filenames:
            fpath = base / fname
            if fpath.resolve() == SELF_PATH:
                continue
            rel = fpath.relative_to(root).as_posix()

            if fname in PROSE_RULE_NAMES or (
                fname.endswith(".md") and any(p in rel.lower() for p in (".cursor/rules/", ".agents/rules/", ".claude/rules/"))
            ):
                try:
                    line_count = len(fpath.read_text(encoding="utf-8", errors="replace").splitlines())
                    prose_files.append({
                        "file": rel,
                        "lines": line_count,
                        "bloated": line_count > PROSE_LINE_WARN,
                    })
                except OSError:
                    pass

            if fpath.suffix.lower() not in CODE_EXTS:
                continue
            try:
                lines = fpath.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue

            files_scanned += 1
            for lineno, line in enumerate(lines, start=1):
                for key, regex in PATTERNS.items():
                    if regex.search(line):
                        counts[key] += 1
                        if len(samples[key]) < max_samples:
                            samples[key].append({
                                "file": rel,
                                "line": lineno,
                                "snippet": line.strip()[:140],
                            })

    bloated_prose = [p for p in prose_files if p["bloated"]]
    return {
        "status": "ok",
        "root": str(root),
        "files_scanned": files_scanned,
        "summary": {
            **counts,
            "total_code_weeds": sum(counts.values()),
            "prose_rule_files": len(prose_files),
            "bloated_prose_rule_files": len(bloated_prose),
        },
        "prose_rules": prose_files,
        "findings": samples,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit a repository for AI-agent codebase weeds (timers, nuance-heavy APIs, suppression/hack comments, bloated prose rules)."
    )
    parser.add_argument("--root", default=".", help="Path to the repository root to scan.")
    parser.add_argument("--max-samples", type=int, default=20, help="Max sample findings per category.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(json.dumps({"status": "error", "message": f"Directory not found: {root}"}))
        return 1

    report = scan_repo(root, args.max_samples)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
