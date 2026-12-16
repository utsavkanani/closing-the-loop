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

# (what is broken, text in the hook, what replaces it, needs a filesystem
#  that ignores case)
MUTANTS: list[tuple[str, str, str, bool]] = [
    ("never blocks", "    return 2\n", "    return 0\n", False),
    ("blocks without saying why", "    print(message, file=sys.stderr)\n", "", False),
    ("ignores the Write tool", '"Edit", "Write", ', '"Edit", ', False),
    ("ignores notebook paths", ' or tool_input.get("notebook_path")', "", False),
    ("guards every tool, not only the edit tools", "not in EDIT_TOOLS", "in ()", False),
    ("blocks a new fixture from being created", "if not os.path.lexists(full):", "if False:", False),
    ("lets the guard file itself be edited", "if matches(path, GUARD_FILE, any_case):", "if False:", False),
    ("is fooled by a change of case", "any_case = ignores_case(full)", "any_case = False", True),
    ("does not try the path as written", "for full in (as_written, followed):", "for full in (followed,):", False),
    ("does not follow links", "followed = os.path.realpath(path)", "followed = as_written", False),
    ("ignores the project folder from the environment", "    if named:\n", "    if False:\n", False),
    ("does not look above the working directory", "(start, *start.parents)", "(start,)", False),
    ("treats comment lines as patterns", ' or line.startswith("#")', "", False),
    ("keeps a comment at the end of a line", 're.split(r"\\s+#", line, maxsplit=1)[0]', "line", False),
    ("does not read `\\` as `/`", '.replace("\\\\", "/")', "", False),
    ("keeps a leading `./`", 'while line.startswith("./"):', "while False:", False),
    ("keeps a leading `/`", 'line = line.lstrip("/")', "pass", False),
    ("does not take `folder/` as the whole folder", '            line += "*"\n', "            pass\n", False),
    ("does not take a folder name as the whole folder", '            line += "/*"\n', "            pass\n", False),
    ("trips on a byte order mark", 'encoding="utf-8-sig"', 'encoding="utf-8"', False),
    (
        "guards nothing when the list is not UTF-8",
        'raise GuardUnreadable("it is not UTF-8 text") from error',
        "return []",
        False,
    ),
    (
        "guards nothing when the list cannot be opened",
        "raise GuardUnreadable(error.strerror or type(error).__name__) from error",
        "return []",
        False,
    ),
    ("crashes on a path it cannot follow", "except (OSError, ValueError, RuntimeError) as error:", "except KeyError as error:", False),
    ("breaks the session on input that is not JSON", "        return 0\n    root = project_root(payload)", "        return 2\n    root = project_root(payload)", False),
    ("says nothing when it ignores its input", "nothing was checked.", "", False),
]


def ignores_case() -> bool:
    here = str(HERE.resolve())
    try:
        return here.swapcase() != here and Path(here.swapcase()).samefile(here)
    except OSError:
        return False


def tests_pass(folder: Path) -> bool:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(folder)],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main() -> int:
    source = (HERE / HOOK).read_text(encoding="utf-8")
    any_case = ignores_case()
    survivors: list[str] = []
    skipped = 0
    for name, old, new, needs_any_case in MUTANTS:
        if source.count(old) != 1:
            print(f"cannot make mutant: {name} (its text was not found exactly once)")
            return 2
        if needs_any_case and not any_case:
            print(f"skipped   {name} (this filesystem tells upper case from lower case)")
            skipped += 1
            continue
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copy(HERE / TESTS, folder / TESTS)
            (folder / HOOK).write_text(source.replace(old, new), encoding="utf-8")
            caught = not tests_pass(folder)
        print(f"{'caught  ' if caught else 'SURVIVED'}  {name}")
        if not caught:
            survivors.append(name)
    tried = len(MUTANTS) - skipped
    print(f"\n{tried - len(survivors)} of {tried} mutants caught.")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
