# 03. Architecture

**Step:** S3 · **Previous:** `02-spec.md` · **Next:** threads ·
Status is tracked in `PLAN.md`.

## Purpose
Show how the parts fit, how the system fails, which risks the design
answers, and how the work splits into threads.

## Inputs
`01-requirements.md`, `02-spec.md`, spikes <X1, X2>, ADR-<n>.

## 1. Components
| Component | Does | Owns folder | Depends on |
|---|---|---|---|
| <name> | <one responsibility> | `<folder>/` | <other components> |

## 2. Data flow
<Where input enters, each step it passes through, where output leaves. A
short numbered list or a small diagram. Name where input is validated.>

## 3. Contracts between parts
| Between | Shape | Declared in | Errors |
|---|---|---|---|
| <A> to <B> | <type or schema> | `<file>` | <codes> |

Each type is declared once and the others are generated from it.

## 4. How it degrades
| When | The system | The user sees |
|---|---|---|
| Input is malformed | <rejects it with a reason> | <message> |
| A dependency is slow or down | <timeout, fallback> | <message> |
| Input is late, duplicated or out of order | <behaviour> | <message> |

## 5. Risk register
Each entry states a design implication (what the design must account
for), not a solution. **L** = likelihood, **I** = impact (H / M / L).

| Priority | Meaning |
|---|---|
| **P1** | Could produce wrong or lost data, or make the core untestable. The design answers it before code is written |
| **P2** | Hurts trust, operation or setup. Answered in the design, built in the core or hardening phase |
| **P3** | Low exposure, largely settled by evidence, or only relevant later. Written down and revisited |

| Id | P | Risk | Evidence | Status | L | I | Design implication | Owner |
|---|---|---|---|---|---|---|---|---|
| K1 | P1 | <what could go wrong> | <spike, link or "none yet"> | verified / unverified / closed | M | H | <what the design must account for> | <thread or person> |

## 6. Work breakdown
Each thread delivers one feature end to end. The contract comes first
(`thread-contract.md`), then builders work in parallel, one folder each.

| Step | Who | Runs |
|---|---|---|
| 1. Contract: types, a sample worked by hand, the acceptance check | Lead agent with the owner | Serial |
| 2. Build, test first | One builder per folder | Parallel |
| 3. Integrate and run all checks | Lead agent | Serial |
| 4. Review | Two independent reviewers, read-only | Parallel |
| 5. Triage, fix, commit, log time | Lead agent with the owner | Serial |

| Thread | Feature, done when | Requirements | Risks answered |
|---|---|---|---|
| T0 | Walking skeleton: input in, output out, end to end | R1 | K1 |
| T1 | <feature> | R2 | |

## Decisions
<ADRs made or used here.>

## Open questions
<Each with a recommendation for the owner.>
