# Brand — CONTEXT

One-off brand and portfolio assets. Not part of daily run. Trigger individually on demand.

## Sub-Options

| Trigger phrase | Sub-folder | Output |
|----------------|------------|--------|
| "build timeline" / "career infographic" / "visual resume" | `brand/timeline/` | `Resume_Timeline_[YourName].html` |
| "build portfolio" / "AI portfolio" / "show my AI work" | `brand/portfolio/` | `AI_Portfolio_[YourName].html` |
| "synthesize feedback" / "360 feedback" / "feedback summary" | `brand/feedback/` | `360_Feedback_Summary_[YYYY-MM-DD].md` |

Always read profile.md before generating any asset.

---

## Timeline

Build a single-file HTML career timeline.

- Layout: chronological, earliest to present
- Each role: company name, title, date range, 1-line impact statement
- Color-coded by domain (customize colors per domain in profile.md)
- Key skills at each role as small tags
- Education and certification markers
- Polished enough to share as a portfolio piece

---

## AI Portfolio

Build a single-page HTML portfolio.

- Header: Name, tagline, contact links + GitHub
- Section 1: AI/ML Product Experience
- Section 2: Key Outcomes (metrics, revenue, scale)
- Section 3: AI Tools & Skills
- Section 4: Certifications
- Footer: LinkedIn + GitHub
- Design: clean, modern, printable

---

## 360 Feedback Synthesis

Synthesize raw feedback into structured narrative for interview use.

1. Ask user to paste raw feedback (peers, managers, skip-levels, self-reviews)
2. Synthesize into:
   - **Top Strengths** (3-5): specific, evidence-backed, direct quotes where powerful
   - **Growth Areas** (2-3): framed constructively ("opportunity to..." not "weakness in...")
   - **Leadership Story** (1 paragraph): cohesive narrative for "tell me about yourself"
   - **Interview Sound Bites** (3-5 one-liners): memorable phrases for "what are your greatest strengths?"
3. Save as: `brand/feedback/360_Feedback_Summary_[YYYY-MM-DD].md`
