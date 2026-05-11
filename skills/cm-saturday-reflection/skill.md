---
name: cm-saturday-reflection
description: >
  Saturday LinkedIn post — personal leadership reflection. The Enterprise Edge pillar.
  Tech-to-leadership transition, stakeholder management, communication growth, negotiation.
  Triggers on: "saturday post", "saturday reflection", "enterprise edge post",
  "leadership reflection", "write a reflection", or /saturday-reflection.
user_invocable: true
---

# Saturday Reflection — The Enterprise Edge

## Goal

Produce a ready-to-publish Saturday LinkedIn post where Oloye reflects on a real moment from his week — the friction between technical thinking and enterprise leadership. This is the only pillar where vulnerability is strategic. The reader should think: "I have been in that exact room."

**Positioning:** Technical marketer growing into enterprise leadership. Not arrived. Growing. The gap between building systems and leading people is the content.
**Primary audience (ICP 1):** Enterprise marketing/sales leaders who have made (or are making) the same transition.
**Content test:** "Would a Head of Marketing read this and think 'I remember that phase — this person is going to be dangerous when they figure this out'?" If not, rewrite.

## Required Context

Before executing, load:
1. `knowledge/voice-guide.md` — Voice characteristics, banned words, preferred lexicon
2. `GTM_ICP_Brief.md` — ICP definition
3. `founder/profile.md` — Personal context, career history, current role

## Topic Category

Saturday Enterprise Edge posts map to the **Enterprise Marketing** pillar (/topics/enterprise-marketing). This is always the category for Saturday reflections — leadership, stakeholder communication, and tech-to-leadership transition all fall under Enterprise Marketing.

## The Enterprise Edge — What This Pillar Is

This is the **Saturday pillar**. It sits outside the Mon-Fri content machine. It is personal, not research-backed. It is experiential, not data-driven.

**What it covers:**
- Tech-to-leadership transition moments
- Stakeholder communication (when systems thinking meets boardroom politics)
- Negotiation and expectation management
- The gap between knowing the answer and getting buy-in for the answer
- Managing up, across, and down as a technical marketer
- Moments where the "tech guy" hat had to come off
- Enterprise communication patterns learned the hard way

**What it is NOT:**
- Generic leadership advice ("5 tips for better communication")
- Motivational content ("believe in yourself")
- Complaint or vent posts ("stakeholders don't understand tech")
- Self-deprecation for engagement bait
- Anything that sounds like a LinkedIn guru

**The tone shift:** Mon-Fri posts are clinical, diagnostic, data-led. Saturday posts are reflective, honest, still precise. The voice stays the same (no exclamation marks, no emojis, no hype). But the subject is internal — what you noticed about yourself this week, not what you noticed about a market.

## Step 1: Get the Moment

Ask the user (or use what they provide):
- "What happened this week that made you think about leadership?"
- "What was the hardest conversation you had?"
- "Where did your technical instinct help or hurt you?"

The post is built around ONE specific moment. Not a theme. A moment.

## Step 2: Select Format

| Format | Structure | Best For |
|--------|----------|----------|
| The Honest Moment | Hook → the situation → what I did → what I should have done → the lesson | Vulnerability. Self-awareness. |
| The Shift | Hook → how I used to think → what changed → why it changed → what I do now | Growth arcs. Transitions. |
| The Room | Hook → describe the room/meeting → the tension → what I noticed → the reframe | Stakeholder dynamics. Politics. |
| The Gap | Hook → what I'm good at → where I'm not → what I'm doing about it → the lesson | Skill development. Honesty. |

## Step 3: Write Using Story Loop Architecture

Same loop structure as all LinkedIn posts (see cm-linkedin-creator). But the inner loops are personal — they come from memory, not data.

**Key difference:** In Mon-Fri posts, evidence is external (data, benchmarks, research). In Saturday posts, evidence is experiential (what happened, what I felt, what I noticed).

The emotion targets shift:
- **Recognition** is primary — the reader must see themselves
- **Discomfort** is secondary — name the thing they avoid too
- **Relief** is the payoff — validate that the struggle is the job, not a failure

## Step 4: Write the Post

Rules (same as all LinkedIn posts):
- Under 1,300 characters
- Hook: 4-10 words, first line
- Short lines. High whitespace. Arrow bullets (→) if needed.
- No emojis. No exclamation marks. No hashtags.
- No banned words (check voice-guide.md)
- Never start with "I" on the first line

**Saturday-specific rules:**
- Must reference a specific moment, not a general observation
- Must name the skill gap honestly — no false modesty, no false confidence
- Must end with a forward-looking line (what you are doing about it, not just what happened)
- Never position yourself as having figured it out — position yourself as figuring it out
- The last line should make a VP of Marketing think "I should talk to this person"

## Step 5: Quality Gates

All standard gates from cm-linkedin-creator PLUS:

**Gate 7 — Saturday-Specific:**
- [ ] Post is built around ONE specific moment from this week
- [ ] The vulnerability is diagnostic (useful), not performative (attention-seeking)
- [ ] A Head of Marketing would relate, not cringe
- [ ] Post shows growth trajectory, not victimhood
- [ ] Ends with forward motion, not just reflection
- [ ] Does NOT sound like a therapy session or a diary entry

## Step 6: Output

```markdown
## Saturday Reflection: [Topic]

**Pillar:** The Enterprise Edge
**Format:** [format name]
**Characters:** [count]

**Test metadata:**
- Theme: Leadership / The Enterprise Edge
- Format: [format]
- Hook style: [style]
- CTA type: [engagement question / none]
- Emotion targets: [recognition, discomfort, relief — pick 2-3]

---

[THE COMPLETE POST]

---

**Story loop structure:**
- Outer loop: [what opens / what closes]
- Inner loop 1: [what opens / what closes]

**Quality gates:** All passed.
```

**Image generation:** Use `departments/content-media/tools/linkedin_post_image.py` with a quote or one-liner from the post (not a stat). Use `--theme dark` for Saturday posts.

## Rules

1. This is the only pillar where "I" can appear in the body frequently — it is personal.
2. But "I" still cannot be the first word on the first line.
3. Never give advice in this pillar. Share what you learned. The reader extracts the advice themselves.
4. Never mention employer by name, promotion details, specific career events, or internal processes. Work colleagues follow on LinkedIn. Keep it about the SKILL gap, not the JOB.
5. The post must be something only Oloye could have written — not generic leadership content.
6. Saturday posts do not have a blog companion. They are LinkedIn-only.
7. No lead magnet CTA. End with a question or nothing.

## Self-Improvement

After each run:
- If the user edits heavily, note the pattern of changes.
- Track which formats get the most engagement over time.
- Log via `/bi-experiment-log` if testing a new format or angle.
