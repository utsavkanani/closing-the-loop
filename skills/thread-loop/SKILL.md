---
name: thread-loop
description: Use when building one feature end to end from an approved design. Covers the thread contract, parallel builders with one folder each, the one-command check, two independent reviewers, owner triage of every finding and test-first fixes.
---

# Thread loop

## The idea

A thread is one feature taken all the way through: core logic, interface,
tests, and working where it will run. Builders work in parallel because
the contract is fixed first and each owns separate folders, so two of
them never write the same file. You, the lead agent, integrate. Two
reviewers check the result. The owner triages every finding.

## Steps

1. **Contract, with the owner.** Write the thread contract using
   `docs/formats/thread-contract.md`. It holds:
   - the types that cross between parts;
   - one sample input with the expected result worked out by hand, not by
     running code;
   - the acceptance check, taken from `docs/01-requirements.md`;
   - folder ownership: which builder owns which folder.
   The owner approves the contract before any builder starts.

2. **Dispatch builders in parallel.** One builder per folder. Each works
   test first: write a failing test, run it, then write the code. No
   builder has git write access. None edits outside its folder.

3. **Integrate.** Bring the work together and run the one-command check
   (tests, lint, type check, and the end-to-end test for the acceptance
   check). Fix what breaks. A fixture is never edited to make a test pass;
   fix the code, or stop and ask the owner.

4. **Review in parallel.** Dispatch `closing-the-loop:code-critic` and
   `closing-the-loop:reliability-critic` at the same time, on the thread's
   commit range. Give them the code, the contract and the paths. Do not
   give them your view of the code or what you think the weak spots are.

5. **Reproduce.** For each high or medium finding, reproduce it yourself
   before you touch the code. Note whether it reproduced.

6. **Owner triage.** Show the owner every finding in the reviewers' own
   words, with your reproduction result. The owner puts each one in
   "fix now" or "decline", and every decline gets a written reason.

7. **Fix test first.** For each fix, write a test that fails because of
   the finding, then fix the code, then run the full check again.

8. **Close.** Commit, update `docs/PLAN.md`, and record the time the
   thread took against its estimate.

## Briefing a builder

Give each builder, in the `docs/formats/agent-brief.md` format:
- the goal in one or two sentences, and the thread contract;
- the folder it owns, and that it may not write anywhere else;
- the guidelines and ADRs that apply;
- the command that proves it is done;
- what it must not do: add a dependency, change a shared type, edit a
  fixture, or run git commands that write.
Ask it to report what it built, the test output, and anything it was
unsure of.

## What you never delegate

- Decisions. A builder that finds the contract is wrong stops and reports.
  You take it to the owner.
- Triage. Reviewers find; the owner decides what is fixed.
- Integration and the final check. You run them yourself and read the
  output.

## When it goes wrong

If two builders need the same file, the contract was wrong. Stop, fix the
contract with the owner, and redispatch. If the work cannot be split by
folder at all, give each builder its own git worktree instead, and
integrate by merging. If a reviewer finding changes the
design, it goes back to the design loop as a new ADR.
