# Decisions

Decisions are recorded as ADRs, newest last. An accepted ADR is settled.
A change means a new ADR that supersedes the old one, never a silent edit.
Rules: `GUIDELINES.md`.

## Format

```
### ADR-NNN: Title
- **Status:** proposed / accepted / superseded by ADR-NNN
- **Date:** YYYY-MM-DD
- **Context:** what forces the decision, and what evidence exists
- **Options:** each with its trade-offs; mark unchecked claims unverified
- **Decision:** what was chosen, by whom, and why
- **Consequences:** what this makes easier, harder, or leaves open
```

## Decisions

### ADR-001: Where uploaded files are stored (example, delete me)
- **Status:** accepted
- **Date:** YYYY-MM-DD
- **Context:** Users upload files of up to 20 MB. The app runs on more than
  one server, so a file saved on one server's disk is not visible to the
  others. Spike S2 (`explore/evidence/s2-uploads.md`) measured upload
  sizes in a sample of real files: 95% are under 2 MB.
- **Options:**
  1. Database column: one store to back up and one transaction for the file
     and its record. Large rows slow backups and queries; 20 MB rows are
     **unverified** with our database settings.
  2. Object storage, with the key kept in the database: built for large
     files and cheap to keep. Adds a second system, and the record and the
     file can drift apart if a write fails halfway.
- **Decision:** Option 2 (the owner). It handles the size limit without
  tuning the database. The record is written after the upload succeeds,
  and a nightly job lists objects with no record.
- **Consequences:** One more credential and one more dependency (allowed by
  this ADR). Tests use a fake store behind the storage interface. Orphaned
  files are possible between nightly runs; that is accepted.
