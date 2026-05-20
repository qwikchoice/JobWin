# Search — CONTEXT

Discover new job postings across all boards. Dedup against tracker.csv. Append new rows only.

## Target Role Types

Update these to match your target roles in profile.md:

- [ROLE TYPE 1 — e.g., Technical Program Manager (TPM), Sr. TPM, Principal TPM]
- [ROLE TYPE 2 — e.g., Product Manager (PM), Sr. PM, Group PM, AI PM]
- [ROLE TYPE 3 — e.g., Program Manager, senior level]

## Search Queries

Run all queries in parallel across all boards.

| Query | Boards |
|-------|--------|
| "[YOUR ROLE] AI" | Indeed, Dice, LinkedIn |
| "Senior [YOUR ROLE] Machine Learning" | Indeed, Dice, LinkedIn |
| "Principal [YOUR ROLE]" | Indeed, LinkedIn |
| "[YOUR DOMAIN] Product Manager" | Indeed, Dice, LinkedIn |
| "AI Product Manager" | Indeed, Dice, LinkedIn |

## Locations (search each in parallel)

- [YOUR CITY 1]
- [YOUR CITY 2]
- Remote

## Boards & Tools

| Board | Tool |
|-------|------|
| Indeed | `mcp__[YOUR_INDEED_MCP_ID]__search_jobs` |
| Dice | `mcp__[YOUR_DICE_MCP_ID]__search_jobs` |
| LinkedIn | `linkedin-mcp__search_jobs` |
| Wellfound | `wellfound__search_jobs` |

For top LinkedIn/Wellfound results, enrich with full JD via `linkedin-mcp__get_job_details` or `wellfound__get_job_details`.

## Dedup Logic

Before appending, check tracker.csv:
- If job_id already exists → skip regardless of status
- job_id = `{source}_{company}_{role}` normalized (lowercase, underscores, no special chars)
- If same company + role title appears from multiple boards, keep highest-signal source (LinkedIn > Indeed > Dice), mark others as skip

## Output — Append to tracker.csv

For each new job found, append one row:

```
job_id, source, company, role, location, salary, fit_score, date_seen, status=new, url, notes=""
```

- fit_score: leave blank — filled by /match
- date_seen: today's date YYYY-MM-DD
- status: always `new` at this stage

## Hard Filters (exclude before appending)

Update these to match your non-negotiables in profile.md:

- Seniority below [YOUR MINIMUM — e.g., Senior]
- Location: exclude roles outside [YOUR LOCATIONS] unless explicitly remote
- Contract/1099 roles unless rate > [$YOUR MINIMUM]
- Staffing agency postings with no named end-client
