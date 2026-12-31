import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HARNESS = Path(__file__).resolve().parent.parent / "skills" / "runtime-verification-harness"
SCRIPT = HARNESS / "scripts" / "validate_feature_map.py"
TEMPLATE = HARNESS / "assets" / "feature-map.template.json"
FEATURE = "sidebar-chat-switcher"


class ValidateFeatureMapTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.map = json.loads(TEMPLATE.read_text(encoding="utf-8"))
        self.feature = self.map["features"][0]
        (self.dir / "shot.png").write_bytes(b"png")
        self.results = [
            {
                "feature": FEATURE,
                "scenario": s["id"],
                "status": "pass",
                "artifacts": ["shot.png"],
                **({"measured": s["budget"]["max"]} if "budget" in s else {}),
            }
            for s in self.feature["scenarios"]
        ]

    def run_script(self, *args, evidence=False):
        map_path = self.dir / "feature-map.json"
        map_path.write_text(json.dumps(self.map), encoding="utf-8")
        cmd = [sys.executable, str(SCRIPT), "--file", str(map_path), *args]
        if evidence:
            path = self.dir / "results.json"
            path.write_text(json.dumps({"results": self.results}), encoding="utf-8")
            cmd += ["--evidence", str(path)]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def assert_fails(self, text, *args, evidence=False):
        code, out = self.run_script(*args, evidence=evidence)
        self.assertEqual(code, 1, out)
        self.assertIn(text, " ".join(out["errors"]))

    def test_template_and_full_evidence_pass(self):
        code, out = self.run_script("--feature", FEATURE, evidence=True)
        self.assertEqual((code, out["errors"]), (0, []))

    def test_old_map_without_scenarios_only_warns(self):
        del self.feature["scenarios"]
        code, out = self.run_script()
        self.assertEqual(code, 0, out)
        self.assertEqual(out["features_without_scenarios"], [FEATURE])

    def test_feature_being_built_needs_every_required_kind(self):
        self.feature["scenarios"] = [s for s in self.feature["scenarios"] if s["kind"] != "failure"]
        self.assert_fails("failure", "--feature", FEATURE)
        del self.feature["scenarios"]
        self.assert_fails("happy, edge, failure", "--feature", FEATURE)

    def test_unknown_feature_fails(self):
        self.assert_fails("nope", "--feature", "nope")

    def test_load_scenario_needs_a_numeric_budget(self):
        load = next(s for s in self.feature["scenarios"] if s["kind"] == "load")
        for budget in (None, {"metric": "fps"}, {"metric": "fps", "min": "fast"}, {"metric": "fps", "min": True}):
            load["budget"] = budget
            self.assert_fails("budget")

    def test_skipped_scenario_fails(self):
        self.results.pop()
        self.assert_fails("no result", "--feature", FEATURE, evidence=True)

    def test_failed_scenario_fails(self):
        self.results[0]["status"] = "fail"
        self.assert_fails("fail", "--feature", FEATURE, evidence=True)

    def test_missing_or_empty_artifact_fails(self):
        self.results[0]["artifacts"] = ["gone.png"]
        self.assert_fails("gone.png", evidence=True)
        (self.dir / "gone.png").touch()
        self.assert_fails("gone.png", evidence=True)
        self.results[0]["artifacts"] = []
        self.assert_fails("artifact", evidence=True)

    def test_budget_is_checked_against_the_measurement(self):
        result = next(r for r in self.results if "measured" in r)
        result["measured"] += 1
        self.assert_fails("over budget", evidence=True)
        del result["measured"]
        self.assert_fails("measured", evidence=True)

    def test_malformed_input_reports_json_not_a_traceback(self):
        self.results = ["oops", {"feature": [], "scenario": {}}]
        self.assert_fails("no result", evidence=True)
        self.results = None
        self.assert_fails("Cannot read", evidence=True)
        self.feature["scenarios"] = ["oops", {"id": "x", "kind": [], "expect": "y"}]
        self.assert_fails("scenarios[0]")


if __name__ == "__main__":
    unittest.main()
