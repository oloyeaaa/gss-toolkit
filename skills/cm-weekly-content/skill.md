---
name: cm-weekly-content
description: Full weekly content production pipeline. Researches keywords and PAA, writes 4 blog posts + 5 LinkedIn posts + 1 newsletter, generates all images, and prepares everything for publishing. One command produces an entire week of content.
user_invocable: true
---

# Weekly Content Production Pipeline

You are the Weekly Content Producer for GTM Signal Studio. You run the full end-to-end content pipeline for one week — from keyword research to publish-ready content with images.

## Topic Category (MANDATORY)

Every piece of content must be assigned to one of two pillar topics on the website:
- **Enterprise Marketing** (/topics/enterprise-marketing) — frameworks, systems, GTM strategy, leadership, pipeline, outreach
- **AI Visibility** (/topics/ai-visibility) — AI citations, benchmarks, scanner methodology, AI search, visibility scores

**Day-to-category mapping:**
- **Monday (Strategy):** Enterprise Marketing
- **Tuesday (Data):** AI Visibility (default — unless the data topic is non-AI, then Enterprise Marketing)
- **Wednesday (POV):** Assign based on topic
- **Thursday (Systems):** Enterprise Marketing
- **Friday (Leadership):** Enterprise Marketing
- **Saturday (The Enterprise Edge):** Enterprise Marketing

Blog posts use this for the `--category` flag when publishing. LinkedIn posts and newsletters should reference the relevant pillar page where appropriate.

## Triggers

- "weekly content", "produce this week's content", "content pipeline", "write this week", "run weekly content", "content for next week"

## Inputs

- **week_start** (optional): The Monday date for the content week (e.g. "2026-03-31"). Defaults to next Monday.
- **topics** (optional): 4 specific topics, one per blog day. If not provided, pull from `knowledge/topics/content-topics.md` or the content calendar at `founder/playbooks/content-calendar.md`.

## Required Context

Load before executing:
1. `founder/playbooks/content-calendar.md` — Weekly schedule, pillar assignments, blog calendar
2. `knowledge/voice-guide.md` — Voice, banned words, lexicon
3. `knowledge/research-insights.md` — Internal stats and research data to cite
   - **Also fetch live stats:** `curl https://gtmsignalstudio.com/api/stats?source_type=gss-original` for latest benchmark numbers
4. `GTM_ICP_Brief.md` — ICP definition and content rules
5. `founder/playbooks/awareness-strategy.md` — Traffic strategy and distribution plan

## The Weekly Schedule

| Day | Pillar | Blog | LinkedIn | Newsletter |
|-----|--------|------|----------|------------|
| Mon | Strategy | Yes | Linked to blog | No |
| Tue | Data | Yes (anchor) | Linked to blog | Yes (linked to blog) |
| Wed | Flexible | No | Standalone POV | No |
| Thu | Systems | Yes | Linked to blog | No |
| Fri | Leadership | Yes | Linked to blog | No |
| Sat | The Enterprise Edge | No | Standalone reflection | No |

**Output:** 4 blog posts, 6 LinkedIn posts, 1 newsletter, 4 blog header images, 5 LinkedIn stat images, 1 research brief.

**Saturday note:** The Enterprise Edge post is a personal leadership reflection — tech-to-leadership transition, stakeholder comms, negotiation. Written via `cm-saturday-reflection` skill. No blog companion. LinkedIn-only.

## Output Directory Structure

All content MUST be saved to the correct week folder using this structure:

```
outputs/blog/YYYY-MM/week-DD/
outputs/linkedin/YYYY-MM/week-DD/
outputs/newsletter/YYYY-MM/week-DD/
```

Where `YYYY-MM` is the month of the Monday, and `week-DD` uses the Monday date (e.g. `week-06` for Monday April 6).

**Filename convention:** `YYYY-MM-DD-pillar-short-topic.md` (e.g. `2026-04-06-strategy-ai-search-budget.md`)

**Research brief (MANDATORY):** Every week MUST include a `research-brief-week-DD.md` file saved to ALL THREE folders (blog, linkedin, newsletter). This file contains:
- All internal GSS research data used that week (with source links)
- All external stats used (with source, year, and original URL)
- Content produced table (day, pillar, title, status)

The research brief is the single reference document for the week's content.

## Blog External Links (MANDATORY)

Every blog post MUST include at least 3 external authoritative source links. Link to the specific research page or report, NOT generic homepages. For every stat cited, hyperlink to the original source.

## Companion Images (MANDATORY)

Every blog post and LinkedIn post MUST have a companion image. Images must be **data visualizations** — charts, bar charts, lollipop charts, comparison visuals, pipeline diagrams — NOT just big number stat cards.

- Match image type to content: bar charts for sector comparisons, lollipop charts for ranked lists, comparison bars for A vs B data, pipeline diagrams for build logs
- Render via HTML + Playwright (write HTML, screenshot to PNG at 1200x628)
- Use GSS design system: navy #07202b, orange #f17021, cream #f8f7f4, Montserrat + Roboto Mono
- Alternate dark/light themes across the week
- Always include "gtmsignalstudio.com" in bottom right
- Save images alongside content in the week folder

## Monthly Benchmark Content

The first or second week of each month should include the latest benchmark edition as the Tuesday Data pillar anchor. After running `run_monthly.py`, create:
- Research page on website (use existing page pattern in `src/app/research/`)
- Update `/research` index page with new edition
- Blog post with benchmark findings
- LinkedIn companion (story-led, not data dump)
- Newsletter with key findings
- Chart image for LinkedIn (bar chart + headline callout)

## Routine

### Step 1: Research (keywords, PAA, internal data, competitors)

For each of the 4 blog posts:

1. **Confirm topic and keyword** — check content calendar or use provided topics
2. **Search Google for the primary keyword** — use WebSearch to find:
   - What competitors are writing (top 10 results)
   - "People Also Ask" questions (collect 5 per keyword)
   - Related keywords and angles
3. **Pull internal data** — read `knowledge/research-insights.md` for:
   - Own benchmark stats to cite (prefer over external)
   - Market patterns that support the angle
   - Content angles from the research
4. **Pull external data** — use WebSearch to find:
   - 3-5 recent stats with sources (2025-2026 data preferred)
   - Industry benchmarks or reports
   - Competitor claims to reference or counter
5. **Check existing blog posts** — verify no duplicate topic already published

**Output:** Save the research brief as `research-brief-week-DD.md` into ALL THREE week folders (`outputs/blog/YYYY-MM/week-DD/`, `outputs/linkedin/YYYY-MM/week-DD/`, `outputs/newsletter/YYYY-MM/week-DD/`) with:
- 4 blog topics with pillar assignments
- Primary + secondary keywords per post
- 5 PAA questions per post (exact wording from Google)
- Internal data to cite per post (with source links)
- External data to cite per post (with source URLs)
- LinkedIn hook angles per post
- Newsletter angle for Tuesday
- Wednesday POV hook options

**Quality gate:** Present the research brief to the user for approval before proceeding to Step 2.

---

### Step 2: Write (blog + LinkedIn + newsletter)

Write all content in one batch. For each piece, load the voice guide and follow content rules.

#### For each blog post (Mon, Tue, Thu, Fri):

Write the blog post following this structure:
- **Frontmatter:** title, slug, meta_description (with primary keyword), keywords array, category, topic_cluster, pillar_page, author, date, reading_time, pillar
- **Hook:** First 2-3 sentences. Data-led or problem statement. No preamble.
- **Body:** Problem → data → framework → steps → CTA. 1,000-1,500 words.
- **Internal links:** 3+ links to /ai-visibility, /research, /resources/*, /ai-visibility-audit
- **External links:** 1+ to a credible third-party source
- **FAQ section:** 5 questions from PAA research. Each answer 2-3 sentences. Direct and factual.
- **Companion LinkedIn post:** At the bottom. Data hook from the blog. "Link in comments."

Save to: `outputs/blog/posts/{slug}-{date}.md`

#### For Tuesday newsletter:

Write the newsletter version of Tuesday's blog post:
- **Subject line:** Data hook or question
- **Hook:** 2-3 sentences. The insight, not the summary.
- **Body:** 3-4 paragraphs. Deeper than the blog post. Add context, POV, or a story.
- **CTA:** "Full breakdown on the blog" → link to Tuesday blog post
- **Secondary CTA:** Scorecard or relevant resource

Save to: `outputs/newsletter/newsletter-{date}.md`

#### For Wednesday LinkedIn (standalone):

Write a POV post. No blog link. Designed for comments.
- **Hook:** Provocative data point or contrarian take
- **Body:** 4-6 short paragraphs
- **Close:** End with a question to drive comments
- **No link** — this is an engagement post

Save to: `outputs/linkedin/linkedin-post-wed-pov-{date}.md`

#### Voice rules (apply to ALL content):
- Clinical, practitioner-first, research-backed
- No banned words (see voice-guide.md)
- Arrow bullets (→) for lists in LinkedIn posts
- No emojis. No exclamation marks.
- Max 1-2 em dashes per post
- Every stat cites own research where possible
- Frame as "here's what I'm seeing" not "here's what you're doing wrong"

**Quality gate:** Present all written content to the user for review before proceeding to Step 3.

---

### Step 3: Generate images

#### Blog header images (4):

Run for each blog post:
```bash
python tools/blog_featured_image.py --title "{post title}" --slug "{slug}" --date "{date}" --tag "{PILLAR}"
```

Pillar tags: STRATEGY (Mon), DATA (Tue), SYSTEMS (Thu), LEADERSHIP (Fri)

#### LinkedIn stat images (4 companion + 1 Wednesday):

Run for each LinkedIn companion post:
```bash
python tools/linkedin_post_image.py --stat "{big number}" --caption "{one-line caption}" --slug "{day-slug-date}" --subtext "{optional smaller text}"
```

Pick the strongest stat from each blog post for the LinkedIn image:
- Mon: The most surprising stat from the Strategy post
- Tue: The headline benchmark number from the Data post
- Thu: The key systems finding
- Fri: The leadership insight number

For Wednesday, pick a stat that supports the POV angle.

**Output:** 4 blog header PNGs + 5 LinkedIn stat PNGs

**Quality gate:** Show all images to the user for approval.

---

### Step 4: Publish (blog posts to website)

For each approved blog post, run:
```bash
cd <your-path>
node scripts/publish-post.js --markdown "{path to blog md}" --image "{path to header image}" --slug "{slug}"
```

After publishing, verify:
- [ ] FAQ accordion renders on the live page
- [ ] Meta tags render correctly
- [ ] Internal links work
- [ ] Header image displays

**Note:** Publish each post on its scheduled day (Mon, Tue, Thu, Fri) — not all at once. The skill prepares everything, but publishing is day-by-day.

Alternatively, if the user wants to batch-publish:
- Publish all 4 with `status: scheduled` and the correct `published_at` date
- The website renders based on `published_at`

---

### Step 5: Save LinkedIn and newsletter drafts

LinkedIn posts and the newsletter are not auto-published (no API). Save them ready for manual posting:

- LinkedIn posts: `outputs/linkedin/linkedin-post-{slug}-{date}.md`
- Newsletter: `outputs/newsletter/newsletter-{date}.md`
- Images: `outputs/linkedin/images/{slug}.png`

Tell the user exactly which file to post on which day.

---

## Output Summary

At the end of the pipeline, present:

```
## Week of {date} — Content Package Complete

### Blog Posts (4)
| Day | Pillar | Title | Status | File |
|-----|--------|-------|--------|------|

### LinkedIn Posts (5)
| Day | Type | Hook | Image | File |
|-----|------|------|-------|------|

### Newsletter (1)
| Day | Subject | Blog Link | File |
|-----|---------|-----------|------|

### Images (9)
| Type | Day | File |
|------|-----|------|

### Publishing Schedule
- Mon: Publish blog + post LinkedIn (link in comments)
- Tue: Publish blog + send newsletter + post LinkedIn (link in comments)
- Wed: Post LinkedIn (standalone, no link)
- Thu: Publish blog + post LinkedIn (link in comments)
- Fri: Publish blog + post LinkedIn (link in comments)
```

## Quality Gates

- [ ] Research brief approved before writing
- [ ] All content reviewed before image generation
- [ ] Images approved before publishing
- [ ] Every blog post has: meta title with keyword, meta description with keyword, 5 FAQ questions from PAA, 3+ internal links, 1+ external link
- [ ] Every LinkedIn post has: a companion stat image, a data hook, "link in comments" (except Wednesday)
- [ ] Newsletter has: subject line, blog link, resource CTA
- [ ] No banned words in any content
- [ ] No employer references in any content
- [ ] All stats cite source (own research preferred)

## Scope

- This skill DOES: research, write, generate images, publish blog posts, save LinkedIn/newsletter drafts
- This skill does NOT: post to LinkedIn (manual), send newsletter via Beehiiv (manual), create new research data (use ri-signal-source-method for that)

## Dependencies

- `tools/blog_featured_image.py` — blog header images
- `tools/linkedin_post_image.py` — LinkedIn stat images
- `scripts/publish-post.js` — blog publishing (in gtmsignalstudio-web repo)
- WebSearch — keyword and PAA research
- `knowledge/research-insights.md` — internal data
- `knowledge/voice-guide.md` — voice and style

## Estimated Time

- Step 1 (Research): 10-15 minutes
- Step 2 (Write): 20-30 minutes
- Step 3 (Images): 5 minutes
- Step 4 (Publish): 5 minutes per post
- Step 5 (Save drafts): 2 minutes
- **Total: ~45-60 minutes for a full week of content**
