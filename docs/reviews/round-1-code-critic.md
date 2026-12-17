# Round 1: code-critic report on the fixture guard
Reviewed the first version of the hook (12 tests).

The guard works for the cases its tests cover. All 12 tests pass and all 10 mutants are caught. It still has one direct bypass through the edit tools themselves, and several ways a reasonable `.fixtures-guard` silently protects nothing.

Probe script: `probe.py`, run with `python3 -I probe.py` against a scratch copy of the hooks. Every finding marked verified below came from that run unless a different command is shown.

## Fix before commit

| Finding | Evidence | Status | Severity | Suggested change |
|---|---|---|---|---|
| The agent can turn the guard off with the same edit tools it guards. Editing or overwriting `.fixtures-guard` is allowed, so the agent can remove the pattern and then edit the fixture. The block message names the guard file and mentions "remove the pattern", which points straight at this route. | probe: `exit 0  Edit the guard file itself` and `exit 0  Write the guard file itself`; the logic is at `hooks/guard_fixtures.py:56-72` | verified | high | Always block edit tools on `.fixtures-guard` when it exists, with a message saying only the owner changes it. Add a test and a mutant for this. |
| On a case-insensitive filesystem (macOS by default, Windows), changing the case of the path gets past the guard. `resolve()` keeps the case it was given, `exists()` is true, and `fnmatchcase` fails. | probe: `case-changed path exists on disk: True`, then `exit 0  case-changed path` | verified | medium | Before matching an existing file, get its on-disk name (walk the parent folders with `os.listdir` and `samefile`). Or match case-insensitively when the root also exists under a swapped case. Add a test that is skipped on case-sensitive filesystems. |
| Natural ways to write a pattern match nothing, and nothing says so. `tests/fixtures/`, `tests/fixtures`, `./tests/fixtures/*`, `/tests/fixtures/*`, `tests\fixtures\*` and `tests/fixtures/*  # evidence` all give `exit 0`. The owner believes the folder is guarded when it is not. | probe: 6 lines, each `exit 0` | verified | medium | Strip a leading `./` or `/`. Treat a pattern ending in `/`, or one that names a folder, as "everything under it". Either support or document inline comments. Add one test per form. |

## Worth considering

| Finding | Evidence | Status | Severity | Suggested change |
|---|---|---|---|---|
| A guard file that is not UTF-8 crashes the hook with exit 1 and a traceback, so the guard is off. Claude Code treats a hook exit other than 0 or 2 as a non-blocking error. | probe: `exit 1  guard file not UTF-8 ... UnicodeDecodeError`. Only `OSError` is caught at `guard_fixtures.py:40`. | crash verified; Claude Code's handling of exit 1 unverified | low | Read with `encoding="utf-8-sig", errors="replace"`. |
| A UTF-8 byte order mark (BOM) at the start of the file silently breaks the first pattern, which Windows editors make likely. | probe: `exit 0  guard file with UTF-8 BOM` | verified | low | Same fix: `utf-8-sig`. |
| `?` and `[...]` are live glob syntax, but the docstring and README only describe `*`. A literal name such as `tests/fixtures/[id].json` never matches itself. | `python3 -I -c "...fnmatchcase('tests/fixtures/[id].json','tests/fixtures/[id].json')..."` printed `False True` | verified | low | Document the full glob syntax, or escape everything except `*`. |
| The hook fails open without a word when the JSON is bad, when the guard path is a folder or unreadable, or when `file_path` has the wrong type. Part B says "No error is swallowed". Failing open is a fair choice for a hook, but the owner never learns the guard is off. | probe: `exit 0  guard path is a directory`, `exit 0  file_path is a list`; `guard_fixtures.py:38-41, 76-79` | verified | low | Keep exit 0, but print one line on stderr naming what was ignored. Claude Code shows non-blocking hook output in verbose mode or the transcript (unverified). |
| `python3` in `hooks.json` may not exist on Windows, where only `python` or `py` is common. Each edit would then raise a non-blocking hook error. | `hooks/hooks.json:10` | unverified (no Windows to test on) | low | State the Python 3 requirement and supported platforms in the README. |
| `decide()` does file I/O: it reads patterns, resolves paths and checks existence. That goes against Part B's "logic is separate from I/O", and it is why every test spawns a subprocess. | `guard_fixtures.py:56-72` | verified by reading | low | Have `decide` take the patterns and an `exists` flag, and test it directly. Keep a few subprocess tests for `main`. |
| A relative `file_path` is resolved against the project root, not against the payload's `cwd`, which is how the tool would resolve it. | probe: `exit 0  relative path, cwd=src` | verified, but low reach: the edit tools ask for absolute paths | low | Resolve relative paths against `cwd` when it is present. |

## What I did not check

- `claude plugin validate .`. I did not run it, so whether the manifest and `hooks.json` load, including the top-level `"description"` key, is unchecked.
- The hook running inside a real Claude Code session: the payload shape for each tool, and whether `CLAUDE_PROJECT_DIR` is always set.
- Windows.
- Python versions other than 3.12.8.
- Whether Edit writes through a fixture that is a symlink to a file outside the project. The hook allows it (`exit 0`); I did not check what the tool then does.

## Fine as it is

- Path climbing with `..` and a symlinked folder that leads into the fixtures are both blocked.
- CRLF line endings in the guard file work.
- `CLAUDE_PROJECT_DIR` takes priority over `cwd`.
- Creating a new fixture is allowed.
- Non-edit tools are ignored.
- The matcher, exit code 2 on stderr, and the 10 s timeout are right for a PreToolUse block.
- The tests assert behaviour through the real entry point. `mutation_check.py` is a good addition: all 10 mutants are caught, and each fix above should add a mutant of its own.
- The README states the Bash limitation honestly.
