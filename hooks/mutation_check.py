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

# (what is broken, text in the hook, what replaces it, what the filesystem
#  must do for a test to be able to see it: "" for nothing special, "case"
#  if it must ignore case, "forms" if it must treat two Unicode forms of a
#  name as one)
MUTANTS: list[tuple[str, str, str, str]] = [
    ("never blocks", "    return 2\n", "    return 0\n", ""),
    ("blocks without saying why", "    print(message, file=sys.stderr)\n", "", ""),
    ("ignores the Write tool", '"Edit", "Write", ', '"Edit", ', ""),
    ("ignores notebook paths", ' or tool_input.get("notebook_path")', "", ""),
    ("guards every tool, not only the edit tools", "not in EDIT_TOOLS", "in ()", ""),
    ("blocks a new fixture from being created", "if not os.path.lexists(full):", "if False:", ""),
    ("lets the guard file itself be edited", "if matches(path, GUARD_FILE, any_case):", "if False:", ""),
    ("is fooled by a change of case below the project folder", "any_case = ignores_case(full)", "any_case = False", "case"),
    (
        "is fooled by a change of case in the project folder's own path",
        "        return os.path.samefile(folder, root)\n",
        "        return os.path.normpath(folder) == os.path.normpath(root)\n",
        "case",
    ),
    (
        "is fooled by a different Unicode form of a path",
        'return unicodedata.normalize("NFC", "/".join(reversed(names)))',
        'return "/".join(reversed(names))',
        "forms",
    ),
    (
        "is fooled by a different Unicode form of a pattern",
        'unicodedata.normalize("NFC", written.replace("\\\\", "/"))',
        'written.replace("\\\\", "/")',
        "forms",
    ),
    ("does not try the path as written", "for full in (as_written, followed):", "for full in (followed,):", ""),
    ("does not follow links", "followed = os.path.realpath(path)", "followed = as_written", ""),
    ("reads a relative path from the wrong folder", "base = cwd if cwd is not None else str(root)", "base = str(root)", ""),
    ("ignores the project folder from the environment", "    if named:\n", "    if False:\n", ""),
    ("does not look above the working directory", "(start, *start.parents)", "(start,)", ""),
    ("stops at the first guard list it finds", "    return holding or [start]\n", "    return holding[:1] or [start]\n", ""),
    ("treats comment lines as patterns", ' or line.startswith("#")', "", ""),
    ("keeps a comment at the end of a line", 're.split(r"\\s+#", line, maxsplit=1)[0]', "line", ""),
    ("does not read `\\` as `/`", 'written.replace("\\\\", "/")', "written", ""),
    ("keeps a leading `./`", 'while line.startswith("./"):', "while False:", ""),
    ("keeps a leading `/`", 'line = line.lstrip("/")', "pass", ""),
    ("does not take `folder/` as the whole folder", '            line += "*"\n', "            pass\n", ""),
    ("does not take a folder name as the whole folder", '            line += "/*"\n', "            pass\n", ""),
    ("trips on a byte order mark", 'encoding="utf-8-sig"', 'encoding="utf-8"', ""),
    (
        "guards nothing when the list is not UTF-8",
        'raise GuardUnreadable("it is not UTF-8 text") from error',
        "return []",
        "",
    ),
    (
        "guards nothing when the list cannot be opened",
        "raise GuardUnreadable(error.strerror or type(error).__name__) from error",
        "return []",
        "",
    ),
    ("crashes on a path it cannot follow", "except (OSError, ValueError, RuntimeError) as error:", "except KeyError as error:", ""),
    ("breaks the session on input that is not JSON", "        return 0\n    roots = project_roots(payload)", "        return 2\n    roots = project_roots(payload)", ""),
    ("says nothing when it ignores its input", "nothing was checked.", "", ""),
    ("quotes a pattern the owner did not write", "pattern=written)", "pattern=pattern)", ""),
]


def filesystem() -> set[str]:
    """Say what this filesystem does that some tests need."""
    does: set[str] = set()
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "café").write_text("")
        if (Path(tmp) / "CAFÉ").exists():
            does.add("case")
        if (Path(tmp) / "café").exists():
            does.add("forms")
    return does


def tests_pass(folder: Path) -> bool:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(folder)],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main() -> int:
    source = (HERE / HOOK).read_text(encoding="utf-8")
    does = filesystem()
    survivors: list[str] = []
    skipped = 0
    for name, old, new, needs in MUTANTS:
        if source.count(old) != 1:
            print(f"cannot make mutant: {name} (its text was not found exactly once)")
            return 2
        if needs and needs not in does:
            print(f"skipped   {name} (no test can see it on this filesystem)")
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
