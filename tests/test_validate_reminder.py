import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_skills import validate_reminder  # noqa: E402


class ValidateReminderTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for rel in ("rules/AGENTS.md", "hooks/hooks.json", "skills/slop-to-gold/assets/reminder.md"):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, self.root / rel)
        self.rule = self.root / "rules/AGENTS.md"
        self.source = self.root / "skills/slop-to-gold/assets/reminder.md"
        self.hooks = self.root / "hooks/hooks.json"

    def assert_error(self, text):
        self.assertIn(text, " ".join(validate_reminder(self.root)))

    def test_repo_files_pass(self):
        self.assertEqual(validate_reminder(self.root), [])

    def test_copies_must_match(self):
        self.rule.write_text("other", encoding="utf-8")
        self.assert_error("differs")

    def test_reminder_must_stay_short(self):
        for path in (self.rule, self.source):
            path.write_text("word " * 81, encoding="utf-8")
        self.assert_error("81 words")

    def test_hook_target_must_exist(self):
        self.hooks.write_text(self.hooks.read_text(encoding="utf-8").replace("AGENTS.md", "gone.md"), encoding="utf-8")
        self.assert_error("rules/gone.md")

    def test_missing_file_is_reported(self):
        self.rule.unlink()
        self.assert_error("Missing reminder file: rules/AGENTS.md")


if __name__ == "__main__":
    unittest.main()
