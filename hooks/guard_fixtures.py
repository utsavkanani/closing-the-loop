#!/usr/bin/env python3
"""Block an edit to a file the project lists as a fixture.

A test that fails against a fixture is evidence. Editing the fixture until
the test passes destroys it. This hook stops the edit tools from changing a
fixture that already exists, and tells the agent what to do instead.

The project lists its fixtures in `.fixtures-guard` at its root: one pattern
per line, matched against the path from the project root. `*` matches any
run of characters, including `/`. Lines starting with `#` are comments.

It reads the hook's JSON from standard input and exits 2 to block. It
guards the edit tools only: a shell command can still change a file, so
this is one check among several, not a guarantee.
"""

from __future__ import annotations

import fnmatch
import json
import os
import sys
from pathlib import Path

GUARD_FILE = ".fixtures-guard"
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

MESSAGE = (
    "Blocked: {path} is listed as a fixture in {guard} (pattern `{pattern}`).\n"
    "A fixture is evidence. Do not edit it to make a test pass.\n"
    "Fix the code under test. If the fixture itself is wrong, stop and ask the "
    "owner; they can change it, or remove the pattern, themselves."
)


def patterns(root: Path) -> list[str]:
    """Return the patterns in the project's guard file, or none if absent."""
    try:
        lines = (root / GUARD_FILE).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]


def relative(target: str, root: Path) -> str | None:
    """Return the target as a `/` path from the root, or None if outside it."""
    path = Path(target)
    if not path.is_absolute():
        path = root / path
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None


def decide(payload: dict[str, object], root: Path) -> str | None:
    """Return the message that blocks this call, or None to allow it."""
    if payload.get("tool_name") not in EDIT_TOOLS:
        return None
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return None
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not isinstance(target, str) or not target:
        return None
    path = relative(target, root)
    if path is None or not (root / path).exists():
        return None  # outside the project, or a new file: creating a fixture is allowed
    for pattern in patterns(root):
        if fnmatch.fnmatchcase(path, pattern):
            return MESSAGE.format(path=path, guard=GUARD_FILE, pattern=pattern)
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0  # not our business to break the session on bad input
    if not isinstance(payload, dict):
        return 0
    cwd = payload.get("cwd")
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or (cwd if isinstance(cwd, str) else "."))
    message = decide(payload, root)
    if message is None:
        return 0
    print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
