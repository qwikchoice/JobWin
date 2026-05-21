# JobWin

> A Claude Code-powered job search agent. Finds, scores, tailors, and queues applications — stops at a hard human checkpoint before anything goes out.

Built with [Claude Code](https://claude.ai/code) · Inspired by [JobHawk](https://github.com/qwikchoice/JobHawk)

---

## How It Works

JobWin automates the repetitive parts of job searching while keeping you in control of every outbound action.

Each day it:
1. Searches Indeed, Dice, LinkedIn, and Wellfound for new roles matching your targets
2. Scores each job against your profile (20-point rubric you customize)
3. Generates a tailored resume, cover letter, and referral request for every qualified role
4. Presents a review queue — **nothing goes out without your approval**

---

## Setup Guide

### Prerequisites

- [Claude Code](https://claude.ai/code) installed (`npm install -g @anthropic-ai/claude-code`)
- Python 3.10+ (for Wellfound MCP)
- `uv` package manager (`curl -LsSf https://astral.sh/uv/install.sh | sh`)

---

### Step 1 — Clone this repo

```bash
git clone https://github.com/qwikchoice/JobWin.git
cd JobWin
```

---

### Step 2 — Import your resume (auto-builds profile + templates)

Open Claude Code in the JobWin folder and run the onboard agent:

```bash
cd JobWin
claude
```

Then say:

```
onboard me
```

The agent will ask you to paste your resume or provide a file path. It then:

1. Extracts your name, contact info, experience, skills, and achievements
2. Asks you 6 quick questions (target roles, locations, compensation floor, non-negotiables)
3. Shows you a preview of `profile.md` — you confirm before anything is written
4. Pre-fills both resume templates (`TPM_Resume_Template.md` and `PM_Resume_Template.md`) with your real experience
5. Updates the CLAUDE.md header with your name

**This replaces manual placeholder editing.** You can also edit `profile.md` directly at any time.

Supported resume formats: pasted text, `.md`, `.txt`. For `.docx` or `.pdf`, paste the text directly.

---

### Step 3 — Verify your profile

Open `profile.md` and check:

- Non-negotiables are set correctly (these drive hard filters in search and match)
- Compensation floor is filled in
- Target companies and locations match what you want

This file is the single source of truth the agent uses for scoring and tailoring.

---

### Step 4 — Review your resume templates

Open `prep/templates/TPM_Resume_Template.md` and `prep/templates/PM_Resume_Template.md`.

These were pre-filled by the onboard agent. Review and adjust any bullets or formatting.

**These files are read-only at runtime.** The agent copies them and customizes the copy — it never edits the templates directly.

---

### Step 5 — Connect Indeed and Dice (Claude.ai MCPs)

1. Go to [claude.ai](https://claude.ai) → Settings → Integrations
2. Enable **Indeed** and **Dice** MCP connectors
3. Find your MCP tool IDs — they look like `mcp__[uuid]__search_jobs`
4. Open `CLAUDE.md` and replace:
   - `mcp__[YOUR_INDEED_MCP_ID]__search_jobs` with your Indeed tool ID
   - `mcp__[YOUR_DICE_MCP_ID]__search_jobs` with your Dice tool ID
5. Also update the same IDs in `search/CONTEXT.md`

---

### Step 6 — Connect LinkedIn MCP (local, free)

LinkedIn MCP uses browser automation — no API key required.

```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add LinkedIn MCP to Claude Code
claude mcp add linkedin-mcp -- uvx linkedin-scraper-mcp@latest
```

First run requires a one-time browser login:
```bash
uvx linkedin-scraper-mcp@latest
```
A Chromium window will open. Log into LinkedIn. Close the window. Done.

**Note:** LinkedIn MCP runs as a local stdio server. Its tools (`linkedin-mcp__search_jobs`, `linkedin-mcp__search_people`, etc.) are available in Claude Code sessions but may not appear in the cloud tool registry. Reference them by name in CLAUDE.md — Claude will call them correctly.

---

### Step 7 — Connect Wellfound MCP (local, requires Chrome login)

Wellfound MCP intercepts GraphQL responses from Wellfound via your Chrome session.

#### Install dependencies

```bash
cd wellfound-mcp
uv venv
uv pip install -e .
```

#### Log into Wellfound in Chrome

Open Chrome and log into [wellfound.com](https://wellfound.com). Stay logged in.

#### Register with Claude Code

```bash
claude mcp add wellfound -- uv run python /path/to/JobWin/wellfound-mcp/server.py
```

#### Verify cookies are loaded

In a Claude Code session:
```
check wellfound auth
```

Claude will call `wellfound__check_auth` and confirm your cookies are present.

**Troubleshooting:** If cookies are missing, visit wellfound.com in Chrome, log in, and try again. The MCP reads cookies directly from Chrome's local cookie store.

---

### Step 8 — Connect Apollo (optional, paid — for referral lookup)

Apollo.io enables finding referral contacts at target companies by name, title, and email.

1. Create an account at [apollo.io](https://apollo.io)
2. Go to [claude.ai](https://claude.ai) → Settings → Integrations → enable Apollo
3. Find your Apollo MCP tool ID (format: `mcp__[uuid]__apollo_mixed_people_api_search`)
4. Replace `mcp__[YOUR_APOLLO_MCP_ID]__apollo_mixed_people_api_search` in `CLAUDE.md` and `prep/CONTEXT.md`

**Note:** The free Apollo plan does not include the people search API. People search requires a paid plan. Without Apollo, referral lookup falls back to LinkedIn MCP + manual search.

---

### Step 9 — Customize your scoring rubric

Open `match/CONTEXT.md` and update the scoring rubric to match what matters for your target roles.

Default rubric is weighted for AI/ML PM and TPM roles. Adjust point values for your domain (e.g., FinTech, Healthcare, Cloud, Gaming).

---

### Step 10 — Run your first daily search

Open Claude Code in the JobWin folder:

```bash
cd JobWin
claude
```

Then say:

```
run daily job search
```

Claude will execute search → match → prep in sequence, then present the review queue.

---

## Folder Structure

```
JobWin/
├── CLAUDE.md                  # Agent routing — Claude reads this first
├── README.md                  # This file
├── profile.md                 # YOUR background, targets, non-negotiables  ← auto-built by onboard
├── tracker.csv                # All jobs seen, scored, actioned (auto-managed)
│
├── onboard/
│   └── CONTEXT.md             # Resume import agent — run once to set up profile + templates
│
├── search/
│   └── CONTEXT.md             # Search queries, boards, dedup logic, hard filters
│
├── match/
│   └── CONTEXT.md             # Scoring rubric, fit tags, veto rules  ← customize scoring
│
├── prep/
│   ├── CONTEXT.md             # Tailoring rules, filename convention, cover letter format
│   ├── templates/             # YOUR resume templates — READ ONLY at runtime  ← fill these in
│   │   ├── TPM_Resume_Template.md
│   │   └── PM_Resume_Template.md
│   ├── resumes/               # Tailored resumes per application (auto-generated)
│   ├── letters/               # Cover letters per application (auto-generated)
│   └── referrals/             # Referral request messages (auto-generated)
│
├── review/
│   └── CONTEXT.md             # Display format, decision options — hard stop before apply
│
├── brand/
│   └── CONTEXT.md             # Career timeline, AI portfolio, 360 feedback synthesis
│
└── wellfound-mcp/
    ├── server.py              # Wellfound MCP server (Playwright + Chrome cookies)
    └── pyproject.toml         # Dependencies
```

---

## On-Demand Commands

| Say this | What happens |
|----------|-------------|
| `onboard me` | Import resume, build profile.md + resume templates automatically |
| `run daily job search` | Full pipeline: search → match → prep → review |
| `search for [role] jobs` | Search only, no scoring |
| `score queued jobs` | Match/score only |
| `prep [Company] application` | Prep one specific role |
| `show review queue` | Display all status:prep jobs |
| `fit analysis [paste JD]` | Score a specific JD against your profile |
| `find referral at [Company]` | LinkedIn + Apollo referral lookup |
| `generate PDF resume` | Export latest resume to PDF (requires pandoc + weasyprint) |
| `build timeline` | Career infographic HTML |
| `build portfolio` | AI portfolio one-pager HTML |
| `synthesize feedback` | 360 feedback → interview narrative |

---

## Job Status Flow

```
new → queued → prep → applied
                   ↘ skip
                   ↘ hold
```

| Status | Meaning |
|--------|---------|
| `new` | Found by search, not yet scored |
| `queued` | Scored ≥10, ready for prep |
| `skip` | Scored <10, vetoed, or you rejected it |
| `prep` | Resume + letter generated, awaiting your review |
| `applied` | You approved and submitted |
| `hold` | Paused — revisit later |

---

## Design Principles

- **Human always approves** — review/ is a hard stop before any outbound action
- **Exactly 3 resume changes** — profile summary, skills reorder, top bullets only
- **Dedup by job_id** — no re-processing the same role
- **Templates are read-only** — customization happens in prep/resumes/ only
- **No auto-scheduling** — interview timeslots are handled manually

---

## Setup Checklist

- [ ] Run `onboard me` in Claude Code — auto-builds profile.md and resume templates from your resume
- [ ] `profile.md` — review non-negotiables, compensation floor, target companies after onboard
- [ ] `match/CONTEXT.md` — scoring rubric customized for your domain
- [ ] `CLAUDE.md` — Indeed and Dice MCP tool IDs updated
- [ ] `search/CONTEXT.md` — role queries and locations updated for your targets
- [ ] LinkedIn MCP — installed via `claude mcp add` and browser login complete
- [ ] Wellfound MCP — dependencies installed, Chrome cookies confirmed
- [ ] Apollo (optional) — MCP tool ID added if using paid plan

---

## Contributing

PRs welcome. If you adapt this for a different role type (SWE, Design, Data Science) or add new connectors, open a PR.

---

*Built with [Claude Code](https://claude.ai/code)*
