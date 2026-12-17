# The lifecycle, stage by stage

This page says which stage each loop covers, what closes it, and where
this repository stops and an official tool takes over.

The stage names follow Anthropic's
[AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook),
which is the fuller map. Read that for the whole lifecycle in an
organisation. This repository is narrower: it is what one owner and a few
agents need to keep each stage honest, with the parts that playbook does
not go into (spikes, decisions on record, triage of every finding) spelled
out.

```mermaid
flowchart LR
  subgraph design["Design loop"]
    plan["Plan"] --> des["Design"]
  end
  subgraph inner["Inner loop"]
    build["Build"]
  end
  subgraph thread["Thread loop"]
    test["Test"] --> review["Review"]
  end
  subgraph outer["Outer loop"]
    release["Release"]
  end
  subgraph tools["Left to official tools"]
    maintain["Maintain"]
  end
  des --> build --> test
  review --> release --> maintain
  review -. "a finding changes the design" .-> des
  maintain -. "new intent" .-> plan
```

## The map

| Stage | Loop here | What closes it | In this repository | Left to an official tool |
|---|---|---|---|---|
| Plan | Design | Each requirement has an acceptance check a test or a person can run | `templates/01-requirements.md`, the `design-loop` skill | Capturing intent across an organisation |
| Design | Design | A spike per risky assumption, on real data; a fresh reader of each document; the owner chooses from options | `templates/02-spec.md`, `spike.md`, `03-architecture.md` with a risk register, `DECISIONS.md`; the `fresh-reader` agent | Plan mode, for the plan of one change |
| Build | Inner | A failing test written first; a fixture the agent cannot edit with the edit tools | The fixture guard hook; `templates/agent-brief.md`; the rulebook, Part B | `CLAUDE.md` loading, auto mode, worktrees |
| Test | Thread | One command runs every offline check; the acceptance check runs end to end | `templates/scripts/check.sh`, `thread-contract.md` with a sample worked by hand | Evals in CI |
| Review | Thread | Two reviewers who did not build it; each finding reproduced; the owner triages every one | `code-critic`, `reliability-critic`; the `thread-loop` and `fresh-review` skills | Review on the pull request; code-owner approval |
| Release | Outer | A reader who comes to it cold; a scrub of files and history; every public claim has public evidence | `outside-reader`, `release-gate`; `templates/RELEASE-GATES.md`, `scripts/check-names.sh` | CI/CD, deployment gates |
| Maintain | none | Production signals come back as new intent | Nothing | Monitoring, scheduled scans, on-call |

## What "closed" means at each stage

A stage is not closed because its document exists or its tests are green.
It is closed when two things have happened:

1. **Evidence came back from something independent of the author.** A
   spike's output, a test whose expected result was worked out by hand, a
   reviewer with no stake, a reader with no context.
2. **A person decided.** The owner chose an option, triaged a finding, or
   said stop.

If either is missing, the stage is open, and the plan says so.

## Where the loops hand off

- **Design to thread.** The design loop ends with a work breakdown. Each
  thread starts from a contract that copies its acceptance check from the
  requirements.
- **Thread to design.** A review finding that changes the design does not
  get patched in the code. It goes back as a new ADR.
- **Thread to outer.** When the threads for a phase are done, readers who
  have never seen the work read it from the README down.
- **Outer to design.** The owner's choices are stop, fix or build. "Build"
  starts a new pass through the design loop.

## What this takes from the playbook

Four of its practices are built in here, and credited to it:

| The playbook says | Here |
|---|---|
| "Every stage commits an artifact the next stage can read" | Requirements, spec, design and thread contract are files in `docs/`, and each links to the one before |
| A skill is an advisory control; "a policy that must always hold needs something deterministic behind the skill" | One rule is a hook: the fixture guard. The rest are advice and are reviewed, not enforced |
| Give the agent a way to verify its own work | `scripts/check.sh`, named in `CLAUDE.md` |
| "When Claude makes a mistake twice, the correction goes into `CLAUDE.md`", and "keep it under a page" | The "Mistakes seen twice" section of `templates/CLAUDE.md` |

Its file names map onto the ones here: `intent.md` is closest to
`01-requirements.md`, `spec.md` to `02-spec.md`, and `plan.md` to a
thread contract.

Three things here are, as far as I can find, not in it: a spike on real
data before the design is settled, decisions kept as ADRs with a risk
register, and the owner triaging every review finding, with a written
reason for each one declined. None of the three is new. They are older
than coding agents, and [`reading.md`](reading.md) says where they come
from.

## What this repository does not cover

- **Opening and reviewing pull requests.** Use the review that runs on
  the pull request, and keep a human approval. The two critics here run
  before the pull request, on the thread, and their findings are triaged
  by the owner one by one.
- **Evals.** Tests check code. Evals check the agent's set-up (the
  rulebook, skills and hooks) against real tasks. Nothing here does that.
- **Production.** The playbook's last stage is where it speaks of
  closing the loop: a breach in production becomes new intent. That loop is real and this
  repository does not touch it.
