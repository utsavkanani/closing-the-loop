# Decisions

The choices made in building this repository, as ADRs: context, options,
decision, consequences. An accepted ADR is settled. A change of mind is a
new ADR, never a quiet edit.

| ADR | Decision | Status |
|---|---|---|
| 001 | One repository: a plugin and copyable templates | accepted |
| 002 | The name, the term, and citing the neighbours | accepted |
| 003 | Reviewers only: five agents, no builders | accepted |
| 004 | One rule enforced in code: the fixture guard | accepted |
| 005 | The hook is plain Python and never blocks on bad input | accepted; narrowed by 010 |
| 006 | Templates reach a project through `init`, which never overwrites | accepted |
| 007 | Pull requests, CI, evals and production are left to the official tools | accepted |
| 008 | The worked example is this repository's own code | accepted |
| 009 | Publish findings and what changed, not scores | accepted |
| 010 | A guard list that cannot be read blocks every edit | accepted |

## ADR-001: One repository: a plugin and copyable templates

**Context.** The material is a rulebook, document formats, reviewer
prompts and one hook. Some readers want to install it. Others want to read
one file and copy it.

**Options.**
1. Templates only. Easy to read; nothing runs, and the hook cannot ship.
2. Plugin only. Installs in one step; the files sit in a cache where a
   reader does not look.
3. Both, in one repository.

**Decision.** Option 3. Everything is plain Markdown at the top level, and
the same folders are a valid plugin.

**Consequences.** The layout must satisfy the plugin format, so
`claude plugin validate .` is part of the checks. Templates inside an
installed plugin are not in the user's project; ADR-006 deals with that.

## ADR-002: The name, the term, and citing the neighbours

**Context.** "Closing the loop" is a common phrase. Others use it for
agent work, and Anthropic's AI-native SDLC playbook uses it for its last
stage, where production signals come back as new intent.
[`reading.md`](reading.md) lists them.

**Options.**
1. A new, unused name. No collision; says less.
2. Keep the phrase, define it narrowly, and cite the others.

**Decision.** Option 2. The repository is `closing-the-loop`. The practice
is called closed-loop development and is defined in one sentence: a loop
is closed only when evidence from something independent of the author
comes back, and a person decides what to do about it.

**Consequences.** This is a definition, not an invention, and the README
says so. Where this use differs from another (for example, the playbook's
stage is about production; here every stage has its own loop), the
difference is stated next to the citation.

## ADR-003: Reviewers only: five agents, no builders

**Context.** Large collections of agents already exist, with a role for
every job. A builder agent is mostly a description of a stack, which
differs in every project.

**Options.**
1. A full crew: architects, builders, testers, reviewers.
2. Reviewers only, with a format for briefing a builder.

**Decision.** Option 2. The five agents are the ones that close a loop:
`fresh-reader`, `code-critic`, `reliability-critic`, `outside-reader` and
`release-gate`. All are told to change nothing. That is an instruction
and not a guarantee: four of them can run shell commands. Builders are
briefed with
`templates/agent-brief.md`.

**Consequences.** The repository is small and will look thin beside a
collection. A project that wants a domain expert writes one from
`templates/specialist-agent.md`.

## ADR-004: One rule enforced in code: the fixture guard

**Context.** A rule in a prompt is advice. An agent under pressure to make
a test pass can edit the expected result instead of the code, and the test
then proves nothing. An early draft of this repository promised "rules the
agent cannot bend". A reviewer pointed out that a prompt cannot promise
that.

**Options.**
1. Keep the rule in the rulebook only.
2. A hook that blocks the edit tools from changing a listed fixture.
3. A hook that also inspects shell commands.

**Decision.** Option 2. Option 3 cannot be made reliable: there are too
many ways for a shell command to write a file, and a guard that looks
complete but is not is worse than one with a stated limit.

**Consequences.** The guard covers the edit tools only, and the README
says so. The same limit applies one level up: an agent that can edit the
project's Claude Code settings may be able to turn the plugin off. The reviewers are also told to check whether a fixture changed.
The project chooses what counts as a fixture, in `.fixtures-guard`.

## ADR-005: The hook is plain Python and never blocks on bad input

**Context.** The hook runs before every edit in someone else's project.
If it fails, it must not take their session down with it.

**Options.**
1. A shell script with `jq`. One more tool to install.
2. Python with the standard library only.

**Decision.** Option 2. On input it does not understand, a missing guard
file or a path outside the project, the hook allows the edit.

**Consequences.** It needs `python3` on the path. Failing open means a
malformed call is not guarded; that is the price of never breaking a
session. The behaviour is covered by `hooks/test_guard_fixtures.py`, and
`hooks/mutation_check.py` checks that the tests notice when it breaks.

## ADR-006: Templates reach a project through `init`, which never overwrites

**Context.** A plugin installs into a cache. Its templates are not in the
user's project, and the plugin's folder is not available to the shell as a
variable.

**Options.**
1. Tell the reader to copy the files by hand.
2. An `init` skill that copies them.

**Decision.** Option 2. `init` lists what already exists, leaves those
files alone, copies the rest and does not commit.

**Consequences.** A project that already has a `CLAUDE.md` keeps it and
merges by hand. Copying by hand still works for anyone who does not want
the plugin.

## ADR-007: Pull requests, CI, evals and production are left to the official tools

**Context.** Opening a pull request, reviewing it automatically, running
agents in CI, evals and watching production all have maintained tools and
a published playbook from the vendor.

**Options.**
1. Write skills for each, for completeness.
2. Hand them off, and say where each stage is covered.

**Decision.** Option 2. [`lifecycle.md`](lifecycle.md) maps every stage
to the loop that covers it here, or to the tool that covers it elsewhere.

**Consequences.** This is not a full software lifecycle kit and does not
claim to be. The part it adds is before the code (spikes, a spec treated
as a hypothesis, decisions on record) and after the review (the owner
triages every finding).

## ADR-008: The worked example is this repository's own code

**Context.** A reviewer of the first plan found the evidence circular: a
repository of prompts has no code for the loops to run on. The same
method has been used on private work, which cannot be shown.

**Options.**
1. Quote results from private work. Cannot be checked by a reader.
2. Build a separate sample application for show.
3. Use the code this repository really contains: the hook, its tests and
   the install check.

**Decision.** Option 3. [`worked-example.md`](worked-example.md) records
what each loop found and what changed.

**Amended, 2026-12-16.** The first version of this decision said no
figure from private work would appear anywhere. One now does: the README
and the essay quote a private build with about 700 passing tests. It is
labelled as private each time, and a reader cannot check it. Every other
number in this repository can be reproduced from it.

**Consequences.** The example is small: one hook, not a product. It does
not show several builders on a full-stack feature or a review on a real
pull request. The essay says so in its section 7, "The loops I have not closed".

## ADR-009: Publish findings and what changed, not scores

**Context.** Reviews by agents the author commissioned can be made to say
anything. A score from one is not evidence.

**Options.**
1. Publish the reviewers' ratings.
2. Publish each finding, whether it was reproduced, and what was done.

**Decision.** Option 2.

**Consequences.** A reader can check a finding against the code. Declined
findings are listed with the reason.

## ADR-010: A guard list that cannot be read blocks every edit

**Status.** Accepted, 2026-12-16. It narrows ADR-005.

**Context.** ADR-005 said the hook allows the edit whenever it does not
understand something. Two reviewers showed what that meant in practice. A
guard list saved in the wrong encoding, or one the hook could not open,
guarded nothing and said nothing. A crash did the same, because an exit
code other than 0 or 2 lets the tool call go ahead. The agent could also
edit the list itself. In each case the owner believed a guard was on.

**Options.**
1. Keep failing open everywhere, and print a warning. The warning goes
   where few people look.
2. Fail closed everywhere. A bug in the hook would then stop every
   session, including in projects that never asked for a guard.
3. Fail open when the project has no guard list or the hook's input is
   not understood. Fail closed, with a message that says what to do, when
   the project has a list and the hook cannot read it or cannot check a
   path against it. Always guard the list itself.

4. Option 3, and also set `"onFailure": "block"` on the hook, which the
   hooks documentation describes. Then a hook that cannot start at all
   (no `python3`, a timeout) blocks too. The price is that such a machine
   has every edit blocked in every project, including projects that never
   asked for a guard. Not tried.

**Decision.** Option 3. Option 4 is left open until it has been tried on
a machine without `python3`.

**Consequences.** A project with a broken `.fixtures-guard` cannot edit
anything with the edit tools until the owner fixes or deletes the file.
That is loud on purpose. A project without the file is never blocked. The
owner changes the list by hand, not through the agent.
