#!/usr/bin/env python3
"""Check that the fixture guard's tests notice when the guard is broken.

Each mutant below is the hook with one deliberate defect. The tests must
fail on every one. A mutant the tests still pass on means a behaviour that
nothing checks. Run: python3 hooks/mutation_check.py

Exit code 0 if every mutant is caught, 1 if any survives, 2 if a mutant
could not be made because the hook's text has changed.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
HOOK = "guard_fixtures.py"
TESTS = "test_guard_fixtures.py"

# (what is broken, text in the hook, what replaces it)
MUTANTS: list[tuple[str, str, str]] = [
    ("never blocks", "    return 2\n", "    return 0\n"),
    ("blocks without saying why", "    print(message, file=sys.stderr)\n", ""),
    ("ignores the Write tool", '"Edit", "Write", ', '"Edit", '),
    ("ignores notebook paths", ' or tool_input.get("notebook_path")', ""),
    (
        "blocks a new fixture from being created",
        "if path is None or not (root / path).exists():",
        "if path is None:",
    ),
    (
        "treats comment lines as patterns",
        ' and not line.lstrip().startswith("#")',
        "",
    ),
    (
        "does not resolve `..` in a path",
        "path.resolve().relative_to(root.resolve())",
        "path.relative_to(root)",
    ),
    (
        "ignores the project folder from the environment",
        'os.environ.get("CLAUDE_PROJECT_DIR") or ',
        "",
    ),
    ("breaks the session on input that is not JSON", "        return 0  # not our", "        return 2  # not our"),
    ("guards every tool, not only the edit tools", "not in EDIT_TOOLS", "in ()"),
]


def tests_pass(folder: Path) -> bool:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(folder)],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main() -> int:
    source = (HERE / HOOK).read_text(encoding="utf-8")
    survivors: list[str] = []
    for name, old, new in MUTANTS:
        if source.count(old) != 1:
            print(f"cannot make mutant: {name} (its text was not found exactly once)")
            return 2
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copy(HERE / TESTS, folder / TESTS)
            (folder / HOOK).write_text(source.replace(old, new), encoding="utf-8")
            caught = not tests_pass(folder)
        print(f"{'caught  ' if caught else 'SURVIVED'}  {name}")
        if not caught:
            survivors.append(name)
    print(f"\n{len(MUTANTS) - len(survivors)} of {len(MUTANTS)} mutants caught.")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
