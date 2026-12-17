#!/usr/bin/env python3
"""Copy the templates into a project. Never overwrites a file.

Run: python3 scripts/init_project.py <project folder>

Prints what it created and what it left alone because it already existed.
Exit code 0 on success, 2 if the folder does not exist.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

# template, relative to templates/ -> where it goes in the project
PLACES = {
    "CLAUDE.md": "CLAUDE.md",
    "GUIDELINES.md": "docs/GUIDELINES.md",
    "DECISIONS.md": "docs/DECISIONS.md",
    "PLAN.md": "docs/PLAN.md",
    "01-requirements.md": "docs/01-requirements.md",
    "02-spec.md": "docs/02-spec.md",
    "03-architecture.md": "docs/03-architecture.md",
    "RELEASE-GATES.md": "docs/RELEASE-GATES.md",
    "spike.md": "docs/formats/spike.md",
    "thread-contract.md": "docs/formats/thread-contract.md",
    "agent-brief.md": "docs/formats/agent-brief.md",
    "specialist-agent.md": "docs/formats/specialist-agent.md",
    "scripts/check.sh": "scripts/check.sh",
    "scripts/check-names.sh": "scripts/check-names.sh",
}

GUARD = """\
# One pattern per line, matched against the path from the project root.
# `*` matches any run of characters, including `/`. A folder name guards
# everything under it.
# The closing-the-loop hook blocks the edit tools from changing a listed
# file that already exists, and from changing this file. Edit this file
# by hand. Example:
# tests/fixtures/
"""


def init(project: Path) -> tuple[list[str], list[str]]:
    """Copy what is missing. Return (created, left alone)."""
    created: list[str] = []
    kept: list[str] = []
    for template, place in PLACES.items():
        target = project / place
        if target.exists() or target.is_symlink():
            kept.append(place)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(TEMPLATES / template, target)  # keeps the executable bit
        created.append(place)
    guard = project / ".fixtures-guard"
    if guard.exists() or guard.is_symlink():
        kept.append(".fixtures-guard")
    else:
        guard.write_text(GUARD, encoding="utf-8")
        created.append(".fixtures-guard")
    return created, kept


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not Path(argv[1]).is_dir():
        print("usage: init_project.py <project folder>   (the folder must exist)", file=sys.stderr)
        return 2
    created, kept = init(Path(argv[1]))
    print(f"Created {len(created)}:")
    for place in created:
        print(f"  {place}")
    print(f"Left alone because it already exists, {len(kept)}:")
    for place in kept:
        print(f"  {place}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
