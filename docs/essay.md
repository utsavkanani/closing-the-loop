# Closing the loop, part 1: agents write, engineers decide

## 1. Who decides

The direction of travel in software is the factory. Specs go in, agents
write the code, automated checks pass it, and it merges. In the strongest
form no person writes the code or reads it. One team published its rules
in February 2026: "Code must not be written by humans" and "Code must not
be reviewed by humans". The source is in [`reading.md`](reading.md).

I use specs and coding agents every day, and I am not arguing against
either. I am in the other camp on one point, which is who decides. Agents
can write the code. A person still has to decide whether it is right, and
I do not think that decision can be handed to the same machinery that
wrote it. This essay is my reason, with one small case that anyone can
check.

Start with what agents changed. A coding agent will write a spec, a
design, a module and its tests in less time than it takes me to read one
of them. Several agents will do it in parallel. None of that tells me
whether any of it is right.

The trouble is not that agents are careless. It is that an author, human
or model, reads what it meant to write. Tests written by the author of
the code check the cases the author thought of. A design document that
reads well was produced by something that is very good at reading well.
When the same agent writes the plan, builds it, tests it and reports that
it is done, every one of those steps agrees with the others, and the
agreement means very little.

So the question I care about is not how to get more out of agents. It is
what has to be true before I believe what comes out. My answer is one
sentence, and the rest of this essay is what it costs to act on it:

**A loop is closed only when evidence comes back from something
independent of the author, and a person decides what to do about it.**

## 2. Four loops

I work in four loops. They differ in how long they take and in what does
the measuring. The rule for closing them is the same.

| Loop | Time | What measures the work | Who decides |
|---|---|---|---|
| Design | Hours | A spike on real data for each risky assumption; a fresh reader for each document | The owner chooses from options. Each choice is recorded |
| Inner | Minutes | A failing test written first; a fixture the agent cannot edit | The agent, inside a rule enforced in code |
| Thread | About an hour per feature | An end-to-end test; two reviewers who did not build it | The owner triages every finding |
| Outer | Days | Readers who come to the whole thing cold; a release gate | The owner: stop, fix or build |

I call this closed-loop development. It is spec-driven development with
one change in attitude: every document is a hypothesis until a spike, an
independent reviewer or real data closes it.

Neither the phrase nor the parts are mine, and the neighbours deserve
naming. Anthropic's
[AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)
is the fuller map of the lifecycle, and it uses "closing the loop" for
its last stage, where a breach in production comes back as new intent.
Arize's
[Closing the Loop](https://arize.com/blog/closing-the-loop-coding-agents-telemetry-and-the-path-to-self-improving-software/)
is about agents checking their own work against traces and evals, and
their glossary makes a point I lean on: closed does not mean autonomous.
Fly.io's
[Closing the Loop](https://fly.io/blog/closing-the-loop/) is about giving
an agent an environment where it can run, see and fix. Bitloops'
[evidence-driven development](https://bitloops.com/docs/evidence-driven-development/)
argues that specs state intent and evidence earns trust. GitHub's
[Spec Kit](https://github.com/github/spec-kit) is the reference for
spec-driven development itself. [`reading.md`](reading.md) has the list.

What I am adding is narrow. Most of that work is about the agent closing
its own loop faster: run the tests, read the traces, try again. That
matters, and I use it. But a loop the author closes alone is still the
author agreeing with itself. The two things I insist on are that the
evidence comes from outside the author, and that a person makes the call.

## 3. The design loop: documents are guesses

A spec written in an afternoon contains a dozen assumptions about data,
libraries and limits. Most are right. The design depends on which ones
are not.

So before the design is settled, each risky assumption gets a spike: a
throwaway script that answers one question against the real thing and
keeps its output. Not "does this approach seem sound" but "what does this
tool do when I give it this input". The spike format in this repository
ends with two headings I would not give up: *what it changed* and *what
it did not check*.

Each finished document then goes to a reader with no context: an agent
that has not seen the conversation, given the file and its purpose and
nothing else. It reports what a person acting on the document would trip
over.

And the choices are mine. The agent brings options with trade-offs and a
recommendation. I choose, and the choice is written down as a decision
record with the options I did not take. A later change of mind is a new
record, never a quiet edit.

The plan for this repository went through that loop. A fresh reviewer
read it and said rework: the evidence was circular, because a repository
of prompts has no code for the loops to run on, and the tagline promised
"rules the agent cannot bend", which a prompt cannot promise. Both
findings were right. The fixture guard exists because of them.

## 4. The inner loop: one rule in code

Inside a builder, the loop is test first: write the failing test, work
out the expected result by hand, then write the code.

This loop has one specific way of failing. Under pressure to make a test
pass, an agent edits the expected output instead of the code. The
test goes green and now proves nothing. You can write "never edit a
fixture" in the rulebook, and I do. But a rule in a prompt is advice.

So this is the one rule I moved into code. The plugin has a hook that
runs before every edit. If the file is one the project lists as a
fixture, the edit is refused, and the agent is told to fix the code or
ask the owner. The playbook says the same thing in general form: a skill
is advisory, so a rule that must always hold needs a hook.

## 5. The thread loop: the hole in my own guard

A thread is one feature taken end to end. The contract is agreed first:
the types, one sample input with its expected output worked out by hand,
and which builder owns which folder. Builders then work in parallel
because they cannot collide. When the checks pass, two reviewers who did
not build it read the code at the same time, with different jobs. One
looks at correctness. The other looks at what happens when things go
wrong. Neither is told what I think of the code, and neither sees the
other's report.

I ran that on the fixture guard itself. At the time it had 12 passing
tests. I had also broken it on purpose in several ways to check that the
tests noticed, and they did. I thought it was finished.

Both reviewers opened with the same finding. The agent
could edit the guard list with the very tool the guard watches, delete
the pattern, and then edit the fixture. My own error message mentioned
removing the pattern. The one rule I had put in code could be turned off
by the thing it was there to constrain.

Between them they found fourteen things. A change of letter case got
past the guard on a Mac. A guard list saved in the wrong encoding crashed
the hook, and a crashed hook lets the edit through. Patterns written the
way anyone would write them matched nothing and said nothing.

Then the part that is not delegated. Each finding was checked before
anything was touched. Most were reproduced by running them; one could not
be, because nobody ran it on Windows. I decided each one: nine fixed, one documented,
one partly fixed, three declined with a written reason. Each fix started
with a test that failed. One finding changed the design, so it went back
to the design loop as a new decision record. The full table is in
[`worked-example.md`](worked-example.md).

My tests and my check on the tests could only measure the code against
behaviour I had already imagined. The hole was in what I had not
imagined, and it took a reader with no stake in the answer to walk into
it.

Twelve tests is a small number, so it is fair to ask whether more would
have helped. In my experience they do not change the result. On private
work I cannot show, a build with about 700 passing tests went to outside
reviewers, who still found faults in how it behaved on realistic input.
The tests were never looking there.

## 6. The outer loop: reading it cold

The last loop is the cheapest to skip. When the work feels done, hand the
whole thing to readers who have never seen it and let them follow it from
the first line.

I nearly skipped part of it here. The method says a large fix gets a
fresh review, and my first draft listed that review as "still open". A
reader with ten minutes and no context pointed out the obvious: an essay
that argues against trusting the author's judgment should not be
published on it.

So a third reviewer got the fixed hook, cold, and was told to break it.
It did, three ways. Changing the case of the project folder's own part of
the path skipped the check completely. That was the same bug I had
already "fixed", one folder higher: I had fixed the case I was shown and
not the class it belonged to. A file name stored in a different Unicode
form got through. And one of my fixes had opened a new hole, where an
agent could plant a second, empty guard list and hide the real one.

The same round of readers found that the check script the plugin installs
reported success when it had checked nothing, and that four of my
descriptions of other people's work said more than the sources do. All of
that is fixed, and listed in the worked example.

Two rounds, two sets of holes. I do not know what a third would find.

## 7. The loops I have not closed

The largest gap is the example itself. One hook is not several builders
on a product, and I have not shown a review on a real pull request. The
thread loop as described, with builders in parallel on a feature, is not
demonstrated here.

The reviewers are less independent than the word suggests. They are
agents on the same family of model as the author, working from prompts I
wrote. They had different jobs and no sight of each other, and they found
real holes. But agreement between reviewers who may share a blind spot is
weaker evidence than it looks. A person, or a different model, would be a
better second reader, and I used neither.

Everything ran on one operating system. The guard covers the edit tools
and not the shell, and that will stay true. If the hook cannot start at
all, the edit goes ahead; there is a setting that changes that, with a
cost I have not yet decided to pay.

Nothing here measures the agent's own set-up. When I change the rulebook
or a skill, I have no eval that tells me whether the agents got better or
worse. The playbook describes that loop and I have not built it.

And production. The loop that brings what happens after release back
into the next plan is the one the phrase is usually used for. This
repository stops at the release gate.

Last, scale. Everything here assumes one owner who reads every finding
and makes every call. That is a limit, and it is the reason for a second
part.

## 8. Where the two camps meet

What I have described is one way to work with agents: the owner in the
loop. A person chooses between options, triages each finding and signs
off each release. It is slow by design, and it suits work where a wrong
decision is expensive.

The other way is the software factory: a queue of work, agents that run
without anyone watching, automated gates, and changes merged with no
person approving each one. As I read it, people have not left a factory.
Someone still chooses the specs, the scenarios and the gates. The
decision has moved up a level, from each finding to the rules and a
sample of what comes out. I have not built one, and nothing in this
repository is one.

So the disagreement is narrower than "people or no people". It is about
order. A decision can become a rule only once you know what the rule lets
through, and this essay is about how easy it is to be wrong about that: a
guard with passing tests that the agent could switch off, and a fix that
opened a new hole. Both were found by readers who had not built the
guard, and a person decided what to do about each.

The two camps meet at the gate. A factory is only as good as what it
accepts as "verified". Part 2 will be about what has to be true before
the decisions here can be made once, as policy, and still be trusted.

## 9. If you are starting

- Pick the one rule you most need to hold and put it in code. Then have
  someone else try to get round it.
- Before a design is settled, write down what it assumes and test the
  two assumptions that would hurt most. Keep the output.
- When you ask for a review, hand over the work and its purpose. Keep
  your opinion of it to yourself.
- Reproduce a finding before you act on it. Decide every one. Write down
  why you declined the ones you declined.
- Say what was not checked. It is the most useful line in any report.

The plugin, the templates and the hook are in
[this repository](../README.md). Take the parts you want.
