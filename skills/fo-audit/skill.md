---
name: fo-audit
description: >
  AIOS health check for the GSS workspace. Scores the 4 Cs (Context, Connections,
  Capabilities, Cadence) out of 100, maps coverage against the 7 tier-1 business
  domains (revenue, customers, calendar, comms, tasks, meetings, knowledge),
  surfaces the top 3 leverage gaps, and recommends the single next move.
  Saves results to founder/audits/ so progress compounds across runs.
  Triggers on: "audit", "aios audit", "4 Cs audit", "audit gss", "score the system",
  "what's missing in the system", or /fo-audit.
---

# AIOS Audit (4 Cs Health Check)

## Purpose

Score how mature the GSS Claude Code workspace is as a working AI Operating System. The framework is Nate Herk's 4 Cs, adapted to a research/services brand running content + outreach + research engines (not a personal exec assistant).

**The 4 Cs:**
1. **Context** — what Claude knows about Oloye, GSS, the ICP, the offer, the sprint
2. **Connections** — what live data sources Claude can reach
3. **Capabilities** — what skills/scripts can produce useful output
4. **Cadence** — what runs on a schedule without being asked

Each scored /25, total /100.

**The 7 tier-1 domains** (used for connection coverage):
revenue · customers · calendar · comms · tasks · meetings · knowledge

## When to run

- First Friday of every month (cadence check)
- After any major restructure (new department, new pillar, new product tier)
- Before deciding what to build next — the audit IS the prioritisation
- When stuck ("what should I work on in the system?")

## Process

### Step 1 — Inventory the workspace

Run these checks. Don't fabricate counts; if a check fails, note it as a gap.

**Context inventory:**
- `founder/profile.md` exists? (voice, ICP, offer, voice rules)
- `founder/business-plan.md` exists? (revenue model, product ladder)
- `founder/goals/active-sprint.md` exists and dated this quarter?
- `founder/strategy.md` exists?
- `memory/MEMORY.md` exists and references current strategic pivot?
- `knowledge/voice-guide.md`, `knowledge/icp-psychology.md`, `knowledge/research-insights.md` exist?
- Does `CLAUDE.md` (or `SAR-CLAUDE.md`) load these by default?

**Connections inventory** — for each of the 7 tier-1 domains, what's wired?

| Domain | What to look for | GSS today (verify each run) |
|---|---|---|
| revenue | Stripe, banking, P&L source | check `config/.env` and skills |
| customers | Airtable Campaign-Tracker (627 records), CRM | confirm via Airtable MCP |
| calendar | Google Calendar MCP | check MCP config |
| comms | Gmail MCP, LinkedIn (manual) | check MCP config |
| tasks | TodoWrite, Notion MCP, Airtable Content-Engine | check MCP config |
| meetings | transcripts/recordings source | likely missing |
| knowledge | Drive MCP, `knowledge/`, `research/`, `memory/` | check MCP config + folder presence |

**Capabilities inventory:**
- Count skills in `.claude/skills/` by prefix (cm-, ri-, so-, fo-, bi-, pe-)
- Count Python tools in `tools/python/` and JS tools in `tools/`
- Count Chrome extensions in `tools/extensions/`
- Note which capabilities have run successfully recently (check `outputs/` for recent dates)

**Cadence inventory:**
- `.claude/scheduled_tasks.lock` or routines configured?
- Any `/loop` jobs documented?
- Check `founder/daily/briefing-log.md` for recurring activity
- Are bi-weekly-intel, fo-briefing, fo-pipeline-pulse run on a real cadence or just on-demand?

### Step 2 — Score each C /25

Use this rubric. Be honest; round down on borderline calls.

**Context /25**
- 5 — Founder profile (voice, ICP, offer)
- 5 — Current sprint + active goals dated this quarter
- 5 — Business model (revenue, product ladder, margins)
- 5 — Cross-skill knowledge bank (research insights, voice guide, frameworks)
- 5 — `CLAUDE.md` / `MEMORY.md` indexes all the above so Claude loads it without being asked

**Connections /25**
- 4 per tier-1 domain wired with a real working connection (max 4 × 7 = 28, cap at 25)
- Partial credit (2/4) if the data exists locally but no live MCP/API
- 0 if the domain is unreachable

**Capabilities /25**
- 5 — Content production (blog, LinkedIn, newsletter, video, image)
- 5 — Research/intel (audits, citation analysis, signal scanning)
- 5 — Outreach/sales (prospect discovery, audit delivery, pipeline mgmt)
- 5 — Founder ops (briefing, coordinator, accountability, weekly intel)
- 5 — Engineering meta (script-writer, skill-builder, playwright, scrapers)

**Cadence /25**
- 5 — Daily briefing runs without being asked
- 5 — Weekly intel/review runs without being asked
- 5 — Pipeline pulse / outreach reminders run on schedule
- 5 — At least one remote/cloud routine that survives laptop-off
- 5 — Scheduled cleanup/maintenance (audits, link checks, registry rebuilds)

### Step 3 — Map coverage gaps

For each tier-1 domain, mark: ✅ wired · 🟡 partial · ❌ missing.

If 3+ domains are 🟡 or ❌, the system is connection-thin no matter how many skills exist. Surface this loudly.

### Step 4 — Find the top 3 leverage gaps

Rank candidate gaps by:
1. **Blast radius** — does fixing this unlock multiple existing skills?
2. **Frequency** — how often would this be used per week?
3. **Effort** — can it be done in <2 hours?

Prefer: things that unlock 5+ existing skills > things that build 1 new skill.

### Step 5 — Recommend ONE next move

Pick the single highest-leverage gap. State it as a concrete action with a command (or "manual: [steps]"). No menu of options — one thing.

### Step 6 — Save the audit

Write to `founder/audits/YYYY-MM-DD-aios-audit.md` with:
- Score breakdown
- Coverage matrix
- Top 3 gaps
- The one next move
- Delta vs previous audit (if one exists in that folder)

## Output format

```
============================================
GSS AIOS AUDIT — YYYY-MM-DD
============================================

SCORE: XX/100  (prev: YY/100, Δ +Z)
  Context      : XX/25
  Connections  : XX/25
  Capabilities : XX/25
  Cadence      : XX/25

TIER-1 DOMAIN COVERAGE
  revenue    [✅/🟡/❌]  — note
  customers  [✅/🟡/❌]  — note
  calendar   [✅/🟡/❌]  — note
  comms      [✅/🟡/❌]  — note
  tasks      [✅/🟡/❌]  — note
  meetings   [✅/🟡/❌]  — note
  knowledge  [✅/🟡/❌]  — note

TOP 3 LEVERAGE GAPS
1. [gap] — unlocks: [skills/workflows] — effort: [S/M/L]
2. [gap] — unlocks: [...] — effort: [S/M/L]
3. [gap] — unlocks: [...] — effort: [S/M/L]

NEXT MOVE
[ONE concrete action]
Command: [exact command, file to edit, or "manual: ..."]
Why: [1 sentence linking to current sprint or revenue]

NOTABLE STRENGTHS (don't change these)
- [strength 1]
- [strength 2]

Saved: founder/audits/YYYY-MM-DD-aios-audit.md
```

## Rules

1. **No fabrication.** If a check can't be run (e.g. MCP unreachable), mark it as ❓ and lower the score for that item — never guess "probably wired".
2. **Score the system, not the founder.** Tone is engineering review, not pep talk.
3. **One next move.** Mode 1 of fo-coordinator says one action — same here. No menus.
4. **Always save.** Every run creates a dated file in `founder/audits/`. The delta is the point — if the score isn't moving, something is wrong.
5. **Bias toward connections over capabilities.** A new connection unlocks every existing skill. A new skill unlocks one workflow. When the score is tied, pick the connection gap.
6. **Don't recommend building what already exists.** Before suggesting "build X", grep `.claude/skills/` for X.
7. **Cadence is checked by evidence, not config.** A scheduled task that hasn't run is worth 0 points. Look at `founder/daily/briefing-log.md` and `outputs/` timestamps for proof.
