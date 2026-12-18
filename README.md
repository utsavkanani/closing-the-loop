# closing-the-loop

Closed-loop development with coding agents: a small playbook and a Claude
Code plugin.

The trend in software is the factory: specs in, merged code out, and in
its strongest form no person writes or reviews the code. This repository
is the other approach. Agents write the code and a person decides.

Coding agents make output cheap. That does not make it right. A loop makes
work trustworthy only when two things close it: **evidence from something
independent of the author, and a decision by a person.** This repository is
the way of working I use to get both, packaged so you can install it or
copy the parts you want.

I call it closed-loop development. It is spec-driven development with one
change in attitude: every document is a hypothesis until a spike, an
independent reviewer or real data closes it.

None of the parts are new, and the phrase is not mine.
[`docs/reading.md`](docs/reading.md) lists the work this builds on,
starting with Anthropic's
[AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook),
which is the fuller map of the lifecycle. What this repository adds to
that playbook is small and specific, and old: the steps before the code (spikes, decisions on
record), the step after the review (the owner triages every finding), and
a version you can install.

## What happened when I ran it on itself

The one rule this repository enforces in code is a hook that stops an
agent editing a test fixture. It went through the loops, and the record
is public:

| | |
|---|---|
| Review rounds on the hook | 2, by 3 reviewers who did not build it |
| Findings | 18: 12 fixed, 1 documented, 1 partly fixed, 3 declined with reasons, 1 open |
| Worst finding | The agent could switch the guard off with the tool it guards. Found twice: once in the first version, once in the fix |
| Tests | 11, then 12, 24, and 29 now. Each fix began as a failing test |
| Check on the tests | 31 deliberately broken versions of the hook, all caught |
| Outside readers | 3, reading cold. Four reviewers' reports and 3 probe scripts are in [`docs/reviews/`](docs/reviews/README.md) |
| Decisions on record | 10 ADRs, each with the options not taken |

The same pattern holds at a larger scale: on private work, a build with
about 700 passing tests still had faults that only outside reviewers
found. [`docs/worked-example.md`](docs/worked-example.md) has the full
account.

## The four loops

```mermaid
flowchart TB
  subgraph design["Design loop (hours)"]
    direction LR
    req["Requirements with acceptance checks"] --> spec["Spec, stated as a hypothesis"]
    spec --> spike["Spikes: one question each, on real data"]
    spike -- "evidence changes the spec" --> spec
    spike --> arch["Design, risk register, work breakdown"]
  end
  subgraph thread["Thread loop (about an hour per feature)"]
    direction LR
    contract["Contract agreed first"] --> build["Builders in parallel, one folder each"]
    build --> check["One-command check and end-to-end test"]
    check --> review["Two reviewers with no stake"]
    review --> triage{"Owner triages every finding"}
    triage -- "fix, test first" --> build
  end
  subgraph inner["Inner loop (minutes, inside each builder)"]
    direction LR
    red["Failing test, expected result worked out by hand"] --> green["Code until it passes"]
    green --> red
  end
  subgraph outer["Outer loop (days)"]
    direction LR
    cold["Outside readers, real data, release gate"] --> decide{"Owner: stop, fix or build"}
  end
  arch --> contract
  build -.-> red
  triage -- "done" --> cold
  decide -- "build or fix" --> req
```

| Loop | What measures the work | Who decides |
|---|---|---|
| Design | Spikes on real data; a fresh reader of each document | The owner chooses from options; each choice is an ADR |
| Inner | A failing test written first; a hook that guards fixtures | The agent, inside a rule enforced in code |
| Thread | The end-to-end test; two reviewers who did not build it | The owner triages every finding |
| Outer | Readers who come to it cold; the release gate | The owner: stop, fix or build |

## What is in the box

| Part | What it is |
|---|---|
| `agents/` | Five reviewers, told to change nothing: `fresh-reader`, `code-critic`, `reliability-critic`, `outside-reader`, `release-gate` |
| `skills/` | `init`, `design-loop`, `thread-loop`, `fresh-review`: instructions for the lead agent |
| `hooks/` | One hook. It blocks the edit tools from changing a file you list as a fixture |
| `templates/` | The rulebook, the document formats and two check scripts that `init` copies into your project |
| `docs/` | The essay, a worked example, the lifecycle map, and this repository's own decisions |

## Install

In Claude Code:

```
/plugin marketplace add utsavkanani/closing-the-loop
/plugin install closing-the-loop@closing-the-loop
```

Or from a terminal:

```sh
claude plugin marketplace add utsavkanani/closing-the-loop
claude plugin install closing-the-loop@closing-the-loop --scope project
```

Then, in your project, run `/closing-the-loop:init`. It copies the
templates and never overwrites a file that already exists.

You do not need the plugin to use the ideas. Everything in `agents/` and
`templates/` is plain Markdown you can copy, plus two shell scripts.

## Use

| When | Run |
|---|---|
| Starting something new, before any code | `/closing-the-loop:design-loop` |
| Building one feature from an agreed design | `/closing-the-loop:thread-loop` |
| You want a review that is not anchored on your own view | `/closing-the-loop:fresh-review` |

The reviewers are installed as `closing-the-loop:code-critic` and so on.
The skills dispatch them for you.

## The fixture guard

A test that fails against a fixture is evidence. An agent that edits the
fixture until the test passes has destroyed it. List your fixtures in
`.fixtures-guard` at the project root, one pattern per line:

```
tests/fixtures/          # a folder, at any depth
tests/golden/*.json      # * matches any run of characters, / included
data/case-?.csv          # ? is one character, [abc] is one of a set
```

The hook then refuses an edit to any listed file that already exists, and
tells the agent to fix the code or ask you. Creating a new fixture is
allowed. You can list test files the same way while a bug is being fixed,
so the fix cannot be to change the test.

Four things to know:

- **The list is guarded too.** Once `.fixtures-guard` exists, the edit
  tools cannot change it. You edit it by hand.
- **A list it cannot read blocks every edit**, with a message saying why.
  A broken guard must not look like a working one. Save the file as UTF-8.
- **It guards the edit tools only.** A shell command can still change a
  file. It is one check among several, which is why the reviewers also
  ask whether a fixture was changed.
- **A file is recognised however its path is spelled:** through a link,
  with the case changed on a disk that ignores case, or in a different
  Unicode form.

It needs `python3` on the path. On Windows that is often missing or named
`python`; I have not run the hook there, and if the command is not found
the guard is off without a word.

The first version of this hook had a hole: the agent could edit the list
itself. Two reviewers found it, and my tests had not. A third reviewer
then broke the fix. [`docs/worked-example.md`](docs/worked-example.md)
has the account, and what is still open.

## What this is not

- Not a large agent collection. There are five agents, on purpose.
- Not a replacement for the official tools. Pull requests, automated
  review on them and CI are handed to those tools;
  [`docs/lifecycle.md`](docs/lifecycle.md) says which, stage by stage.
- Not a software factory. A person decides at every step here. The essay
  says how the two approaches differ; that is the subject of part 2.
- Not finished. The loops I have not closed are named in the essay.

## Read more

- [`docs/essay.md`](docs/essay.md): the reasoning (part 1).
- [`docs/worked-example.md`](docs/worked-example.md): the four loops run
  on this repository's own hook, with what each one found.
- [`docs/lifecycle.md`](docs/lifecycle.md): each stage, which loop covers
  it and what closes it.
- [`docs/DECISIONS.md`](docs/DECISIONS.md): the choices made in building
  this, with the options considered.
- [`docs/reading.md`](docs/reading.md): the work this builds on.

## Develop

```sh
python3 -m unittest discover -s hooks   # the hook's tests
python3 -m unittest discover -s scripts # the template copier's tests
python3 hooks/mutation_check.py         # do the tests notice a broken hook?
python3 hooks/timing_check.py           # what one hook call costs
claude plugin validate .                # the manifests
```

MIT licence.
