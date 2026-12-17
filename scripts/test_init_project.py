"""Tests for the template copier. Run: python3 -m unittest discover -s scripts"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("init_project.py")
TEMPLATES = SCRIPT.parent.parent / "templates"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


class InitProject(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_every_template_is_copied_into_an_empty_project(self) -> None:
        result = run(str(self.project))
        self.assertEqual(result.returncode, 0, result.stderr)
        templates = [path for path in TEMPLATES.rglob("*") if path.is_file()]
        copied = [path for path in self.project.rglob("*") if path.is_file() and path.name != ".fixtures-guard"]
        self.assertEqual(len(copied), len(templates))  # a new template must be given a place
        self.assertEqual(
            (self.project / "docs" / "GUIDELINES.md").read_text(), (TEMPLATES / "GUIDELINES.md").read_text()
        )
        self.assertTrue((self.project / "docs" / "formats" / "spike.md").is_file())
        self.assertIn("Created 15:", result.stdout)

    def test_the_check_scripts_stay_executable(self) -> None:
        run(str(self.project))
        for name in ("check.sh", "check-names.sh"):
            self.assertTrue(os.access(self.project / "scripts" / name, os.X_OK), name)

    def test_the_guard_list_is_created_with_only_comments_in_it(self) -> None:
        run(str(self.project))
        lines = (self.project / ".fixtures-guard").read_text().splitlines()
        self.assertTrue(lines)
        self.assertTrue(all(line.startswith("#") for line in lines))

    def test_a_file_that_already_exists_is_never_overwritten(self) -> None:
        (self.project / "CLAUDE.md").write_text("mine\n")
        (self.project / ".fixtures-guard").write_text("tests/fixtures/\n")
        (self.project / "docs").mkdir()
        (self.project / "docs" / "PLAN.md").write_text("my plan\n")
        result = run(str(self.project))
        self.assertEqual(result.returncode, 0)
        self.assertEqual((self.project / "CLAUDE.md").read_text(), "mine\n")
        self.assertEqual((self.project / ".fixtures-guard").read_text(), "tests/fixtures/\n")
        self.assertEqual((self.project / "docs" / "PLAN.md").read_text(), "my plan\n")
        self.assertIn("Left alone because it already exists, 3:", result.stdout)
        self.assertTrue((self.project / "docs" / "GUIDELINES.md").is_file())

    def test_running_it_twice_changes_nothing(self) -> None:
        run(str(self.project))
        (self.project / "docs" / "PLAN.md").write_text("edited\n")
        result = run(str(self.project))
        self.assertIn("Created 0:", result.stdout)
        self.assertEqual((self.project / "docs" / "PLAN.md").read_text(), "edited\n")

    def test_a_folder_that_does_not_exist_is_refused(self) -> None:
        result = run(str(self.project / "nowhere"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage", result.stderr)
        self.assertEqual(run().returncode, 2)


if __name__ == "__main__":
    unittest.main()
