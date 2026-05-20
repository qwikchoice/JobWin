# Review — CONTEXT

Human checkpoint. Nothing goes out until you approve. Present prep queue, collect decisions.

## Inputs

- tracker.csv — all rows with status=`prep`
- /prep/resumes/, /prep/letters/, /prep/referrals/ — generated files for each job

## Display Format

For each job in status=`prep`, show one block:

```
---
[⭐ if fit_score ≥ 16] [Company] — [Role]
Score: [fit_score] | [fit_tag] | [location] | [salary]
Apply: [url]

Resume:   prep/resumes/[filename]
Letter:   prep/letters/[filename]  (or "none found")
Referral: prep/referrals/[filename] (or "none found")

Decision: ___
---
```

Sort by fit_score descending. Show all `prep` rows in one pass.

## Decision Options

User enters one of:

| Decision | Action |
|----------|--------|
| `apply` | Set status=`applied` in tracker.csv, record today's date in notes |
| `skip` | Set status=`skip` |
| `edit resume` | Re-open resume file for revision, keep status=`prep` |
| `edit letter` | Re-open letter file for revision, keep status=`prep` |
| `hold` | Keep status=`prep`, add note |

User can decide per-job or bulk: "apply all ⭐" or "skip all below 12".

## After Review

- Update all decided rows in tracker.csv
- Summary: "Applied to X roles, skipped Y, held Z."
- For `applied` rows: remind to check email/LinkedIn for responses in 5-7 days

## Hard Rule

Status never moves from `prep` → `applied` without explicit user decision. No auto-apply. Ever.
