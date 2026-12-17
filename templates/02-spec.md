# 02. Spec

This spec is a hypothesis. Spikes <X1, X2> will test it against real data;
until then, anything they cover is **unverified**.

**Step:** S2 · **Previous:** `01-requirements.md` · **Next:**
`03-architecture.md` · Status is tracked in `PLAN.md`.

## Purpose
Describe the behaviour in enough detail that two people would write the
same tests from it.

## Inputs
| Field | Type | Required | Rules | Example |
|---|---|---|---|---|
| <name> | <type> | yes | <range, format, unit> | <value> |

## Outputs
| Field | Type | Meaning | Example |
|---|---|---|---|
| <name> | <type> | <meaning> | <value> |

## Rules
Number each rule so tests and reviews can cite it.
1. <rule> (R1)
2. <rule> (R1)

## Errors
| Code | When | What the caller sees | What they should do |
|---|---|---|---|
| <code> | <condition> | <message> | <next step> |

Nothing is dropped silently: every input ends as accepted or rejected, and
each rejection carries a code and a reason.

## Limits
| Limit | Value | Why | What happens past it |
|---|---|---|---|
| <max size or count> | <value> | <reason or spike> | <behaviour> |

## Worked examples
Expected results are worked out by hand before any code exists. These
become fixtures and tests.

| Example | Input | Expected output | Rule |
|---|---|---|---|
| E1 normal case | <input> | <output> | 1 |
| E2 boundary | <input exactly at a limit> | <output> | 2 |
| E3 bad input | <input> | error `<code>` | Errors |

## Decisions
<ADRs this spec depends on.>

## Open questions
<Questions the spikes or the owner must answer.>
