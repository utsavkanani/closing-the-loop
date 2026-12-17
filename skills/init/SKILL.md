---
name: init
description: Use once in a project that will follow closed-loop development. Copies the rulebook, the document formats and the check scripts into the project, and sets up the fixture guard. Never overwrites a file that already exists.
---

# Set up a project for closed-loop development

One script does the copying, so the result is the same every time:

    python3 "${CLAUDE_PLUGIN_ROOT}/scripts/init_project.py" <project root>

The path above is already filled in. Use it as written in your command;
it is not available as an environment variable in the shell.

## What goes where

| Template | Copy to | What it is |
|---|---|---|
| `CLAUDE.md` | `CLAUDE.md` | The entry point every agent reads first |
| `GUIDELINES.md` | `docs/GUIDELINES.md` | The rulebook: process, engineering, glossary |
| `DECISIONS.md` | `docs/DECISIONS.md` | Decisions as ADRs |
| `PLAN.md` | `docs/PLAN.md` | Index of documents and threads, time log |
| `01-requirements.md` | `docs/01-requirements.md` | Who needs what, with acceptance checks |
| `02-spec.md` | `docs/02-spec.md` | The behaviour, stated as a hypothesis |
| `03-architecture.md` | `docs/03-architecture.md` | Design, risk register, work breakdown |
| `RELEASE-GATES.md` | `docs/RELEASE-GATES.md` | What must pass before anything is public |
| `spike.md` | `docs/formats/spike.md` | The format of one spike |
| `thread-contract.md` | `docs/formats/thread-contract.md` | What is agreed before builders start |
| `agent-brief.md` | `docs/formats/agent-brief.md` | How to brief a builder or reviewer |
| `specialist-agent.md` | `docs/formats/specialist-agent.md` | How to add one domain expert |
| `scripts/check.sh` | `scripts/check.sh` | One command for every offline check |
| `scripts/check-names.sh` | `scripts/check-names.sh` | Fails if a banned name is in files or history |

## Steps

1. Confirm you are at the root of the user's project. If it is not a git
   repository, say so and ask before going on.
2. Run the script with the project root as its argument. It copies each
   template whose target is missing, creates `.fixtures-guard` with only
   comments in it, and **never overwrites a file that already exists**.
   Do not copy files yourself in its place.
3. Show the owner the script's two lists: what was created and what was
   left alone. If `CLAUDE.md` was left alone, offer to show the template
   beside it so the owner can merge by hand.
4. Do not commit.
5. Tell the owner what to fill in first: the placeholders in `CLAUDE.md`,
   then `docs/01-requirements.md`, then their fixture folder in
   `.fixtures-guard`. The hook refuses to edit that file once it exists,
   so the owner adds the pattern by hand. Point to the `design-loop`
   skill for what comes next.

## What this does not do

It does not install tools, change settings, add a CI workflow or write any
requirement for you. The documents are formats; the content is the
owner's.
