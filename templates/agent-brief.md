# Agent handoff: <builder or reviewer> for T<n>

The lead agent fills this in and sends it as the whole prompt. The agent
knows only what is written here, so be specific.

## Goal
<One or two sentences: what done looks like. For a builder, the tests
that must pass. For a reviewer, the question to answer.>

## Already ruled out
<What has been tried or decided, so the agent does not redo it. Cite ADRs
and spikes.>

## Read first
- `docs/GUIDELINES.md` (Part B and the glossary)
- `docs/threads/t<n>-contract.md`
- <the specific files worth reading, with paths>

## You own
`<folder>/`. You may create and edit files there and nowhere else.

For a reviewer: nothing. You are read-only.

## You must not
- Run any git command that writes (commit, push, tag, reset, checkout).
- Edit any file outside the folder you own.
- Edit a fixture to make a test pass. Fix the code, or stop and report.
- Change the contract, add a dependency or widen scope. Report instead.
- Send anything outside this machine.

## Report
Under <n> words. Start with the result: what passes, what does not, with
the command and its output. Then findings, most important first:

| Finding | Evidence | Status | Severity | Suggested change |
|---|---|---|---|---|
| one sentence | file:line or command result | verified / unverified | high / medium / low | concrete and small |

End with what you did not check.
