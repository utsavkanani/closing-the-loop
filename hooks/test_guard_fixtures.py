"""Tests for the fixture guard. Run: python3 -m unittest discover -s hooks"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("guard_fixtures.py")


def run(payload: object, root: Path, env_root: bool = False) -> subprocess.CompletedProcess[str]:
    env = {"PATH": "/usr/bin:/bin"}
    if env_root:
        env["CLAUDE_PROJECT_DIR"] = str(root)
    text = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run([sys.executable, str(HOOK)], input=text, capture_output=True, text=True, env=env)


def call(tool: str, path: str, root: Path, key: str = "file_path") -> dict[str, object]:
    return {"hook_event_name": "PreToolUse", "cwd": str(root), "tool_name": tool, "tool_input": {key: path}}


class GuardFixtures(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "tests" / "fixtures" / "deep").mkdir(parents=True)
        (self.root / "src").mkdir()
        (self.root / "tests" / "fixtures" / "orders.json").write_text("{}")
        (self.root / "tests" / "fixtures" / "deep" / "one.json").write_text("{}")
        (self.root / "tests" / "fixtures" / "notes.ipynb").write_text("{}")
        (self.root / "src" / "app.py").write_text("")
        (self.root / ".fixtures-guard").write_text("# the evidence\n\ntests/fixtures/*\n")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_an_edit_to_a_listed_fixture_is_blocked_with_a_reason(self) -> None:
        result = run(call("Edit", "tests/fixtures/orders.json", self.root), self.root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("tests/fixtures/orders.json", result.stderr)
        self.assertIn("ask the owner", result.stderr)
        self.assertIn("tests/fixtures/*", result.stderr)

    def test_every_edit_tool_is_guarded(self) -> None:
        for tool in ("Edit", "Write", "MultiEdit"):
            with self.subTest(tool=tool):
                self.assertEqual(run(call(tool, "tests/fixtures/orders.json", self.root), self.root).returncode, 2)
        notebook = call("NotebookEdit", "tests/fixtures/notes.ipynb", self.root, key="notebook_path")
        self.assertEqual(run(notebook, self.root).returncode, 2)

    def test_an_absolute_path_and_a_nested_file_are_blocked(self) -> None:
        absolute = str(self.root / "tests" / "fixtures" / "deep" / "one.json")
        self.assertEqual(run(call("Edit", absolute, self.root), self.root).returncode, 2)

    def test_a_path_that_climbs_back_into_the_fixtures_is_blocked(self) -> None:
        self.assertEqual(run(call("Edit", "src/../tests/fixtures/orders.json", self.root), self.root).returncode, 2)

    def test_other_files_are_allowed(self) -> None:
        result = run(call("Edit", "src/app.py", self.root), self.root)
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_creating_a_new_fixture_is_allowed(self) -> None:
        self.assertEqual(run(call("Write", "tests/fixtures/new.json", self.root), self.root).returncode, 0)

    def test_other_tools_are_ignored(self) -> None:
        payload = {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": "cat tests/fixtures/orders.json"}}
        self.assertEqual(run(payload, self.root).returncode, 0)
        self.assertEqual(run(call("Read", "tests/fixtures/orders.json", self.root), self.root).returncode, 0)

    def test_no_guard_file_means_nothing_is_blocked(self) -> None:
        (self.root / ".fixtures-guard").unlink()
        self.assertEqual(run(call("Edit", "tests/fixtures/orders.json", self.root), self.root).returncode, 0)

    def test_a_file_outside_the_project_is_allowed(self) -> None:
        with tempfile.NamedTemporaryFile() as other:
            self.assertEqual(run(call("Edit", other.name, self.root), self.root).returncode, 0)

    def test_the_project_folder_from_the_environment_wins_over_cwd(self) -> None:
        payload = call("Edit", "tests/fixtures/orders.json", self.root)
        payload["cwd"] = str(self.root / "src")
        self.assertEqual(run(payload, self.root, env_root=True).returncode, 2)
        self.assertEqual(run(payload, self.root).returncode, 0)

    def test_input_that_is_not_the_expected_json_never_blocks(self) -> None:
        for text in ("", "not json", "[]", '{"tool_name": "Edit"}', '{"tool_name": "Edit", "tool_input": {"file_path": 7}}'):
            with self.subTest(text=text):
                self.assertEqual(run(text, self.root).returncode, 0)

    def test_comments_and_blank_lines_in_the_guard_file_are_ignored(self) -> None:
        (self.root / "#draft.json").write_text("{}")
        (self.root / ".fixtures-guard").write_text("#*\n\n  # indented comment\n")
        self.assertEqual(run(call("Edit", "#draft.json", self.root), self.root).returncode, 0)
        self.assertEqual(run(call("Edit", "src/app.py", self.root), self.root).returncode, 0)


if __name__ == "__main__":
    unittest.main()
