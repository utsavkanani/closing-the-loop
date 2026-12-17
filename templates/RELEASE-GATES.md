# Release gates

Nothing becomes public before its gate passes: no push to a public
repository, no package, no post, no shared link. The owner approves each
release after reading the gate reports.

## Gate 1: scrub and provenance
Run before every release.
- The public repository has no imported history. It starts from a fresh
  `git init` with only what is meant to be public.
- `scripts/check-names.sh` passes. Its list covers people, organisations,
  internal hostnames, tokens and private paths, and is kept outside the
  repository.
- A search for secrets and tokens finds nothing in files or history.
- There is no data that is not yours to publish. Every sample is made up,
  or its source and licence allow redistribution.
- Every borrowed idea, snippet or method is credited, with a link.

## Gate 2: claims
Run before every release that changes public text.
- Every claim in public text (README, docs, posts) has public evidence: a
  link, a reproducible command, or a result in the repository.
- Anything without evidence is reworded as opinion ("we think", "in our
  use") or removed.
- Numbers say what they were measured on and when.

## Who runs each gate
| Gate | Run by | Checked by | Report kept in |
|---|---|---|---|
| 1 | The lead agent, with the commands above | A reviewer with no prior context | `<private folder>/release/gate-1-<date>.md` |
| 2 | A reviewer with no prior context, reading the public text cold | The owner | `<private folder>/release/gate-2-<date>.md` |

Reports are kept outside the public repository, because a scrub report may
name what it removed. Each report uses the findings table from
`GUIDELINES.md` and ends with pass or fail. A fail blocks the release
until the findings are fixed and the gate is run again.
