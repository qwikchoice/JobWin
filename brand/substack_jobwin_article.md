# I Stopped Applying for Jobs. I Built an Agent to Do It Instead.

### A Principal PM's guide to weaponizing Claude Code for your job search: architecture, decisions, and the open-source template to run it yourself.

**By Divakar BV**

---

I spent a week doing my job search the way everyone does it.

Copy a resume. Open a tab. Rewrite the summary for the third time. Forget which version I sent to which company. Lose track of the recruiter I messaged Tuesday. Find a great role on LinkedIn, add it to a spreadsheet that I stopped updating by Thursday.

I am a Principal PM with 15 years at Amazon, Meta, and AWS. I build systems for a living. I have shipped AI products used by millions of people. And yet my personal job search looked like a 2009 process running on vibes and a Google Sheet.

That bothered me enough to do something about it.

So I built **JobHawk**: a Claude Code-powered agent that handles the repetitive stages of job search, from discovery through tailored application prep, and stops cold at a hard human checkpoint before anything goes out. Then I stripped all my personal data out of it, generalized it, and published the template as **JobWin** on GitHub so the rest of you can use it too.

This article is about how it works, what I decided and why, and what I learned building an agentic system on top of Claude Code that I actually use every day.

---

## The Insight: Folders Are Agents

Most people's instinct with agentic AI is to reach for a framework. LangChain. CrewAI. An orchestrator script. I went the opposite direction.

JobHawk is a folder structure with a `CLAUDE.md` at the root and a `CONTEXT.md` in each subfolder. No code. No Python pipeline. Just structured English.

```
JobWin/
  CLAUDE.md               # routing rules: Claude reads this first
  profile.md              # your background, targets, non-negotiables
  tracker.csv             # every job seen, scored, actioned
  search/CONTEXT.md       # what boards, what queries, how to dedup
  match/CONTEXT.md        # fit scoring rubric, veto rules
  prep/CONTEXT.md         # tailoring rules, filename conventions
  review/CONTEXT.md       # display format, hard stop before apply
```

`CLAUDE.md` acts as the routing table. It tells Claude which folder to read for each task type, what to always load at the start (profile.md, tracker.csv), and what rules are non-negotiable. Each `CONTEXT.md` is the operating manual for that pipeline stage: inputs, outputs, logic, and constraints. Nothing else.

This has a name in agentic AI circles: **folder-based agent architecture**. The structure does the work that code would normally do. Claude reads the routing file, navigates to the right subfolder, reads the context, and executes the step.

What surprised me is how reliably it works. The cognitive load shifted from writing and debugging code to writing clear English instructions and iterating on them. For a domain where I am both the builder and the end user, that turned out to be exactly the right tradeoff.

---

## The Pipeline

Here is how the daily run flows:

```mermaid
graph LR
    A[Search\nIndeed · Dice · LinkedIn · Wellfound] --> B[Match\n20-point fit score]
    B -->|score ≥ 10| C[Prep\nResume · Letter · Referral]
    B -->|score < 10| D[Skip]
    C --> E[Review\nHuman checkpoint]
    E -->|approve| F[Applied]
    E -->|reject| G[Skip / Hold]
```

**Search** pulls from Indeed, Dice, LinkedIn, and Wellfound via MCP connectors. Each job gets a normalized `job_id` (source + company + role, lowercased) and gets appended to `tracker.csv` if it has not been seen before. Hard filters run first: no clearance-required roles, no fully onsite outside target geography, no IC engineering roles without PM scope.

**Match** scores each new row against a 20-point rubric:

```mermaid
quadrantChart
    title Fit Scoring Quadrant
    x-axis Low Role Alignment --> High Role Alignment
    y-axis Low Domain Fit --> High Domain Fit
    quadrant-1 Strong Fit, queue immediately
    quadrant-2 Domain fit but wrong role, score and note
    quadrant-3 Weak fit, skip
    quadrant-4 Right role, different domain, tailor carefully
```

Anything scoring 10 or above gets status `queued`. Below 10 gets `skip`. A role scoring 16+ gets flagged explicitly so it rises to the top of the review queue.

**Prep** generates three outputs for every queued job: tailored resume, recruiter cover letter, and referral request. The tailoring rule is intentionally constrained: exactly three changes per resume. Profile summary, skills section reordering, and the top three bullets in the most recent two roles. That constraint prevents over-tailoring and keeps the base template clean.

**Review** is a full stop. A hard checkpoint. Nothing goes out before the user sees it and approves it.

---

## The Decision That Defines the Whole System

Agentic AI fails in two ways: it does nothing useful, or it does too much.

Most job search automation falls into one of these traps. Either the agent is so conservative that you are doing the work yourself anyway, or it fires applications to 200 roles without the judgment that actually generates responses.

The `review/CONTEXT.md` contains one rule that cannot be overridden: **no auto-apply**. Claude can search, score, and generate a complete package. But it cannot send anything. It presents everything in a structured queue and stops.

```mermaid
stateDiagram-v2
    [*] --> new : search discovers job
    new --> queued : fit score ≥ 10
    new --> skip : fit score < 10
    queued --> prep : prep pipeline runs
    prep --> applied : user approves
    prep --> skip : user rejects
    prep --> hold : user defers
```

This is what makes the system trustworthy enough to actually use every day. The automation handles the volume problem: finding and filtering 20-30 roles, tailoring materials, drafting referral notes. The human handles the judgment problem: does this role actually make sense right now, at this compensation target, given where the pipeline is already.

That separation is the architecture. Everything else is implementation detail.

---

## What Did Not Work Immediately

Building this took about a day and a half. But it was not smooth.

**PDF rendering** required three attempts. Pandoc was installed but had no PDF engine. wkhtmltopdf is no longer available via Homebrew. weasyprint via pip3 was blocked by macOS system Python protections. Fix: create a venv at `/tmp/pdf_env`, install weasyprint there, use that binary. Then another hour of CSS work to get the layout right. Flex for job header rows, centered name, tight margins.

**Referral lookup** required Apollo's people search API, which is behind a paid plan. The free tier returns `API_INACCESSIBLE` for every call. Workaround: generate targeted LinkedIn search URLs and do the outreach manually. Not ideal, but it works. If you have an Apollo paid plan, the connector is already wired in.

**LinkedIn MCP** (local stdio server) tools are not discoverable via ToolSearch in a cloud Claude Code session because local MCPs do not appear in the cloud tool registry. Fix: reference the tool names directly in `CLAUDE.md` so Claude knows to call them even when they do not surface through search. After that, it worked.

The lesson across all three: open-source MCP servers for job boards are early-stage. Budget time for setup and debugging. The connectors work, but they need attention.

---

## From JobHawk to JobWin

JobHawk worked well enough that I wanted to share it. But it had my resume everywhere. My name in every filename. My profile, salary floor, non-negotiables. Not shareable.

So I built **JobWin**: the same architecture, completely scrubbed. Every personal field is a `[PLACEHOLDER]`. The templates have structural scaffolding but no content. The tracker is an empty CSV with just the headers.

The key addition was an **onboard agent** (`onboard/CONTEXT.md`). Instead of manually filling in 40 placeholders, you say "onboard me" in Claude Code. The agent asks for your resume, extracts everything it can find automatically, asks you six questions for what a resume cannot answer (target roles, locations, compensation floor, non-negotiables), previews the profile, and writes everything out. One command. Done.

Setup is now: clone the repo, run `onboard me`, connect your MCP tools, run `run daily job search`. The README walks through each step.

---

## The Generalizable Pattern

JobWin is a specific tool. But the architecture behind it applies anywhere you have:

- A multi-step pipeline with distinct stages
- State that needs to persist across sessions
- Human judgment at one or more decision points
- Instructions that evolve through iteration (not static requirements)

The folder-as-agent pattern replaces an orchestrator. Structured CONTEXT files replace code. A state file (tracker.csv) replaces a database. And a hard human checkpoint in the review stage keeps the system from doing damage.

This is PM-style systems thinking applied to your own career tooling. You are not writing software. You are writing operating manuals for an AI that follows structure reliably. The skill that transfers is knowing how to write clear, unambiguous instructions, how to define inputs and outputs, and how to draw the right boundaries around where human judgment belongs.

That is a different kind of engineering than most agentic AI tutorials describe. It is also a lot more approachable for PMs who want to build their own tools but do not want to maintain a Python codebase.

---

The repo is public: [github.com/qwikchoice/JobWin](https://github.com/qwikchoice/JobWin)

If you build something from this, adapt it to a different role type, or add connectors I have not thought of, I would genuinely like to hear about it. Drop a comment below or open a PR.

---

*Divakar BV is a Principal PM with 15 years of AI/ML product leadership at Amazon, Meta, and AWS. He is currently building in the Bay Area.*
