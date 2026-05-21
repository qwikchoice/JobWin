# Onboard — CONTEXT

One-time setup agent. Takes a resume (pasted text or .md/.txt file) and auto-populates:
- `profile.md` — replaces all placeholders with real data
- `prep/templates/TPM_Resume_Template.md` — pre-filled with user's experience
- `prep/templates/PM_Resume_Template.md` — pre-filled with user's experience

Run once when setting up JobWin. Re-run any time the resume changes significantly.

---

## Trigger Phrases

- "onboard me"
- "set up my profile"
- "import my resume"
- "initialize JobWin"
- "build my profile from resume"

---

## Step 1 — Get the Resume

Ask the user:

> "Paste your resume text below, or give me the file path to your resume (.md, .txt, .pdf, or .docx)."

Accept:
- Pasted plain text
- File path — read via Read tool
- .docx — extract with python-docx if available
- .pdf — extract with pdfplumber or pandoc if available

If extraction fails, ask user to paste the text directly.

---

## Step 2 — Extract Profile Fields

From the resume, extract:

| Field | Where to look |
|-------|---------------|
| Full name | Top of resume, header |
| Email | Contact section |
| Phone | Contact section |
| LinkedIn URL | Contact section |
| GitHub URL | Contact section (if present) |
| Location (City, State) | Contact section |
| Current/most recent title | Most recent role |
| Years of experience | Calculate from earliest role to present |
| Companies (most recent 3-5) | Experience section |
| Key achievements | Strongest quantified bullets across all roles |
| Core skills | Skills section or inferred from bullets |
| Education | Education section |
| Certifications | Certifications section |
| Domains | Inferred from companies and roles (e.g., AI/ML, Cloud, FinTech) |

For fields NOT extractable from resume, ask the user directly (see Step 3).

---

## Step 3 — Ask for Missing Fields

After extraction, ask these questions that a resume typically does not answer:

1. **Target roles**: "What roles are you targeting? (e.g., Senior PM, TPM, Principal PM)"
2. **Target locations**: "Where are you open to working? (e.g., Bay Area, Remote, NYC)"
3. **Target companies**: "What type of companies? (e.g., FAANG, Series B+ startups, Enterprise SaaS)"
4. **Minimum compensation**: "What is your compensation floor? (base salary)"
5. **Non-negotiables**: "Anything you will NOT consider? (e.g., no people management, no relocations, no certain industries)"
6. **Target company stage preference**: "Startup, growth, or enterprise?"

Present all questions at once. User can answer inline or skip any.

---

## Step 4 — Write profile.md

Using extracted data + user answers, rewrite `profile.md` completely.
Replace every placeholder with real values. Leave any unanswered field as `[TO FILL IN]`.

Show the user a preview before writing:

> "Here is your profile.md — does this look right? I'll write the file once you confirm."

After confirmation, write to `profile.md`.

---

## Step 5 — Build Resume Templates

Using the resume content, pre-fill both resume templates:

### TPM Template (`prep/templates/TPM_Resume_Template.md`)
- Fill in: name, contact line, professional experience (all roles, all bullets as-is)
- Header subtitle: lead with TPM-relevant framing (Program Management · Technical Delivery · Cross-functional Leadership)
- Skills section: reorder to lead with TPM skills (OKRs, Risk Management, Executive Reporting, PMP)
- Keep TAILOR comments in the file — agent will customize per-JD at prep time

### PM Template (`prep/templates/PM_Resume_Template.md`)
- Same experience content as TPM template
- Header subtitle: lead with PM-relevant framing (Product Strategy · AI/ML · 0-to-1 Products)
- Skills section: reorder to lead with PM skills (Roadmaps, OKRs, A/B Testing, Go-to-Market)
- Keep TAILOR comments in the file

Show the user a preview of both templates before writing. Confirm before writing each.

---

## Step 6 — Update CLAUDE.md Header

Replace the placeholder header in CLAUDE.md with the user's real name and background summary (1 line).

Example:
```
# Jane Smith — Job Search Agent
Senior PM targeting AI/ML roles in the Bay Area and Remote. 12+ years at Google, Stripe, and Airbnb.
```

---

## Step 7 — Confirm Setup Complete

Show a completion summary:

```
JobWin setup complete.

Files written:
  ✓ profile.md
  ✓ prep/templates/TPM_Resume_Template.md
  ✓ prep/templates/PM_Resume_Template.md
  ✓ CLAUDE.md header

Fields left as [TO FILL IN]: [list any skipped fields]

Next step: run daily job search
  → Open Claude Code in this folder and say: "run daily job search"
```

---

## Rules

- Never overwrite profile.md or templates without showing a preview and getting confirmation
- Never delete resume content — carry it all forward into templates
- If resume has only one role type (only TPM or only PM), still create both templates but note which is closer to the user's history
- Preserve all bullets exactly as written — tailoring happens at prep time, not here
