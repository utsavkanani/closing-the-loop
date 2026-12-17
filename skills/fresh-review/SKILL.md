---
name: fresh-review
description: Use when a document, a thread of code or a whole repository needs a review that is not anchored on the author's view. Says which reviewer to use, how to brief it without bias, and how to triage what comes back.
---

# Fresh review

## The idea

The author of a piece of work, human or agent, reads what they meant to
write. A fresh reviewer reads what is there. That only works if the
reviewer starts without the author's opinions. Your job as the lead agent
is to protect that: hand over the work, not your conclusions.

## Which reviewer

| Reviewer | Use it on | When |
|----------|-----------|------|
| `closing-the-loop:fresh-reader` | One finished document | Before the owner approves it |
| `closing-the-loop:code-critic` | One thread's code and tests | After integration, before commit |
| `closing-the-loop:reliability-critic` | The same thread | In parallel with `closing-the-loop:code-critic` |
| `closing-the-loop:outside-reader` | The whole repository | Before a release, after a milestone |
| `closing-the-loop:release-gate` | Every file and the history | Before anything is made public |

Run `closing-the-loop:code-critic` and
`closing-the-loop:reliability-critic` together, in parallel. They look at
different things and neither should see the other's report.
Run `closing-the-loop:release-gate` last, after every other review is triaged.

## How to brief a reviewer

Give it:
- the artifact: a path, a list of files or a commit range;
- its purpose: what it is for and who will read or run it;
- where the rules are: `docs/GUIDELINES.md` and `docs/DECISIONS.md`.

Never give it:
- your opinion of the work, or what you think is weak or strong;
- the history of how it was made;
- the findings of another reviewer.

Ask for:
- evidence for every finding: a file and line, a command and its output,
  or a link;
- whether each finding was verified or not;
- what the reviewer did not check;
- what is good enough to leave alone.

## The findings format

Every reviewer reports in one table, most important first:

| Finding | Evidence | Status | Severity | Suggested change |
|---------|----------|--------|----------|------------------|
| One sentence | file:line, command output or link | verified or unverified | high, medium or low | Concrete and small |

After the table: what was not checked, and what is fine as it is.

## How to triage

1. **Read it all.** Do not filter before the owner sees it.
2. **Reproduce.** For each high or medium finding, try to reproduce it
   yourself. Record what you ran and whether it reproduced. An unverified
   finding you cannot reproduce is still shown, marked as such.
3. **Show the owner.** Present every finding in the reviewer's own words.
   Never soften, merge or reword them. Add your reproduction result and a
   recommendation beside each, clearly marked as yours.
4. **Owner decides.** Each finding becomes "fix now" or "decline". Every
   decline gets a written reason, recorded where the work is tracked.
5. **Fix.** For code, write a failing test first. For documents, edit and
   note which finding the change answers.
6. **Re-review if it changed a lot.** A large fix gets a new fresh review,
   with a new reviewer and the same unbiased briefing.

## Signs the review was anchored

- The reviewer repeats your words or your framing back to you.
- Every finding is low severity, or there are no findings at all.
- Nothing is listed as not checked.

If you see these, check what you gave the reviewer, remove your views,
and run it again.
