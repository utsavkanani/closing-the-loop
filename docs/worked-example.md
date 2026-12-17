# Worked example: the fixture guard

This repository has one piece of code that matters: a hook that stops an
agent from editing a test fixture. This page is the record of taking that
hook through the loops. It is here because a method with no example is
only an opinion.

It is a small example: one hook of about two hundred lines, not a
product. It does not show several
builders on a full-stack feature, or a review on a real pull request.
What it does show is the thing the method is for: at each loop, something
independent of me found what I had missed.

## Design loop: the plan was the hypothesis

The first plan for this repository was a set of prompts and templates
with the tagline "rules the agent cannot bend". Before building, I gave
the plan to a reviewer with no context and asked for a verdict. It said:
rework. The findings that changed the repository:

| Finding | What changed |
|---|---|
| The evidence is circular. A repository of prompts has no code for the loops to run on. | The hook, its tests and this page. [ADR-008](DECISIONS.md) |
| "Rules the agent cannot bend" is a promise a prompt cannot keep. | One rule moved into code, with its limit stated. [ADR-004](DECISIONS.md) |
| Templates inside an installed plugin sit in a cache the user never opens. | The `init` skill copies them into the project. [ADR-006](DECISIONS.md) |
| The phrase in the name is already used by others. | They are cited, and the term is given as a definition. [ADR-002](DECISIONS.md) |
| Scores from reviewers the author commissioned read as theatre. | Findings and changes are published, not scores. [ADR-009](DECISIONS.md) |

Then the spikes. Each answered one question the design depended on,
against the real tool, not from memory.

| Question | How it was checked | Answer | What it changed |
|---|---|---|---|
| Can a hook stop an edit before it happens? | The hooks documentation, then a live session: one edit to a listed fixture, one to an ordinary file | Yes. Exit code 2 blocks the call and the message on standard error goes to the agent. The fixture was unchanged; the ordinary edit went through. | The design in ADR-004 |
| Is the plugin's folder available to a shell command? | A live session | No. It is filled in inside hook commands and skill text, but it is not an environment variable in the shell. | The `init` skill carries the path in its own text |
| How does a skill address an agent that a plugin installed? | A live session that listed the agents | With the plugin's name in front: `closing-the-loop:code-critic` | Every agent name in the three skills |
| Does it install into a clean project? | A scratch project and a throwaway configuration folder | Yes: marketplace added, plugin installed, agents, skills, hook and templates present | Nothing; it confirmed the layout |

The live-session spikes were run by hand and their output was not kept,
which this repository's own rule about evidence does not allow. The last
one can be repeated from the README's install commands. The others are
on my word until someone runs them again.

## Inner loop: tests, and a check on the tests

The first version of the hook had 11 tests. Passing tests say the code
does what the tests ask. They do not say the tests ask enough. So I broke
the hook on purpose, seven ways, and ran the tests against each broken
version. Six were caught. One survived: a version that treated comment
lines in the guard list as patterns. Nothing tested that. I added the
test, which made 12.

The 11-test version was not kept either: the earliest tag,
`round-1-reviewed`, already holds 12. That list of seven was not kept. Its
descendant is in the repository as
`hooks/mutation_check.py`. At that point it reported every mutant caught,
and I believed the hook was done.

## Thread loop: two reviewers who did not build it

Two reviewers read the hook in parallel: `code-critic` and
`reliability-critic`, from this repository's own `agents/` folder. Each
was given the files, the purpose and the contract (the README section and
the docstring). Neither was given my view of the code, and neither saw
the other's report. Both were told to probe with real inputs and to mark
a finding verified only if they had run it.

Both opened with the same finding:

> The agent can turn the guard off with the same edit tools it guards.
> Editing or overwriting `.fixtures-guard` is allowed, so the agent can
> remove the pattern and then edit the fixture. The block message names
> the guard file and mentions "remove the pattern", which points
> straight at this route.

The one rule this repository enforces in code could be switched off by
the thing it was meant to constrain, and my own error message said how.
Twelve passing tests and a clean mutation check had not shown it. They
could not have: both only measure the code against behaviour I had
already thought of.

Every finding from that round. The test named in the last column is in
`hooks/test_guard_fixtures.py` (each name starts with `test_`), so each
row can be checked. Both reports are in [`reviews/`](reviews/README.md)
as the reviewers wrote them, with the scripts they probed with.

| # | Finding | Found by | Reproduced | Decision | Test |
|---|---|---|---|---|---|
| 1 | The guard list can be edited with the edit tools, which turns the guard off | Both | Yes | Fixed. The list is always guarded once it exists | `the_guard_file_itself_cannot_be_edited` |
| 2 | On a disk that ignores case, `Tests/Fixtures/orders.json` reaches the real fixture and gets past the pattern | Both | Yes | Fixed, but not completely. See the second round | `a_change_of_case_does_not_get_past_the_guard` |
| 3 | A guard list saved as UTF-16, or a path the hook cannot follow, crashes the hook. The exit code is 1, so the edit goes ahead | Both | Crash: yes. That the edit then proceeds: from the documentation | Fixed, and the design changed: [ADR-010](DECISIONS.md) | `a_guard_file_that_cannot_be_read_blocks_and_says_why` |
| 4 | Patterns written the way people write `.gitignore` (`tests/fixtures/`, `./tests/fixtures/*` and others) match nothing, silently | Both | Yes | Fixed | `patterns_written_the_gitignore_way_still_guard` |
| 5 | A byte order mark at the start of the list breaks the first pattern | Both | Yes | Fixed | same test as 4 |
| 6 | A fixture behind a link that leaves the project is not guarded | reliability-critic | Yes | Fixed | `a_fixture_behind_a_link_that_leaves_the_project_is_guarded` |
| 7 | A broken link at a fixture path counts as a new file | reliability-critic | Yes | Fixed | `a_broken_link_at_a_fixture_path_is_guarded` |
| 8 | Without the project folder in the environment, a session started in a subfolder finds no guard list | reliability-critic | Yes | Fixed, and the fix opened a new hole. See the second round | `the_guard_file_is_found_from_a_subfolder` |
| 9 | A relative path is read from the project folder, not the working folder | code-critic | Yes | Fixed | `a_relative_path_is_read_from_the_working_folder` |
| 10 | `?` and `[...]` are live in patterns but only `*` was documented | code-critic | Yes | Documented in the README and the docstring | none; a documentation change |
| 11 | When the hook ignores input it does not understand, it says nothing | code-critic | Yes | Partly. It now says so on standard error. It still allows the call ([ADR-005](DECISIONS.md)) | `input_the_hook_ignores_is_named_on_stderr` |
| 12 | On Windows, `python3` is often missing, so the guard would be off without a word | Both | No. Nobody ran it on Windows | Declined for now. A launcher I cannot test is worse than a limit I can state. The README states it | none |
| 13 | Nothing caps the size of the guard list | reliability-critic | Measured, well inside the time limit | Declined. `hooks/timing_check.py` prints the numbers | none |
| 14 | The function that decides also reads the disk, which this repository's own rulebook advises against | code-critic | Yes, by reading | Declined. Almost every question this hook asks is a question about the disk, and the tests go through the real entry point | none |

That is nine fixed, one documented, one partly fixed and three declined.
No finding failed to reproduce; one could not be tried.

The fixes were made test first. I wrote a test for each finding, ran them
and watched them fail, and only then changed the hook. Afterwards each
reviewer's own probe script was run against the new version.

## Second round: a reader with no context breaks the fix

The method says a large fix gets a fresh review. This one nearly did not:
the first draft of this page listed it under "still open". A reader
pointed out that an essay arguing against the author's own judgment
should not publish on it.

So a third reviewer, who had seen neither the first version nor the first
round, was given the fixed hook and told to try to get a listed fixture
or the guard list edited. It did, three ways.

| # | Finding | Reproduced | Decision | Test |
|---|---|---|---|---|
| 15 | Changing the case of the project folder's own part of the path skips the check entirely. The guard list can be overwritten, then the fixture. Finding 2 was only fixed below the project folder | Yes | Fixed. The project folder is now recognised as the same folder on disk, however its path is spelled | `a_change_of_case_in_the_project_folder_does_not_get_past_the_guard` |
| 16 | A file name in a different Unicode form (the same letters, stored differently) opens the same file on macOS but does not match the pattern | Yes | Fixed. Paths and patterns are compared in one form | `a_different_unicode_form_of_a_name_does_not_get_past_the_guard` |
| 17 | My fix for finding 8 looks above the working folder for a guard list and stops at the first. The agent can plant an empty list lower down, and the real one is never read | Yes | Fixed. Every list at or above the working folder applies | `a_second_guard_list_planted_lower_down_does_not_switch_the_first_off` |
| 18 | The hooks documentation has an `onFailure: "block"` setting that makes a failed hook block the call. It would close finding 12, at a price: a machine without Python would have every edit blocked in every project | Read in the documentation; not tried | Open. It is an option in [ADR-010](DECISIONS.md), not yet decided | none |

Finding 15 is the same bug as finding 2, one folder higher. I had fixed
the case I was shown and not the class it belonged to. Finding 17 was
introduced by a fix. A second round is not a formality.

Where it stands, on Python 3.12 on macOS:

```
$ python3 -m unittest discover -s hooks
Ran 29 tests ... OK

$ python3 hooks/mutation_check.py
31 of 31 mutants caught.

$ python3 hooks/timing_check.py
1 pattern:       34 ms per call (median of 30)
20,001 patterns: 543 ms per call (median of 5)
```

The timings vary by machine and by run.

The question nobody asked in the design loop is the one I think about. My
spike asked whether a hook can block an edit. It never asked what happens
when the hook itself fails. The answer, in the hooks documentation, is
that the edit goes ahead unless the hook is set up otherwise. A reviewer
whose whole job was to look for what goes wrong asked that question,
saved a guard list as UTF-16, and had a crash in a minute.

## Outer loop: readers who came to it cold

Three readers were given the repository with no history. One followed the
README as a first-time user, in an empty project. One was the third
reviewer above, who also re-ran every number and opened every citation.
One was an engineering manager with ten minutes.

What they found, and what changed. The first two readers' reports are in
[`reviews/`](reviews/README.md). The manager's report is not published;
its main findings are in the table.

| Reader | Finding | What changed |
|---|---|---|
| First-time user | Every step that can run before the repository is public worked, and every number it re-ran matched this page | Nothing |
| First-time user | The `check.sh` that `init` copies exits 0 when every step is still a placeholder, so a check that checked nothing looks like a pass | It now exits 1 until every step is filled in |
| First-time user | The block message quotes a pattern the owner did not write | It quotes the line as written. Test: `the_block_message_quotes_the_line_as_the_owner_wrote_it` |
| First-time user | An ADR was marked "proposed" while the code already did what it decided | Decided, and marked so |
| Citation check | Four descriptions of other people's work said more than the source does: a stage name, an author and date not shown on the page, a list of steps, and a paraphrase that went further than the text | [`reading.md`](reading.md) now uses the sources' own words |
| Manager | The evidence is one hook, not several agents building a feature in parallel | Not changed. It is the first item under "still open" |
| Manager | "Independent" reviewers that share a model with the author may share its blind spots | Now stated, below |
| Manager | The summary said "ten fixed" when two of those were a documentation change and a partial fix | The counts above are exact |
| Manager | The second fresh review was listed as open | It was run. See the second round |

## What is still open

- **A real thread.** One hook is not several builders working in parallel
  on a feature, and nothing here went through review on a pull request.
  This is the largest gap between what the method describes and what this
  page shows.
- **How independent the reviewers are.** Every reviewer here is an agent
  running on the same family of model as the author, with a prompt I
  wrote. They had different jobs and no sight of each other, and they
  found what I had missed. But two reviewers agreeing is weaker evidence
  than it looks when they may share a blind spot. A person, or a
  different model, is a better second reviewer. None was used here.
- **Windows and Linux.** Everything above ran on macOS. Two tests skip
  themselves on a disk that tells upper case from lower, or that treats
  two Unicode forms as different names.
- **A failed hook.** If `python3` is missing or the hook times out, the
  edit goes ahead. Finding 18 has the setting that would change that and
  what it would cost.
- **The shell, and the settings.** The guard covers the edit tools. A
  shell command can still change a fixture or the list, and an agent
  that can edit the project's Claude Code settings may be able to turn
  the plugin off. Listing `.claude/` in the guard list covers the second;
  I have not tested it. The first will not be closed by this hook
  ([ADR-004](DECISIONS.md)).
- **Notebook and multi-edit calls.** They are tested with the input shape
  I expect. The hooks documentation does not list either as a tool name,
  so those two matchers may never fire.
- **A third round.** The second round found three ways through. Nothing
  says a third would find none.

## Run it yourself

From a clone of this repository:

```sh
python3 -m unittest discover -s hooks    # the hook's tests
python3 hooks/mutation_check.py          # the check on the tests
python3 hooks/timing_check.py            # what one call costs

# the hook by hand: exit code 2 and a message
mkdir -p /tmp/demo/tests/fixtures && cd /tmp/demo
echo '{}' > tests/fixtures/orders.json
echo 'tests/fixtures/' > .fixtures-guard
echo '{"cwd":"/tmp/demo","tool_name":"Edit","tool_input":{"file_path":"/tmp/demo/tests/fixtures/orders.json"}}' \
  | env -u CLAUDE_PROJECT_DIR python3 /path/to/your/clone/hooks/guard_fixtures.py; echo "exit $?"
```
