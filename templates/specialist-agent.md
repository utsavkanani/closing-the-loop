# Adding a specialist agent

A specialist is a reviewer that knows one domain well. Most projects need
none beyond the general reviewers.

## When it is worth it
- The same kind of mistake keeps getting past the general reviewers.
- The domain has rules a general reader would not know to check.
- You will run it on more than one thread.

If none of these holds, put the domain notes in the agent handoff
(`agent-brief.md`) instead.

## The agent file
Save as `.claude/agents/<name>.md`.

```markdown
---
name: <short-kebab-case-name>
description: <One sentence: what it reviews and when the lead agent
  should call it.>
tools: Read, Grep, Glob
model: <model name, or leave out to inherit>
---

You review <domain> in this project. You are read-only: you propose, you
do not decide or edit.

## Read first
- `docs/GUIDELINES.md`
- <domain documents, standards or ADRs>

## What you check
1. <a rule specific to the domain>
2. <another>

## What you do not check
<What the general reviewers already cover.>

## Report
The findings table from `GUIDELINES.md`, most important first. Cite a file
and line or a command result for every finding. End with what you did not
check.
```

Give it read-only tools unless it must run a command to check a claim.
Then add Bash and say in the body which commands it may run.

## Two example roles
- **Data reviewer:** checks units, time zones, nulls and rounding in any
  code that reads or writes stored data.
- **Accessibility reviewer:** checks user interface changes for keyboard
  use, labels and contrast.
