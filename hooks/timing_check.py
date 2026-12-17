#!/usr/bin/env python3
"""Measure what the fixture guard costs per call.

Run: python3 hooks/timing_check.py
Prints the median time of one hook call with a one-line guard list and
with a 20,000-line one. The hook's time limit in hooks.json is 10 seconds.
"""

from __future__ import annotations

import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HOOK = Path(__file__).with_name("guard_fixtures.py")


def median_ms(root: Path, runs: int) -> float:
    target = root / "tests" / "fixtures" / "orders.json"
    payload = json.dumps({"cwd": str(root), "tool_name": "Edit", "tool_input": {"file_path": str(target)}})
    env = {"PATH": "/usr/bin:/bin", "CLAUDE_PROJECT_DIR": str(root)}
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        result = subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True, env=env)
        times.append((time.perf_counter() - start) * 1000)
        assert result.returncode == 2, result.stderr
    return statistics.median(times)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        (root / "tests" / "fixtures").mkdir(parents=True)
        (root / "tests" / "fixtures" / "orders.json").write_text("{}")
        guard = root / ".fixtures-guard"
        guard.write_text("tests/fixtures/\n")
        print(f"1 pattern:       {median_ms(root, 30):.0f} ms per call (median of 30)")
        guard.write_text("".join(f"other/file-{n}.json\n" for n in range(20000)) + "tests/fixtures/\n")
        print(f"20,001 patterns: {median_ms(root, 5):.0f} ms per call (median of 5)")
    print(f"Python {sys.version.split()[0]} on {sys.platform}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
