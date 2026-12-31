#!/usr/bin/env python3
"""Validate a project's user-facing feature-map.json and emit structured JSON."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REQUIRED_FIELDS = (
    "id",
    "user_name",
    "entry_point",
    "selectors_or_anchors",
    "key_invariants",
    "verify_command",
)
REQUIRED_KINDS = ("happy", "edge", "failure")
KINDS = (*REQUIRED_KINDS, "load")


def is_number(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def validate_scenarios(scenarios: object, prefix: str) -> list[str]:
    if not isinstance(scenarios, list) or not scenarios:
        return [f"{prefix}: 'scenarios' must be a non-empty list"]

    errors: list[str] = []
    seen_ids: set[str] = set()
    for idx, scenario in enumerate(scenarios):
        where = f"{prefix}.scenarios[{idx}]"
        if not isinstance(scenario, dict):
            errors.append(f"{where}: must be an object")
            continue
        sid = scenario.get("id")
        if not isinstance(sid, str) or not ID_RE.match(sid):
            errors.append(f"{where}: 'id' must be kebab-case (a-z, 0-9, hyphens)")
        elif sid in seen_ids:
            errors.append(f"{where}: duplicate scenario id '{sid}'")
        else:
            seen_ids.add(sid)
        if scenario.get("kind") not in KINDS:
            errors.append(f"{where}: 'kind' must be one of {', '.join(KINDS)}")
        expect = scenario.get("expect")
        if not isinstance(expect, str) or not expect.strip():
            errors.append(f"{where}: 'expect' must say what the user should see")

        budget = scenario.get("budget")
        if budget is None and scenario.get("kind") != "load":
            continue
        limits = [budget[k] for k in ("min", "max") if k in budget] if isinstance(budget, dict) else []
        if not limits or not all(is_number(x) for x in limits) or not isinstance(budget.get("metric"), str):
            errors.append(f"{where}: 'budget' needs a 'metric' name and a numeric 'min' or 'max'")
    return errors


def validate_evidence(path: Path, features: list[dict]) -> list[str]:
    """Check that every declared scenario was run, passed, and left proof behind."""
    try:
        results = json.loads(path.read_text(encoding="utf-8"))["results"]
        by_key = {(str(r.get("feature")), str(r.get("scenario"))): r for r in results if isinstance(r, dict)}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [f"Cannot read 'results' from {path}: {exc!r}"]

    errors: list[str] = []
    for feat in features:
        for scenario in feat.get("scenarios", []):
            where = f"{feat.get('id')}/{scenario['id']}"
            result = by_key.get((str(feat.get("id")), scenario["id"]))
            if result is None:
                errors.append(f"{where}: no result; run it or report it as not verified")
                continue
            if result.get("status") != "pass":
                errors.append(f"{where}: status is {result.get('status')!r}, not 'pass'")

            artifacts = result.get("artifacts")
            if not isinstance(artifacts, list) or not artifacts:
                errors.append(f"{where}: no artifact attached")
                artifacts = []
            for name in artifacts:
                artifact = path.parent / str(name)
                if not artifact.is_file() or not artifact.stat().st_size:
                    errors.append(f"{where}: artifact missing or empty: {name}")

            budget = scenario.get("budget")
            if budget:
                measured = result.get("measured")
                if not is_number(measured):
                    errors.append(f"{where}: 'measured' must be the number recorded for {budget['metric']}")
                elif measured > budget.get("max", measured) or measured < budget.get("min", measured):
                    errors.append(f"{where}: over budget, {budget['metric']} measured {measured}, limit {budget}")
    return errors


def validate_feature_map(
    path: Path, feature_id: str | None = None, evidence: Path | None = None
) -> dict[str, object]:
    if not path.is_file():
        return {"status": "error", "errors": [f"File not found: {path}"]}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"status": "error", "errors": [f"Invalid JSON: {exc}"]}

    errors: list[str] = []
    if not isinstance(data, dict):
        return {"status": "error", "errors": ["Root JSON value must be an object"]}

    features = data.get("features")
    if not isinstance(features, list) or not features:
        return {"status": "error", "errors": ["'features' must be a non-empty list"]}

    seen_ids: set[str] = set()
    without_scenarios: list[object] = []
    for idx, feat in enumerate(features):
        prefix = f"features[{idx}]"
        if not isinstance(feat, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        for field in REQUIRED_FIELDS:
            val = feat.get(field)
            if val is None or val == "" or val == []:
                errors.append(f"{prefix}: missing or empty required field '{field}'")

        fid = feat.get("id")
        if isinstance(fid, str):
            if not ID_RE.match(fid):
                errors.append(f"{prefix}: id '{fid}' must be kebab-case (a-z, 0-9, hyphens)")
            if fid in seen_ids:
                errors.append(f"{prefix}: duplicate feature id '{fid}'")
            seen_ids.add(fid)

        for list_field in ("selectors_or_anchors", "key_invariants"):
            val = feat.get(list_field)
            if val is not None and (not isinstance(val, list) or not all(isinstance(x, str) and x.strip() for x in val)):
                errors.append(f"{prefix}: '{list_field}' must be a list of non-empty strings")

        if "scenarios" in feat:
            errors.extend(validate_scenarios(feat["scenarios"], prefix))
        else:
            without_scenarios.append(fid)

        if feature_id is not None and fid == feature_id:
            scenarios = feat.get("scenarios")
            kinds = [s.get("kind") for s in scenarios if isinstance(s, dict)] if isinstance(scenarios, list) else []
            missing = [k for k in REQUIRED_KINDS if k not in kinds]
            if missing:
                errors.append(f"{prefix}: feature '{fid}' needs a scenario of kind: {', '.join(missing)}")

    if feature_id is not None and feature_id not in seen_ids:
        errors.append(f"No feature with id '{feature_id}' in the map")

    if evidence is not None:
        if errors:
            errors.append("Evidence not checked: fix the feature map first")
        else:
            errors.extend(validate_evidence(evidence, [f for f in features if feature_id in (None, f["id"])]))

    return {
        "status": "ok" if not errors else "error",
        "file": str(path),
        "feature_count": len(features),
        "features_without_scenarios": without_scenarios,
        "error_count": len(errors),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a runtime verification feature-map.json file.")
    parser.add_argument("--file", required=True, help="Path to feature-map.json")
    parser.add_argument("--feature", help="Feature being built: require happy, edge, and failure scenarios for it")
    parser.add_argument("--evidence", help="Path to results.json: require a passing result and proof per scenario")
    args = parser.parse_args()

    evidence = Path(args.evidence).resolve() if args.evidence else None
    result = validate_feature_map(Path(args.file).resolve(), args.feature, evidence)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
