# JobWin — Job Search Agent

[YOUR NAME] — targeting [YOUR TARGET ROLES] in [YOUR LOCATION OR REMOTE].
[YOUR BRIEF BACKGROUND SUMMARY].

## Workspace

- /onboard   — First-time setup: import resume, build profile.md and templates automatically
- /search    — Daily job discovery across Indeed, Dice, LinkedIn, Wellfound
- /match     — Fit scoring and queue filtering
- /prep      — Resume tailoring, cover letters, referral requests (templates inside)
- /review    — Human checkpoint before anything goes out
- /brand     — Career timeline, AI portfolio, 360 feedback synthesis

## Routing

| Task | Go to | Read |
|------|-------|------|
| First-time setup / import resume | /onboard | CONTEXT.md |
| Find jobs / daily run | /search | CONTEXT.md |
| Score fit / filter results | /match | CONTEXT.md |
| Tailor resume, cover letter, referral note | /prep | CONTEXT.md |
| Review queue before applying | /review | CONTEXT.md |
| Career timeline, AI portfolio, feedback synthesis | /brand | CONTEXT.md |

## Rules

- Always load profile.md and tracker.csv before any task
- Never process a job_id already in tracker.csv with status other than `new`
- All prep outputs go in /prep subfolders — never in /prep/templates
- Filename convention defined in /prep/CONTEXT.md is mandatory
- /prep/templates is read-only — copy content to /prep/resumes/ then customize
- Review is a hard stop — nothing goes out before /review approval
- Interview scheduling is handled manually — do not generate

## Always Load

- `profile.md` — your background, target roles, non-negotiables
- `tracker.csv` — dedup, status tracking

## Daily Run Sequence

1. **/search** → discover new jobs, append new rows to tracker.csv (status: `new`)
2. **/match**  → score all `new` rows, update fit_score, set status to `queued` if above threshold
3. **/prep**   → for each `queued` job, generate tailored resume + cover letter + referral draft
4. **/review** → present full queue for human approval; user sets status to `applied`, `skip`, or `hold`

## Connectors

Update these with your own MCP tool IDs after setup (see README.md):

- Indeed: `mcp__[YOUR_INDEED_MCP_ID]__search_jobs`
- Dice: `mcp__[YOUR_DICE_MCP_ID]__search_jobs`
- LinkedIn: `linkedin-mcp__search_jobs`, `linkedin-mcp__search_people`, `linkedin-mcp__get_person_profile`, `linkedin-mcp__get_company_employees`, `linkedin-mcp__get_job_details`
- Wellfound: `wellfound__search_jobs`, `wellfound__get_job_details` — requires setup (see wellfound-mcp/)
- Apollo: `mcp__[YOUR_APOLLO_MCP_ID]__apollo_mixed_people_api_search` — paid plan required for people search

---

## Model Selection Policy

Full policy: `ProjectTemplates/model-policy.md`

| Task | Model |
|---|---|
| Job dedup check, fit score routing, status field validation, format checks | `claude-haiku-4-5-20251001` |
| Job search, match scoring, resume tailoring, cover letters, analysis | `claude-sonnet-4-6` (default) |
| Novel orchestration design, critical review where errors require rework | `claude-opus-4-7` |

**Decision tree:**
- Dedup check / status validation / routing -> Haiku
- Resume tailoring / search / match / writing -> Sonnet
- Everything else -> Sonnet (Opus only when Sonnet would genuinely get it wrong)

When spawning subagents: `model: "haiku"` for classify/validate tasks, `model: "sonnet"` for write/analyze tasks.
