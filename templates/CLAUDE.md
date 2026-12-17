# Project rules for Claude

<Project name> is <one sentence: what it does and for whom>. Replace every
part in angle brackets, then delete this line.

## Who decides
The owner sets direction, makes design decisions and approves every
artifact. Agents advise, build and review; they do not decide. An ADR marked
"accepted" is settled. Anything marked "proposed" is open and is the
owner's call.

## Where we are
See the **Current step** and **Next action** lines at the top of
`docs/PLAN.md`.

## Read first
- `docs/GUIDELINES.md`: the rules for everyone, agents included. In build
  sessions, Part B and the glossary matter most.
- `docs/PLAN.md`: artifacts and threads, their status and time spent.
- `docs/DECISIONS.md`: ADRs. Accepted ones are settled.
- `docs/02-spec.md`: the behaviour, with worked examples.

## Stack
<Language and framework> in `<folder>/`. <Second part, if any> in
`<folder>/`. Runs on <host or runtime>. (ADR-<n>)

## Commands
Everything offline, from the repo root: `scripts/check.sh`
- Tests: `<command>`
- Lint and format: `<command>`
- Types: `<command>`
- Run locally: `<command>`
- Name check before a push: `scripts/check-names.sh`

## Workflow
1. Work one step at a time, in the order in `docs/PLAN.md`.
2. For each artifact: give options with trade-offs and a recommendation,
   draft from the owner's decisions, get an independent review where the
   guidelines ask for one, then the owner approves.
3. For each thread: agree the contract first (`thread-contract.md`). Then
   builders work in parallel, test first, one folder each. Then run the
   checks, two independent reviewers read the result, and the owner
   triages the findings.
4. Record decisions as ADRs in `docs/DECISIONS.md`.
5. Log time in `docs/PLAN.md` when a step closes.

## Rules
- Test first. Never edit a fixture to make a test pass. Fix the code or
  ask.
- Ask before adding a dependency. It needs an ADR.
- No secrets in code. No names from the banned list in code, docs or
  commits.
- Spikes live in `explore/` and are never imported by production code.
- Anything not checked is marked **unverified**.
- No git writes (commit, push, tag) unless the owner asks.
- Prefer small, clear, tested code over breadth. Propose a cut before
  running over the time budget.

## Mistakes seen twice
When an agent makes the same mistake a second time, the correction goes
here as one line, with the date. Keep this file under a page; move
anything longer into `docs/GUIDELINES.md`.
- <YYYY-MM-DD: what went wrong, and the rule that prevents it>

## Definition of done for a thread
- `scripts/check.sh` passes: tests, lint, format, types.
- The thread's acceptance check passes end to end, where it runs for real.
- Review findings are triaged by the owner: fixed, or deferred with a
  reason.
- Docs are updated if behaviour changed, in the same commit.
- Time is logged in `docs/PLAN.md`.
