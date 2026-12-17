# Plan

**Current step:** <one line: what is in progress>
**Next action (<who>):** <one line: the very next thing to do>

An artifact is **approved** once it has been reviewed, its findings are
triaged and the owner has signed it off. Status values: not started, in
progress, in review, approved. Time is logged in minutes when a step
closes. Rules: `GUIDELINES.md`.

## Artifacts
| Step | Artifact | Status | Estimate | Spent | Notes |
|---|---|---|---|---|---|
| S1 | `01-requirements.md` | approved | 60 | 75 | Example row; review findings fixed |
| S2 | `02-spec.md` | not started | | | |
| S3 | `03-architecture.md` | not started | | | |

## Spikes
| Id | Question | Status | Evidence |
|---|---|---|---|
| X1 | <one question> | not started | `explore/evidence/x1-<name>.md` |

## Threads
| Thread | Feature, done when | Status | Estimate | Spent | Review |
|---|---|---|---|---|---|
| T1 | <feature>: its acceptance check passes end to end | not started | | | |

## Time log
| Date | What | Minutes | Running total |
|---|---|---|---|
| YYYY-MM-DD | S1 requirements: draft, review, fixes | 75 | 75 |

## Before release
- [ ] `scripts/check.sh` passes on a clean checkout.
- [ ] `scripts/check-names.sh` passes on files and history.
- [ ] Every open risk in `03-architecture.md` has a status and an owner.
- [ ] Docs match behaviour; nothing marked unverified is stated as fact.
- [ ] Outside readers have read the whole thing cold; findings triaged.
- [ ] Gate 1 and gate 2 in `RELEASE-GATES.md` have passed, with reports.
- [ ] The owner has approved the release.
