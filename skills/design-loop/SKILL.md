---
name: design-loop
description: Use when turning a request into a plan of work, before any production code is written. Takes the request through requirements, a spec, spikes on real data, a design with a risk register, owner decisions and a breakdown into threads.
---

# Design loop

## The idea

Every document in this loop is a hypothesis. It is not settled until a
spike, a fresh reviewer or real data has tested it, and the owner has
decided. Your job as the lead agent is to draft, test and present options.
The owner decides. Track each document's status in `docs/PLAN.md`.

## Steps

1. **Requirements.** Write `docs/01-requirements.md`: who it is for, what
   they need, and what is out of scope. Give each requirement an
   acceptance check that a person or a test could run and get a yes or no.
   If you cannot write the check, the requirement is not clear yet. Ask.

2. **Spec.** Write `docs/02-spec.md`. Say at the top that it is a
   hypothesis. Describe behaviour, inputs, outputs and limits, and link
   each part to the requirement it serves.

3. **List the assumptions.** Under the spec, list what it takes for
   granted: data shapes, volumes, library behaviour, platform limits,
   what users will do. Mark each as checked or unchecked, and as risky or
   safe. Risky means that if it is wrong, the design changes.

4. **Spike each risky assumption.** One spike per assumption, using the
   `docs/formats/spike.md` format. Each spike answers one question with
   evidence: a script, its output and a number. Use real data wherever
   you can get it; made-up data confirms what you already believe. Spikes
   are thrown away. Production code never imports from them.

5. **Revise the spec.** Change the spec to match what the spikes found.
   Note which assumption each change came from. An assumption the spike
   disproved is a finding, not a failure.

6. **Design.** Write `docs/03-architecture.md`: the parts, how data flows
   between them, and a risk register. Each risk gets a likelihood, an
   impact, what is known about it, and how it will be watched.

7. **Fresh review.** Dispatch `closing-the-loop:fresh-reader` on each
   document once it is drafted, one document per dispatch. Give it the path and the purpose
   of the document, nothing else. Triage the findings with the owner, as
   the `fresh-review` skill describes.

8. **Owner decisions.** Where there is a real choice, present at least two
   options with their trade-offs and your recommendation. The owner
   chooses. Record each choice as an ADR in `docs/DECISIONS.md`: context,
   options, choice, consequences. A later change of mind is a new ADR,
   never a quiet edit.

9. **Break the work into threads.** In `docs/PLAN.md`, split the build
   into threads. Each thread is one feature, end to end, that can be
   shown working on its own. Start with a walking skeleton. Say which
   threads can run in parallel and which folders each one touches.

## Defaults chosen by reasoning

A threshold, a timeout, a batch size or a limit picked because it seemed
sensible is still a guess. Mark it unverified in the spec. Before it
ships, measure it on real data or under real load, and record the
measurement next to the value. If you cannot measure it, say so in the
risk register.

## When to stop spiking

Stop when every risky assumption is either confirmed by a spike or
written down as an open risk with what is known about it. Also stop when
the next spike would cost more than being wrong would. Say that to the
owner and let them decide. Do not spike safe assumptions, and do not let
a spike grow into the product.

## What you never do in this loop

- Make a design decision yourself. Recommend, then wait.
- Present an unchecked assumption as a fact.
- Start a thread before its design documents are approved.
