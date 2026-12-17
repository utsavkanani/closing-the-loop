# Round 1: reliability-critic report on the fixture guard
Reviewed the first version of the hook (12 tests).

Tests (12) and the mutation check (10 of 10 caught) pass on a copy. Probe harness: a scratch project with `tests/fixtures/orders.json` and a `.fixtures-guard` file containing `tests/fixtures/*`, with CLAUDE_PROJECT_DIR set. The probes are in `probe.py` (run as `python3 probe.py hooks/guard_fixtures.py`), plus an inline timing script. Python 3.12.8, macOS APFS.

| Finding | Evidence | Status | Severity | Suggested change |
|---|---|---|---|---|
| The agent can edit `.fixtures-guard` itself, remove the pattern, then edit the fixture. Both steps go through the guarded edit tools. The block message even mentions removing the pattern. | Edit on `.fixtures-guard` gives exit 0 | verified | High | Always guard GUARD_FILE (treat it as an implicit pattern). Put that in the README. |
| Case bypass on case-insensitive filesystems (macOS default, Windows). `Tests/Fixtures/orders.json` opens the real fixture, but the match is case-sensitive (`fnmatchcase`), and `resolve()` keeps the casing it was given. | `Path(...).exists()` gives True; hook gives exit 0. Absolute `.../TESTS/fixtures/orders.json` also gives exit 0. | verified | High | Normalise case before matching: `os.path.normcase` plus case-folding of both sides on darwin/win32, or match against the real on-disk name. Add a test. |
| A crash lets the edit through without a clean message. An uncaught exception gives exit 1, which Claude Code treats as a non-blocking error, so the edit goes ahead with a traceback. Triggers I hit: a path too long for the filesystem (OSError from `resolve`/`exists`), a symlink loop (RuntimeError from `resolve`), and a UTF-16 `.fixtures-guard` (UnicodeDecodeError: only OSError is caught). UTF-16 is what PowerShell 5's `echo x > file` writes. | Exit 1 with `OSError: [Errno 63] File name too long`, `RuntimeError: Symlink loop`, `UnicodeDecodeError ... 0xff`. Exit-1 semantics from the hooks docs, not re-read this session. | verified (crash); unverified (exit-1 = proceed) | High | Wrap `decide` in one handler. Decide on purpose whether a crash blocks or allows, and print what failed, on which path and what to do. Catch UnicodeDecodeError on the guard file and say the file must be UTF-8. |
| A broken guard file guards nothing, and nobody is told. A guard file that is unreadable (mode 000), is a directory, starts with a UTF-8 BOM (the first pattern gets U+FEFF in front and never matches), or holds patterns that can never match (`tests/fixtures/`, `tests/fixtures`, `./tests/fixtures/*`, `/tests/fixtures/*`) all give exit 0. Owners will write these from .gitignore habits. This breaks GUIDELINES Part B "No error is swallowed". | Each case gives exit 0, while `tests/fixtures/**` gives 2 | verified | Medium | Read with `utf-8-sig`. Strip a leading `./` or `/`. Treat a trailing `/` or a bare directory name as `dir/*`. Report an unreadable guard file on stderr, not silently. Document the pattern syntax with these examples. |
| A fixture reached through a symlink that leaves the project is not guarded. `tests/fixtures/shared -> ../shared_fixtures` resolves outside the root, so it counts as "outside the project". | Exit 0 | verified | Medium | Match the unresolved, normalised (`os.path.normpath`) relative path as well as the resolved one, and block if either matches. |
| A dangling symlink at a fixture path counts as a new file, so Write is allowed through it. | Write gives exit 0 | verified | Low | Use `os.path.lexists`. |
| Without CLAUDE_PROJECT_DIR, a subdirectory cwd means no guard: the root becomes the cwd and the guard file is not found. | cwd=`proj/tests`, absolute fixture path: exit 0 | verified | Low (the env var is normally set) | Walk up from cwd to find `.fixtures-guard`. |
| On Windows, `python3` is often missing (`py`/`python` instead) or is the Store stub. If the command is not found, the hook errors without blocking, so the guard is silently off. | Not run on Windows | unverified | Medium for Windows users | Say in the README that Windows needs `python3` on PATH, or ship a launcher. Check what the docs say about the hook shell on Windows. |

## Bounds

All verified, and fine against the 10 s timeout: about 30 ms per call with no pattern; 245 ms and 124 MB RSS for a Write carrying 50 MB of content (`/usr/bin/time -l`); 434 ms with 20,001 patterns. Nothing caps the guard-file size, but a cap is not needed at these numbers.

## Not checked

Windows and Linux runs (backslash paths, drive-letter case, `${CLAUDE_PLUGIN_ROOT}` quoting under the Windows shell); MultiEdit/NotebookEdit payload shapes in the current Claude Code; how the shipped plugin resolves CLAUDE_PLUGIN_ROOT; hard links; races between the check and the write (TOCTOU, low value here). I could not read the docs fetch result, so the claims about exit 1 and timeouts are not re-verified (https://code.claude.com/docs/en/hooks).

## Fine as is

Bad, non-object or non-UTF-8 JSON on stdin gives exit 0 by design and is tested; a NUL byte in the path gives exit 0 with no crash; `..` paths are resolved; the env var takes precedence over cwd; non-edit tools are ignored; the block message is clear and names the path, the pattern and the next step; the mutation check is a good habit and all 10 mutants are caught.
