# 01. Requirements

**Step:** S1 · **Next:** `02-spec.md` · Status is tracked in `PLAN.md`.

## Purpose
Say who the users are, what they need, and how we will know each need is
met. Each requirement has an acceptance check that a test can run.

## Inputs
<Interviews, notes, existing systems, data samples. Link each.>

## Users and what they need
| Id | User | Needs to | So that |
|---|---|---|---|
| U1 | <role> | <task> | <outcome> |

## Requirements
Priority: **MUST** (the release fails without it), **SHOULD** (built if
time allows), **LATER** (described, not built).

| Id | Priority | Requirement | Acceptance check | From |
|---|---|---|---|---|
| R1 | MUST | <one testable behaviour> | <input, action, expected result> | U1 |
| R2 | SHOULD | | | |
| R3 | LATER | | | |

Technical requirements (limits, platforms, time zones, offline tests) go
in the same table with ids TR1, TR2 and so on.

## Non-goals
What this release will not do, so nobody builds it by accident.
- <non-goal>

## Assumptions
Each assumption is **unverified** until a spike or real data checks it.
| Id | Assumption | Status | How it will be checked |
|---|---|---|---|
| A1 | <assumption> | unverified | Spike X1 |

## Decisions
<ADRs this artifact depends on or created.>

## Open questions
<Questions for the owner, each with a recommendation.>
