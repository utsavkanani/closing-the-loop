# Reading

The work this repository builds on or sits beside. Each entry says what
the source claims and how this repository differs. All were read in
December 2026.

## The map of the whole lifecycle

**[The AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)**,
Louis Claxton, Anthropic, August 2026. Six stages (plan, design, build,
test, deploy, maintain). "Every stage commits an artifact the next stage
can read", and "humans remain accountable for every decision that
requires judgment". In its last stage, Maintain, the loop closes when
what happens in production is diagnosed and written back as new intent.
*Here:* the stage names in [`lifecycle.md`](lifecycle.md) follow it, and
four of its practices are built in and credited there. This repository
is narrower. It adds spikes before the design, decisions on record, and
the owner's triage of every finding, and it does not cover evals or
production at all.

## Others who use the phrase

**[Closing the Loop: Coding Agents, Telemetry, and the Path to Self-Improving Software](https://arize.com/blog/closing-the-loop-coding-agents-telemetry-and-the-path-to-self-improving-software/)**,
Mikyo King, Arize, February 2026. Agents need traces and evals from the
running system to check their own work; the human's job moves to
auditing how the agent verifies itself.
*Here:* the same instinct about evidence, applied earlier, to documents
and reviews, with the evidence coming from outside the author.

**[What are closed-loop agents?](https://arize.com/glossary/closed-loop-agents/)**,
Arize glossary. "A loop is closed when production outcomes actually
reach the thing that determines future behavior": observe, measure,
decide, change and deploy. It says that "closed does not mean
autonomous", and that a person approving a pull request is part of a
closed loop, as long as the finding reliably reaches them and a change
reliably follows.
*Here:* the closest definition to the one used in this repository.

**[Closing the Loop: The Missing Ingredient in Agentic Development](https://fly.io/blog/closing-the-loop/)**,
Fly.io. Give the agent an isolated machine where it can run, test,
observe and roll back without asking, so that write, run, see and fix
is one tight loop.
*Here:* that is the inner loop, done by the agent alone. The other three
loops here are about who else looks.

**[ClosedLoop.AI Claude plugins](https://github.com/closedloop-ai/claude-plugins)**.
"Open-source Claude Code plugins for multi-agent software delivery."
"Closed loop" there is the company's name, and the README describes
"artifact-bound phased workflow gates that loop until correct".
*Here:* a much smaller thing, and the loop is closed by a person's
decision, not by a gate passing.

**[devloop](https://github.com/compforge/devloop)**. A plugin that puts
an agent's work through a controlled pull request lifecycle, with hard
blocks on risky git actions. Merging stays a human decision.
*Here:* nothing for pull requests; see [`lifecycle.md`](lifecycle.md).

## Loop engineering

**[Loop Engineering](https://addyosmani.com/blog/loop-engineering/)**,
Addy Osmani, June 2026, and
**[What is loop engineering?](https://www.ibm.com/think/topics/loop-engineering)**,
IBM, July 2026. Osmani: "Loop engineering is replacing yourself as the
person who prompts the agent. You design the system that does it
instead." IBM's definition ends "with minimal human intervention".
*Here:* the opposite emphasis. The loops in this repository are designed
around the two places a person stays in: choosing between options, and
deciding what to do about each finding.

## Spec-driven development and what comes after

**[Spec Kit](https://github.com/github/spec-kit)**, in GitHub's
organisation. The reference toolkit for spec-driven development. Its
basic flow is constitution, specify, plan, tasks, implement, then
converge, which compares what was built with the documents and repeats.
*Here:* much the same order of documents. The difference is the status of the
spec: a hypothesis until something outside the author has tested it.

**[Evidence-driven development](https://bitloops.com/docs/evidence-driven-development/)**,
Bitloops. Specs state intent, evidence earns trust, and any change
removes confidence until it is evaluated again.
*Here:* agreement on the principle. This repository is one person's
working set-up for it, not a method with a product behind it.

## The software factory

**[Software Factories And The Agentic Moment](https://factory.strongdm.ai/)**,
Justin McCarthy, StrongDM, 6 February 2026. The clearest statement of the
other approach. Two of its rules: "Code must not be written by humans"
and "Code must not be reviewed by humans". It describes "non-interactive
development where specs + scenarios drive agents that write code, run
harnesses, and converge without human review."
*Here:* the opposite choice on review. A person reads the findings and
decides each one. I have not built a factory, and
[the essay](essay.md) says where I think the two camps meet.

**[How StrongDM's AI team build serious software without even looking at the code](https://simonwillison.net/2026/Feb/7/software-factory/)**,
Simon Willison, 7 February 2026. A report on that factory, with the
question I would ask too: "How could that possibly be a sensible strategy
when we all know how prone LLMs are to making inhuman mistakes?"
*Here:* one small, checkable case of that question. A guard with passing
tests that the agent could switch off.

## Where the older parts come from

**[Create a spike solution](http://www.extremeprogramming.org/rules/spike.html)**,
Extreme Programming. "A spike solution is a very simple program to
explore potential solutions", built to answer one question and then
thrown away.
*Here:* the spikes in the design loop, unchanged.

**[Documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)**,
Michael Nygard, 2011. The decision record: context, decision,
consequences, kept with the code.
*Here:* the format of `DECISIONS.md`, with the options not taken added.

**[Mutation testing](https://en.wikipedia.org/wiki/Mutation_testing)**.
Break the program on purpose and see whether the tests notice. The idea
dates from the 1970s.
*Here:* `hooks/mutation_check.py` is a hand-written version of it for one
file.

## The tool this runs on

**[Hooks reference](https://code.claude.com/docs/en/hooks)**, Claude
Code documentation. A hook that exits with code 2 before a tool call
blocks the call. On most events, when a hook fails in some other way or
times out, the action is still carried out, unless the hook sets
`"onFailure": "block"`.
*Here:* the second sentence is why the fixture guard blocks, with a
message, when it cannot read its own list. Whether to set `onFailure` as
well is an open option in [ADR-010](DECISIONS.md).
