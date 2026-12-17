# Thread T<n> contract: <feature>

Agreed by the lead agent and the owner before any builder starts. If a
builder finds the contract wrong, they stop and report. They do not
change it alone.

**Requirements:** R<n> · **Risks answered:** K<n> · **Date:** YYYY-MM-DD

## Done when
<The acceptance check, copied from `01-requirements.md`, in one or two
sentences a test can run.>

## Types
```
<The types or schemas this thread adds or changes, in the project's
language. Declared once, in `<file>`; the other side is generated.>
```

## Sample, worked by hand
Input (committed as `<fixtures path>/t<n>-sample.<ext>`):
```
<a small, real-looking input>
```

Expected output, worked out by hand before any code:
```
<the exact output>
```

Why this is the right output, step by step:
1. <rule from the spec applied to the input>
2. <next rule>

## Who owns what
| Builder | Owns folder | Builds | Must not touch |
|---|---|---|---|
| B1 | `<folder>/` | <part>, test first | everything else |
| B2 | `<folder>/` | <part>, test first | everything else |
| B3 | `<folder>/` | the end-to-end test for the acceptance check | everything else |

No two builders write the same file. Shared files (types, fixtures) are
written by the lead agent before the builders start.

## Out of scope
- <what this thread does not do, and which thread or phase does>
