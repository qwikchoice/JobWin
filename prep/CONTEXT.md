# Prep — CONTEXT

Generate tailored application package for each queued job. Outputs: resume + cover letter + referral draft.
All outputs saved to subfolders with mandatory filename convention below.

## Inputs

- tracker.csv — rows with status=`queued`
- profile.md — full background
- `prep/templates/TPM_Resume_Template.md` or `prep/templates/PM_Resume_Template.md` (read-only base)
- Full JD text for the role

## Role → Template Mapping

| Role type | Base template |
|-----------|---------------|
| TPM / Sr. TPM / Principal TPM / Technical Program Manager | `prep/templates/TPM_Resume_Template.md` |
| PM / Sr. PM / Group PM / Principal PM / AI PM | `prep/templates/PM_Resume_Template.md` |
| Program Manager (non-technical) | TPM template, de-emphasize deep technical sections |

Never modify files in prep/templates. Copy content, customize in prep/resumes/.

## Filename Convention (mandatory)

```
resumes/    [LASTNAME]_[FIRSTNAME]_[TPM|PM]_[Company]_[YYYY-MM-DD].md
letters/    Letter_[Recruiter|Referral]_[Company]_[Person]_[YYYY-MM-DD].md
referrals/  Referral_[Company]_[Person]_[YYYY-MM-DD].md
```

- Company: PascalCase, no spaces (e.g., `Google`, `OpenAI`, `DeepMind`)
- Person: LastnameFirstname or `Unknown` if no contact found
- Date: today's date

## Resume Tailoring Rules

Customize exactly 3 things — no more, no less:

1. **Profile Summary** — rewrite to mirror JD keywords; lead with most relevant experience
2. **Skills section** — reorder skill groups to put JD-matching skills first
3. **Top 3 bullets** in the 2 most recent roles — swap in metrics/outcomes closest to JD requirements

Do NOT change: company names, dates, education, certifications, earlier experience section.

## Cover Letter Rules

Two types based on recipient:

### To a Recruiter (`letters/Letter_Recruiter_...`)
- 3 paragraphs, under 250 words
- Para 1: Hook — lead with strongest outcome ("I led [X] at [Company], delivering [Y]")
- Para 2: Role alignment — why this specific role/company fits you
- Para 3: CTA — "I'd love to connect for 15 minutes" + note resume attached
- Subject line: `Experienced [PM/TPM] – [Role] at [Company] | [Your Name]`

### To a Referral (`letters/Letter_Referral_...`)
- 3 paragraphs, under 200 words, warm and human (not corporate-stiff)
- Para 1: Warm opener — establish connection or shared context
- Para 2: Brief pitch — 2-3 sentences on most relevant experience for the role
- Para 3: The ask — specific and easy ("Would you be open to a 15-min call?" or "Would you be comfortable forwarding my resume?")
- Subject line: `Introduction – [Your Name] | [Role] at [Company]`

## Referral Request Rules (`referrals/`)

Find referral contacts via:
1. LinkedIn: `linkedin-mcp__search_people` + `linkedin-mcp__get_company_employees` filtered by title
2. Apollo: `mcp__[YOUR_APOLLO_MCP_ID]__apollo_mixed_people_api_search`

Target titles: Sr. Product Manager, TPM, Engineering Manager, Director of Product, VP Product
Present top 2-3 candidates: Name | Title | LinkedIn URL | Email (if Apollo has it)

Generate referral letter for top candidate automatically. Offer to generate for others.

## Per-Job Output Checklist

For each queued job, produce:
- [ ] Tailored resume (.md) in /prep/resumes/
- [ ] Cover letter to recruiter (.md) in /prep/letters/ (if recruiter found)
- [ ] Referral request (.md) in /prep/referrals/ (if referral candidate found)
- [ ] Update tracker.csv row: status=`prep`, notes updated with output filenames
