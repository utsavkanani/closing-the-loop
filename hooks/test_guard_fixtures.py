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
        with tempfile.TemporaryDirectory() as elsewhere:
            payload = call("Edit", str(self.root / "tests" / "fixtures" / "orders.json"), self.root)
            payload["cwd"] = elsewhere
            self.assertEqual(run(payload, self.root, env_root=True).returncode, 2)
            self.assertEqual(run(payload, self.root).returncode, 0)

    def test_the_guard_file_is_found_from_a_subfolder(self) -> None:
        payload = call("Edit", str(self.root / "tests" / "fixtures" / "orders.json"), self.root)
        payload["cwd"] = str(self.root / "src")
        self.assertEqual(run(payload, self.root).returncode, 2)

    def test_input_that_is_not_the_expected_json_never_blocks(self) -> None:
        for text in ("", "not json", "[]", '{"tool_name": "Edit"}', '{"tool_name": "Edit", "tool_input": {"file_path": 7}}'):
            with self.subTest(text=text):
                self.assertEqual(run(text, self.root).returncode, 0)

    def test_comments_and_blank_lines_in_the_guard_file_are_ignored(self) -> None:
        (self.root / "#draft.json").write_text("{}")
        (self.root / ".fixtures-guard").write_text("#*\n\n  # indented comment\n")
        self.assertEqual(run(call("Edit", "#draft.json", self.root), self.root).returncode, 0)
        self.assertEqual(run(call("Edit", "src/app.py", self.root), self.root).returncode, 0)

    # The tests below came from two independent reviews of the first version.

    def test_the_guard_file_itself_cannot_be_edited(self) -> None:
        for tool in ("Edit", "Write"):
            with self.subTest(tool=tool):
                result = run(call(tool, ".fixtures-guard", self.root), self.root)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Only the owner", result.stderr)

    def test_the_block_message_does_not_point_at_a_way_round(self) -> None:
        result = run(call("Edit", "tests/fixtures/orders.json", self.root), self.root)
        self.assertNotIn("remove the pattern", result.stderr)

    def test_a_change_of_case_does_not_get_past_the_guard(self) -> None:
        if not (self.root / "TESTS" / "fixtures" / "orders.json").exists():
            self.skipTest("this filesystem tells upper case from lower case")
        for path in ("Tests/Fixtures/orders.json", str(self.root / "TESTS" / "fixtures" / "orders.json"), ".Fixtures-Guard"):
            with self.subTest(path=path):
                self.assertEqual(run(call("Edit", path, self.root), self.root).returncode, 2)

    def test_patterns_written_the_gitignore_way_still_guard(self) -> None:
        forms = (
            "tests/fixtures/",
            "tests/fixtures",
            "./tests/fixtures/*",
            "/tests/fixtures/*",
            "tests\\fixtures\\*",
            "tests/fixtures/*  # the evidence",
            "\ufefftests/fixtures/*",
        )
        for form in forms:
            with self.subTest(form=form):
                (self.root / ".fixtures-guard").write_text(form + "\n", encoding="utf-8")
                self.assertEqual(run(call("Edit", "tests/fixtures/deep/one.json", self.root), self.root).returncode, 2)
                self.assertEqual(run(call("Edit", "src/app.py", self.root), self.root).returncode, 0)

    def test_a_pattern_that_names_one_file_does_not_guard_its_neighbours(self) -> None:
        (self.root / ".fixtures-guard").write_text("tests/fixtures/orders.json\n")
        self.assertEqual(run(call("Edit", "tests/fixtures/orders.json", self.root), self.root).returncode, 2)
        self.assertEqual(run(call("Edit", "tests/fixtures/notes.ipynb", self.root), self.root).returncode, 0)

    def test_a_guard_file_that_cannot_be_read_blocks_and_says_why(self) -> None:
        guard = self.root / ".fixtures-guard"
        guard.write_text("tests/fixtures/*\n", encoding="utf-16")
        result = run(call("Edit", "src/app.py", self.root), self.root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("UTF-8", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        guard.unlink()
        guard.mkdir()
        result = run(call("Edit", "src/app.py", self.root), self.root)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_a_fixture_behind_a_link_that_leaves_the_project_is_guarded(self) -> None:
        with tempfile.TemporaryDirectory() as outside:
            (Path(outside) / "big.json").write_text("{}")
            (self.root / "tests" / "fixtures" / "shared").symlink_to(outside, target_is_directory=True)
            self.assertEqual(run(call("Edit", "tests/fixtures/shared/big.json", self.root), self.root).returncode, 2)

    def test_a_link_into_the_fixtures_does_not_get_past_the_guard(self) -> None:
        (self.root / "side-door").symlink_to(self.root / "tests" / "fixtures", target_is_directory=True)
        self.assertEqual(run(call("Edit", "side-door/orders.json", self.root), self.root).returncode, 2)

    def test_a_broken_link_at_a_fixture_path_is_guarded(self) -> None:
        (self.root / "tests" / "fixtures" / "gone.json").symlink_to(self.root / "nowhere.json")
        self.assertEqual(run(call("Write", "tests/fixtures/gone.json", self.root), self.root).returncode, 2)

    def test_a_path_the_hook_cannot_follow_never_ends_in_a_crash(self) -> None:
        (self.root / "tests" / "fixtures" / "loop").symlink_to("loop")
        for path in ("tests/fixtures/loop/x.json", "src/" + "a" * 5000, "src/\x00bad"):
            with self.subTest(path=path[:30]):
                result = run(call("Edit", path, self.root), self.root)
                self.assertIn(result.returncode, (0, 2))
                self.assertNotIn("Traceback", result.stderr)

    def test_input_the_hook_ignores_is_named_on_stderr(self) -> None:
        result = run("not json", self.root)
        self.assertEqual(result.returncode, 0)
        self.assertIn("nothing was checked", result.stderr)

    # The tests below came from a third reviewer, who read the fixed version cold.

    def test_a_change_of_case_in_the_project_folder_does_not_get_past_the_guard(self) -> None:
        other = Path(str(self.root).swapcase())
        if not (other / "tests" / "fixtures" / "orders.json").exists():
            self.skipTest("this filesystem tells upper case from lower case")
        for path in (other / "tests" / "fixtures" / "orders.json", other / ".fixtures-guard"):
            for env_root in (True, False):
                with self.subTest(path=path.name, env_root=env_root):
                    self.assertEqual(run(call("Write", str(path), self.root), self.root, env_root=env_root).returncode, 2)

    def test_a_different_unicode_form_of_a_name_does_not_get_past_the_guard(self) -> None:
        composed, split = "caf\u00e9", "cafe\u0301"
        (self.root / "data" / composed).mkdir(parents=True)
        (self.root / "data" / composed / "a.json").write_text("{}")
        (self.root / "data" / (composed + ".json")).write_text("{}")
        if not (self.root / "data" / (split + ".json")).exists():
            self.skipTest("this filesystem treats the two forms as different names")
        (self.root / ".fixtures-guard").write_text(f"data/{composed}.json\ndata/{composed}/\n", encoding="utf-8")
        for path in (f"data/{split}.json", f"data/{split}/a.json"):
            with self.subTest(path=path):
                self.assertEqual(run(call("Edit", path, self.root), self.root).returncode, 2)
        (self.root / ".fixtures-guard").write_text(f"data/{split}.json\n", encoding="utf-8")
        self.assertEqual(run(call("Edit", f"data/{composed}.json", self.root), self.root).returncode, 2)

    def test_a_relative_path_is_read_from_the_working_folder(self) -> None:
        payload = call("Edit", "fixtures/orders.json", self.root)
        payload["cwd"] = str(self.root / "tests")
        self.assertEqual(run(payload, self.root, env_root=True).returncode, 2)
        self.assertEqual(run(payload, self.root).returncode, 2)

    def test_a_second_guard_list_planted_lower_down_does_not_switch_the_first_off(self) -> None:
        (self.root / "src" / ".fixtures-guard").write_text("# nothing listed\n")
        payload = call("Edit", str(self.root / "tests" / "fixtures" / "orders.json"), self.root)
        payload["cwd"] = str(self.root / "src")
        self.assertEqual(run(payload, self.root).returncode, 2)
        payload = call("Edit", str(self.root / ".fixtures-guard"), self.root)
        payload["cwd"] = str(self.root / "src")
        self.assertEqual(run(payload, self.root).returncode, 2)

    def test_the_block_message_quotes_the_line_as_the_owner_wrote_it(self) -> None:
        (self.root / ".fixtures-guard").write_text("./tests/fixtures/   # the evidence\n")
        result = run(call("Edit", "tests/fixtures/orders.json", self.root), self.root)
        self.assertEqual(result.returncode, 2)
        self.assertIn("`./tests/fixtures/`", result.stderr)


if __name__ == "__main__":
    unittest.main()
