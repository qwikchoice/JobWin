# Match — CONTEXT

Score all tracker.csv rows with status `new`. Update fit_score. Promote to `queued` if above threshold.

## Inputs

- tracker.csv — all rows with status=`new`
- profile.md — your background, skills, non-negotiables
- Full JD text — fetch via board tool if not already retrieved in `search/`

## Scoring Rubric

Customize the signals and weights to match what matters for your target roles:

| Signal | Points |
|--------|--------|
| Core domain match (e.g., AI/ML, FinTech, Cloud) | +3 |
| Preferred location or Remote | +3 |
| Company tier match (e.g., FAANG, known brand) | +3 |
| Target seniority match | +3 |
| Role scope match (e.g., product + technical hybrid) | +2 |
| Industry domain match | +2 |
| Cross-functional leadership required | +2 |
| Adjacent domain, slight seniority mismatch | +1 |
| Company too small for your target stage | -1 |
| Requires people management (if not your target) | -2 |
| Wrong role type entirely | -3 |

**Max score: 20. Threshold to advance: 10.**

## Fit Tags

After scoring, tag each role:

- **Strong Candidate** — score ≥ 16, most must-haves met
- **Good Candidate** — score 10–15, some gaps bridgeable
- **Stretch Role** — score < 10, set status=`skip`

## Must-Have Check (veto regardless of score)

Update to match your non-negotiables:

- Role requires experience level below your minimum
- Role is outside your target geography with no remote option
- Role type is outside your target (e.g., pure sales, engineering IC, finance)

## Output — Update tracker.csv

For each scored row:
- Fill `fit_score` column with numeric score
- Set `status` to `queued` (score ≥ 10) or `skip` (score < 10 or veto)
- Add fit tag and top 2 gap notes to `notes` column

## Display to User

After scoring, show a ranked table of all `queued` rows:

| Rank | Role | Company | Location | Salary | Score | Tag | Apply Link |
|------|------|---------|----------|--------|-------|-----|------------|

Flag top 3 with ⭐. Ask: "Proceed to prep for all queued, or select specific roles?"
