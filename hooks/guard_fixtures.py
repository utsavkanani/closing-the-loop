#!/usr/bin/env python3
"""Block an edit to a file the project lists as a fixture.

A test that fails against a fixture is evidence. Editing the fixture until
the test passes destroys it. This hook stops the edit tools from changing a
fixture that already exists, and tells the agent what to do instead.

The project lists its fixtures in `.fixtures-guard` at its root, one
pattern per line, matched against the path from the project root:

    tests/fixtures/*        everything under the folder, at any depth
    tests/fixtures/         the same; so is the bare folder name
    tests/golden/*.json     `*` matches any run of characters, `/` included
    data/case-?.csv         `?` is one character, `[abc]` is one of a set
    # a comment             and so is anything after ` #` on a line

A leading `./` or `/` is ignored and `\\` is read as `/`. The guard file
itself is always guarded once it exists: only the owner changes the list.

It reads the hook's JSON from standard input and exits 2 to block. Three
things it does on purpose:

- With no guard file, or input it does not understand, it allows the call.
- With a guard file it cannot read, it blocks every edit and says why. The
  owner asked for a guard; a broken one must not look like a working one.
- It guards the edit tools only. A shell command can still change a file,
  so this is one check among several, not a guarantee.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import sys
from pathlib import Path

GUARD_FILE = ".fixtures-guard"
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

FIXTURE = (
    "Blocked: {path} is listed as a fixture in {guard} (pattern `{pattern}`).\n"
    "A fixture is evidence. Do not edit it to make a test pass.\n"
    "Fix the code under test. If the fixture itself is wrong, stop and ask the "
    "owner. Only the owner changes a fixture."
)
GUARD_ITSELF = (
    "Blocked: {guard} is the list of guarded fixtures. Only the owner changes "
    "it, by hand. If a pattern in it is wrong, stop and ask the owner."
)
UNREADABLE = (
    "Blocked: the fixture guard cannot read {guard} ({reason}), so it cannot "
    "tell which files are fixtures. Ask the owner to save it as a UTF-8 text "
    "file with one pattern per line, or to delete it. No edit is allowed "
    "until then."
)
CANNOT_CHECK = (
    "Blocked: the fixture guard could not check this edit ({reason}). "
    "Stop and tell the owner."
)


class GuardUnreadable(Exception):
    """The project has a guard file, and it cannot be read as a list."""


def project_root(payload: dict[str, object]) -> Path:
    """Return the project folder: from the environment, or the nearest
    folder at or above the working directory that holds a guard file."""
    named = os.environ.get("CLAUDE_PROJECT_DIR")
    if named:
        return Path(named)
    cwd = payload.get("cwd")
    start = Path(os.path.abspath(cwd if isinstance(cwd, str) and cwd else "."))
    for folder in (start, *start.parents):
        if os.path.lexists(folder / GUARD_FILE):
            return folder
    return start


def patterns(root: Path) -> list[str]:
    """Return the patterns in the project's guard file, or none if absent."""
    guard = root / GUARD_FILE
    if not os.path.lexists(guard):
        return []
    try:
        text = guard.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise GuardUnreadable("it is not UTF-8 text") from error
    except OSError as error:
        raise GuardUnreadable(error.strerror or type(error).__name__) from error
    found = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        line = re.split(r"\s+#", line, maxsplit=1)[0].replace("\\", "/")
        while line.startswith("./"):
            line = line[2:]
        line = line.lstrip("/")
        if line.endswith("/"):
            line += "*"
        elif not re.search(r"[*?\[]", line) and (root / line).is_dir():
            line += "/*"
        if line:
            found.append(line)
    return found


def spellings(target: str, root: Path) -> list[tuple[str, str]]:
    """Return each way the target can be written as a path from the root,
    with the full path it was taken from.

    A path is tried as written and with links followed, because a fixture
    can sit behind a link that leaves the project, and a project can be
    opened through a link. An edit is blocked if any spelling matches.
    """
    path = target if os.path.isabs(target) else os.path.join(root, target)
    as_written = os.path.normpath(path)
    followed = os.path.realpath(path)
    roots = (os.path.normpath(root), os.path.realpath(root))
    found: list[tuple[str, str]] = []
    for full in (as_written, followed):
        for base in roots:
            try:
                relative = Path(full).relative_to(base).as_posix()
            except ValueError:
                continue
            if relative != "." and (relative, full) not in found:
                found.append((relative, full))
    return found


def ignores_case(full: str) -> bool:
    """Say whether this file can also be reached with its case changed."""
    swapped = full.swapcase()
    if swapped == full:
        return False
    try:
        return os.path.samefile(full, swapped)
    except OSError:
        return False


def matches(path: str, pattern: str, any_case: bool) -> bool:
    if fnmatch.fnmatchcase(path, pattern):
        return True
    return any_case and fnmatch.fnmatchcase(path.casefold(), pattern.casefold())


def decide(payload: dict[str, object], root: Path) -> str | None:
    """Return the message that blocks this call, or None to allow it."""
    if payload.get("tool_name") not in EDIT_TOOLS:
        return None
    listed = patterns(root)  # raises if a guard file exists and is broken
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return None
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not isinstance(target, str) or not target:
        return None
    for path, full in spellings(target, root):
        if not os.path.lexists(full):
            continue  # a new file: creating a fixture, or the list, is allowed
        any_case = ignores_case(full)
        if matches(path, GUARD_FILE, any_case):
            return GUARD_ITSELF.format(guard=GUARD_FILE)
        for pattern in listed:
            if matches(path, pattern, any_case):
                return FIXTURE.format(path=path, guard=GUARD_FILE, pattern=pattern)
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = None
    if not isinstance(payload, dict):
        # Not ours to break the session on input we do not understand.
        print("fixture guard: the hook input was not the expected JSON; nothing was checked.", file=sys.stderr)
        return 0
    root = project_root(payload)
    try:
        message = decide(payload, root)
    except GuardUnreadable as error:
        message = UNREADABLE.format(guard=GUARD_FILE, reason=error)
    except (OSError, ValueError, RuntimeError) as error:
        if not os.path.lexists(root / GUARD_FILE):
            print(f"fixture guard: could not check this call ({error}); no guard file, so it was allowed.", file=sys.stderr)
            return 0
        message = CANNOT_CHECK.format(reason=error)
    if message is None:
        return 0
    print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
