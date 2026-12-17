# Guidelines and guardrails

One rulebook for everyone on <project name>: the owner, any contributor and
every AI agent. Reviews check work against it. Part A (process) applies
from day one. Part B (engineering) applies from the first line of
production code.

## Part A: process

### Priorities
In this order, and they override everything else:
1. <The core behaviour works where a user will meet it.>
2. Depth and judgment over breadth. One thing done well beats many done
   thinly.
3. Clarity of the product, the reasoning and the code.
4. Code quality: tested, readable, easy to change.
5. Anything extra.

### Time budget and cut list
- `PLAN.md` holds an estimate for each step and the time actually spent.
  Time is logged when a step closes, not reconstructed later.
- Each phase has a cut list: what goes first if time runs short. Cutting
  from the list needs no new decision. Anything else does.
- Process serves the build. If a step costs more than the risk it removes,
  say so and propose a lighter one.

### Vocabulary
Terms in the glossary mean the same thing in docs, code, interfaces and
logs. A new term goes into the glossary before it is used.

### Decisions
- The owner makes design decisions. Options come with trade-offs and a
  recommendation.
- Each decision is an ADR in `DECISIONS.md`: context, options, decision,
  consequences.
- Later artifacts cite the ADRs they depend on. A design change means a new
  or updated ADR, never a silent edit.

### Evidence and the word "unverified"
- Every document is a hypothesis until a spike, an independent reviewer or
  real data closes it.
- A claim about a library, platform or data source (a limit, a behaviour, a
  price) carries a link or a result from `explore/`.
- Anything not checked is marked **unverified**. The mark comes off only
  when the evidence is written down next to the claim.

### Artifacts
- Numbered artifacts share one shape: purpose, inputs, content, decisions,
  open questions, and links to the artifacts before and after.
- `PLAN.md` is the index. Status values: not started, in progress, in
  review, approved.
- An artifact is approved when it has been reviewed, its findings are
  triaged and the owner has signed it off. Requirements, spec and
  architecture always get an independent review.

### Scope
- Work is split into stages, steps and phases (see the glossary).
- Steps may overlap while drafting, but are approved in order.
- A later phase starts only when the earlier one passes its exit check.
- Scope changes are the owner's call, made at phase boundaries.

### Bias for action
- When a spike shows a small fix for a known risk works, build it now.
- Deferring needs a stated reason, written where the item is listed: it
  ranks below open work, it puts the core at risk, or it costs more than
  the risk it removes.
- A risk that stays open is written down with what is known about it.

### Commits
- One commit per approved artifact, or per thread or story once code
  exists. Docs change in the same commit as the code they describe.
- Checks pass before every commit.
- Never committed: secrets, `.env` files, data that is not yours to
  publish, raw AI logs, or any name on the banned list. This covers commit
  messages and author details. `scripts/check-names.sh` checks both.

### Throwaway work
Spikes live in `explore/`, one question per script, output in
`explore/evidence/`. Production code never imports from there. Values
verified there may be reused as test data.

### Writing
Write plainly, in short sentences, the way a person would. No em dashes.
No marketing words. Sentence case headings. Say what was not checked.

### Release gates
Nothing becomes public before its gate passes. Gate 1 covers scrub and
provenance; gate 2 covers claims. The gates, who runs them and where the
reports go are in `RELEASE-GATES.md`.

### Guardrails for AI agents
1. Read this file, the glossary and the relevant ADRs before starting.
2. Stay in your role. Reviewers are read-only: they propose, they do not
   decide or edit.
3. Give options with trade-offs where a choice exists.
4. Cite a file and line, a command result or a link for every claim. Say
   what you did not check.
5. Never present unverified output as verified. Re-read a file before
   reporting on it.
6. Do not add a dependency, change a public interface or widen scope
   without an ADR. `explore/` is exempt.
7. Never edit a fixture to make a test pass. Fix the code, or stop and ask.
8. No git writes and no edits outside the folder you were given.
9. Anything that leaves this machine (push, publish, post, message) needs
   the owner's decision.
10. Report findings in one table, most important first:

    | Field | Content |
    |-------|---------|
    | Finding | one sentence |
    | Evidence | file:line, link or command result |
    | Status | verified / unverified |
    | Severity | high / medium / low |
    | Suggested change | concrete and small |

    For a risk review, the last field is "Design implication" (what the
    design must account for, not a solution), and Severity becomes
    Likelihood and Impact (high / medium / low each).
11. Keep reports short. The owner reads every one.

## Part B: engineering

### Structure
- Logic is separate from I/O. The core is pure functions over plain
  values. Storage, the network, the clock and any model call sit behind
  small interfaces.
- One responsibility per module. Entry points validate, call the core and
  shape the response. They hold no logic.
- Each domain type and limit is declared once. Validation, interfaces and
  docs derive from it.
- No module-level mutable state. Configuration lives in one place.

### Data
- Timestamps are UTC end to end. Convert for display only.
- Input is validated at the edge, with one schema per payload.
- Nothing is dropped silently. Every input ends as accepted or rejected,
  and rejections are counted with a reason.
- Every derived result carries the ids of the inputs behind it, so a
  reader can check it.

### Reliability
- Same input, same output. Tests and demos are deterministic.
- Sizes and counts are bounded in configuration.
- Every external call has a timeout and a stated fallback.
- Degradation is designed: say what happens when input is late,
  duplicated, out of order or malformed.

### Debuggability
- Errors say what failed, on which input, and what to do next. No error is
  swallowed.
- Errors at a public interface use one shape with a stable code.
- Logs are structured once there is more than one process.

### Testing
- Test first: write a failing test, run it, then write the code.
- Every acceptance check in the requirements has a test.
- The default test run needs no network.
- Fixtures are small, committed, checked by hand once, and produced or
  validated by a committed script.
- Fakes replace interfaces. Your own code is not mocked.
- Tests also run in a second time zone, to catch local-time bugs.

### Review
- After every thread, two independent reviewers read its code and tests.
- Findings are fixed, or deferred with a reason, before the next thread.

### Hygiene
- Strict type checking where the language has it. Lint and format pass
  before a commit.
- Comments say why, not what.
- A dependency needs an ADR. The lockfile is committed.

### Security
- No secrets in code or in anything shipped to a client.
- Least privilege for every credential the system uses.

### Documentation
- Each audience has its document: users, contributors, the owner.
- A change in behaviour updates its document in the same commit.

## Glossary
Process terms only. Add domain terms in a second table as they are agreed.

| Term | Meaning |
|------|---------|
| Stage | A group of artifacts: foundation, design, build, release |
| Step | One artifact or story within a stage, tracked in `PLAN.md` |
| Phase | A delivery increment of the product, with an exit check |
| Story | One user-visible slice of behaviour, built test-first |
| Thread | One feature taken end to end, from contract to review |
| Cut list | What is dropped first if a phase runs over its budget |
| Fixture | A committed sample input used by tests |
| Evidence | A result, link or input id that backs a claim |
| Spike | A throwaway script in `explore/` that answers one question |
| Owner | The person who decides and approves |
