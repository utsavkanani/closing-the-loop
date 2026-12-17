# Outer loop: a first-time user follows the README

Read the version after round 1 (24 tests).

Of the README's steps that can run before the repo is on GitHub, all worked. Two content gaps would embarrass a public release: an unfinished essay and a "proposed" ADR that the code already relies on.

| Finding | Evidence | Status | Severity | Suggested change |
|---|---|---|---|---|
| The essay is visibly unfinished. Section 6 has a heading and no text, and a draft note is still at the top. The README sends readers here first ("`docs/essay.md`: the reasoning"). | `docs/essay.md:3` `<!-- DRAFT. Sections 1 and 7 are for [the author] to rewrite in [the author's] own words. Delete this comment before publishing. -->`; `docs/essay.md:151` is `## 6. The outer loop: reading it cold` followed only by `<!-- outer-loop -->` (found with `grep -rn '<!--'`) | verified | high | Write section 6 or remove it. Delete the draft comment. On GitHub the comment is hidden, but the empty heading shows and the raw file shows both. |
| The worked example has the same empty outer-loop section. It is the page offered as the evidence that the method works. | `docs/worked-example.md:117-119`: `## Outer loop: readers who came to it cold` then `<!-- outer-loop -->` | verified | high | Fill it from this review round or drop the heading. Don't present four loops and show three. |
| ADR-010 is marked "proposed", yet the README and the code treat its behaviour as settled. By the repo's own rule (a person decides), that decision is still open. | `docs/DECISIONS.md` table: `010 \| A guard list that cannot be read blocks every edit \| proposed`; README: "A list it cannot read blocks every edit". UTF-16 list test: `exit 2`, "No edit is allowed until then." | verified | medium | Have the owner accept it, or say in the README that it is not yet decided. |
| The `check.sh` that `init` copies exits 0 when it has checked nothing. That contradicts the repo's own principle that "a broken guard must not look like a working one". | `bash scripts/check.sh` in the scratch project prints "5 step(s) still TODO; nothing was checked there." with `check rc=0` | verified | medium | Exit non-zero while any step is TODO, or say in `CLAUDE.md`/the template why it does not. |
| An ADR points to an essay heading that does not exist. | `docs/DECISIONS.md`, ADR-008: "The essay says so under 'loops still open'". The essay's heading is "7. The loops I have not closed". | verified | low | Use the real heading and link it. |
| The README says everything in `templates/` is plain Markdown. Two of the files are shell scripts. | README: "Everything in `templates/` and `agents/` is plain Markdown you can copy"; the file list shows `templates/scripts/check.sh` and `check-names.sh` | verified | low | Say "Markdown and two shell scripts". |
| The block message shows a pattern the user did not write. | `.fixtures-guard` holds `tests/fixtures/`; the hook replies "(pattern `tests/fixtures/*`)" | verified | low | Quote the line as it is written in the file. |
| The "Run it yourself" demo needs the plugin's folder, which a marketplace user cannot see. | `docs/worked-example.md`: `python3 /path/to/closing-the-loop/hooks/guard_fixtures.py` | verified (the demo itself works: I replayed it through a symlinked path like macOS `/tmp`, `exit 2`) | low | Add "from a clone of this repository". |
| The GitHub install commands and the `homepage`/`repository` URLs do not work yet. | `curl` on the repository's GitHub URL returns 404 | verified (expected before push) | low | Re-check after pushing. |
| I could not check what the cited pages say: author and date of the playbook, its "Maintenance and closing the loop" stage, the four practices credited to it, and the hooks rules on exit codes. | All 9 external links return HTTP 200 with `curl -L`. My page-fetch subagent's report never reached me. | unverified | medium | Before release, check each sentence in `docs/reading.md` against its source. That file says more about other people's work than anything else in the repo. |

**What I ran, all verified:**
- **Local install:** I used an isolated config and a scratch project. `marketplace add` and `install --scope project` both succeeded, and `plugin list` shows `closing-the-loop@closing-the-loop` 0.1.0 enabled. The only project file written was `.claude/settings.json` with `enabledPlugins`.
- **`claude plugin validate`:** passed. It lists 1 hook, 4 skills and 5 agents, matching the README. Its one warning is that the plugin has no icon.
- **Tests:** the hooks suite ran 24 tests and the scripts suite ran 6, all OK.
- **`mutation_check.py`:** 25 of 25 mutants caught. That matches the worked example's figures.
- **`init_project.py`:** created 15 files. A second run created 0 and left 15 alone, so "never overwrites" holds.
- **The hook by hand:**
  - An existing fixture was blocked (exit 2), and so was a relative path.
  - `NotebookEdit` was blocked, using the input shape the repo's own tests use (not confirmed against the current tool).
  - An edit to `.fixtures-guard` itself was blocked.
  - A new fixture and an ordinary file were allowed.
  - A UTF-16 list blocked every edit with a clear message.
  - Input that was not JSON was allowed, with a note on stderr.

**What I did not check:**
- Any skill or agent running in a real Claude Code session; I was told not to start one.
- The full source of `guard_fixtures.py`, `mutation_check.py`, and the test file (I read headers and behaviour only).
- The templates beyond `check.sh`, and the `design-loop` skill and the other four agents, other than `code-critic`.
- Windows and Linux.
- Whether `/closing-the-loop:init` is actually offered as a slash command.

**Good enough to leave alone:**
- The README's structure, the install section, and the "What this is not" and "Three things to know" lists.
- The fixture guard's behaviour and the way its limits are stated.
- The ADR format, with options and the reasons each was turned down.
- The worked example's findings table, including the two declined findings.
- `.gitignore`: the stray `__pycache__` folders in the working tree are already ignored.

I would trust this. The main idea comes across in two minutes: a loop is closed only when evidence comes from someone other than the author and a person decides. Every number I could re-run matched (24 tests, 25 of 25 mutants, the install layout). The hook does what the README says, limits included. What would most damage that trust is the unfinished writing: an empty section and a "delete before publishing" note in the essay the README sends you to first. Finish or remove both outer-loop sections, and settle ADR-010, before pushing.

Scratch work was kept in a scratch project. Nothing was written inside the repository.
