# GSS Toolkit

Skills, CLIs, and Chrome extensions used to run [GTM Signal Studio](https://gtmsignalstudio.com).
All built with [Claude Code](https://claude.com/claude-code).

Browse the catalogue on the website: <https://gtmsignalstudio.com/toolkit>

## Install a skill

```bash
# Copy any skill folder into your project's .claude/skills/
git clone https://github.com/oloyeaaa/gss-toolkit
cp -r gss-toolkit/skills/cm-blog-writer ./.claude/skills/
```

Claude Code auto-loads skills from `.claude/skills/`. Trigger by name or by phrase listed in each SKILL.md.

## Run a Python CLI

```bash
cd gss-toolkit/tools/python
pip install -r requirements.txt  # if present
python ai_presence_scanner.py --help
```

## Catalogue

### Business Intelligence

- [`bi-autoresearch`](skills/bi-autoresearch) — Self-improving experiment loop for GSS skills. Generates prompt variants, tests against real metrics, promotes winners. Inspired by Karpathy's autoresearch.
- [`bi-experiment-log`](skills/bi-experiment-log) — Track A/B tests and experiments across outreach, content, and pipeline. Log hypotheses, results, and conclusions. Auto-promotes to knowledge/patterns/ after 3+ confirmations.
- [`bi-pipeline-forecast`](skills/bi-pipeline-forecast) — Data-driven pipeline projection using real conversion rates from GSS outreach data. Calculates expected audits, conversations, and revenue from remaining leads.
- [`bi-weekly-intel`](skills/bi-weekly-intel) — Weekly intelligence brief that analyses outreach, content, and pipeline data from the past 7 days and produces actionable recommendations. Feeds into fo-briefing on Monday mornings.

### Chrome Extension

- [`gmaps-lead-scraper`](extensions/gmaps-lead-scraper) — Chrome extension: gmaps-lead-scraper
- [`linkedin-comment-extension`](extensions/linkedin-comment-extension) — Chrome extension: linkedin-comment-extension
- [`reddit-comment-extension`](extensions/reddit-comment-extension) — Chrome extension: reddit-comment-extension

### Content

- [`blog-agent`](skills/cm-blog-agent) — Run the full blog post pipeline: research, write, generate header image, format for publishing, and save outputs locally.
- [`blog-writer`](skills/cm-blog-writer) — Write research-backed blog posts for gtmsignalstudio.com optimised for both SEO and AEO (AI citation). Includes meta description, internal link suggestions, and a companion LinkedIn teaser post.
- [`cm-carousel-builder`](skills/cm-carousel-builder) — Generate a 6-slide LinkedIn carousel for GSS with Twitter-style headers (avatar + blue tick + handle). Uses Python + Playwright.
- [`cm-saturday-reflection`](skills/cm-saturday-reflection) — Saturday LinkedIn post — personal leadership reflection. The Enterprise Edge pillar. Tech-to-leadership transition, stakeholder management, communication growth, negotiation.
- [`cm-weekly-content`](skills/cm-weekly-content) — Full weekly content production pipeline. Researches keywords and PAA, writes 4 blog posts + 5 LinkedIn posts + 1 newsletter, generates all images, and prepares everything for publishing. One command produces an entire week of content.
- [`copywriter`](skills/cm-copywriter) — Cross-cutting copy optimization skill. Evaluates and improves hooks, titles, subject lines, and CTAs for all content types (blog, newsletter, LinkedIn, YouTube). Generates 3 scored alternatives per element using the 4U+S framework.
- [`excalidraw-builder`](skills/cm-excalidraw-builder) — Use when asked to create a diagram, visual, flowchart, system map, or any Excalidraw output.
- [`expert-copywriter`](skills/cm-expert-copywriter) — Strategic copywriting intelligence for all GSS departments. Produces a Copy Strategy Brief before writing begins — ICP psychology, narrative approach, storytelling patterns, and CTA strategy aligned to the correct funnel lane. Sits above cm-copywriter (which handles tactical scoring at Step 4). This skill operates at Step 2.5 (between research and writing).
- [`infographic-builder`](skills/cm-infographic-builder) — Use when asked to create an infographic, branded image, or visual asset.
- [`linkedin-agent`](skills/cm-linkedin-agent) — Run the full LinkedIn post pipeline: research (if needed), write, generate companion image, and save outputs locally.
- [`linkedin-creator`](skills/cm-linkedin-creator) — Use when asked to write a LinkedIn post, LinkedIn carousel, or any LinkedIn content.
- [`newsletter-agent`](skills/cm-newsletter-agent) — Run the full newsletter pipeline: research, write, generate header image, format for Beehiiv, and save outputs locally.
- [`newsletter-creator`](skills/cm-newsletter-creator) — Use when asked to write a newsletter, Beehiiv content, email newsletter, or "The GTM Signal" issue.
- [`youtube-agent`](skills/cm-youtube-agent) — Run the full YouTube video production pipeline: research (if needed), write script, generate Excalidraw diagram, generate thumbnail, write metadata, and save outputs locally.
- [`youtube-scriptwriter`](skills/cm-youtube-scriptwriter) — Use when asked to write a YouTube video script.

### Founder Ops

- [`fo-accountability`](skills/fo-accountability) — Chief Accountability Officer. Runs a single-priority diagnostic on the business. Reads pipeline, campaigns, content, and sprint state, then delivers ONE action that has the highest probability of moving the business toward revenue today. Calls out avoidance patterns. Biases hard toward outward-facing work.
- [`fo-audit`](skills/fo-audit) — AIOS health check for the GSS workspace. Scores the 4 Cs (Context, Connections, Capabilities, Cadence) out of 100, maps coverage against the 7 tier-1 business domains (revenue, customers, calendar, comms, tasks, meetings, knowledge), surfaces the top 3 leverage gaps, and recommends the single next move. Saves results to founder/audits/ so progress compounds across runs.
- [`fo-briefing`](skills/fo-briefing) — Morning briefing for the GSS founder. Checks Google Calendar, Gmail, Airtable pipeline, Airtable content calendar, and content backlog to produce today's top 3 priorities focused on the current sprint goal.
- [`fo-coordinator`](skills/fo-coordinator) — Strategic coordinator for the GSS founder. Analyzes the current state across pipeline, content, and sprint goals, then recommends the single highest-impact action to take right now. Also handles weekly planning and sprint reviews.
- [`fo-dpo`](skills/fo-dpo) — Data Protection Officer for GTM Signal Studio. Audits data flows, flags GDPR/PECR exposure, advises on compliance, and generates compliance reports.
- [`fo-pipeline-pulse`](skills/fo-pipeline-pulse) — Check the sales pipeline health and surface urgent actions. Scans the Airtable Campaign-Tracker table for leads going cold, overdue follow-ups, stale prospects, and pipeline gaps.
- [`fo-signal-funnel`](skills/fo-signal-funnel) — The Signal Funnel — GSS's lead routing framework. Shows the 3-lane funnel, validates channel routing, and returns the correct CTA for any channel.

### Platform Engineering

- [`script-writer`](skills/pe-script-writer) — Use when a Python tool script needs to be created, updated, or fixed.
- [`website-agent`](skills/pe-website-agent) — Manage content for the GTM Signal Studio website (gtmsignalstudio.com). Write blog posts, update page copy, and run SEO audits.

### Python CLI

- [`accessibility_correlation`](tools/python/accessibility_correlation.py) — Tool: accessibility_correlation
- [`accessibility_scanner`](tools/python/accessibility_scanner.py) — Tool: accessibility_scanner
- [`ai_presence_report_pdf`](tools/python/ai_presence_report_pdf.py) — Tool: ai_presence_report_pdf
- [`ai_presence_scanner`](tools/python/ai_presence_scanner.py) — Tool: ai_presence_scanner (v2 — multi-API)
- [`batch_ai_scan`](tools/python/batch_ai_scan.py) — Batch AI Presence Scanner — scan multiple companies and output summary.
- [`blog_featured_image`](tools/python/blog_featured_image.py) — Blog Featured Image Generator — GTM Signal Studio
- [`branded_infographic`](tools/python/branded_infographic.py) — Branded Infographic Generator for GTM Signal Studio.
- [`carousel_builder`](tools/python/carousel_builder.py) — GSS Carousel Builder.
- [`follow_magnet_pdf`](tools/python/follow_magnet_pdf.py) — Tool: follow_magnet_pdf
- [`google_drive_upload`](tools/python/google_drive_upload.py) — Tool: google_drive_upload
- [`gtm_audit_pdf`](tools/python/gtm_audit_pdf.py) — Tool: gtm_audit_pdf
- [`linkedin_chart_image`](tools/python/linkedin_chart_image.py) — LinkedIn Chart Image Generator — GTM Signal Studio
- [`linkedin_post_image`](tools/python/linkedin_post_image.py) — LinkedIn Post Image Generator — GTM Signal Studio
- [`martech_report_pdf`](tools/python/martech_report_pdf.py) — Tool: martech_report_pdf
- [`martech_scanner`](tools/python/martech_scanner.py) — Tool: martech_scanner
- [`perplexity_research`](tools/python/perplexity_research.py) — Tool: perplexity_research
- [`proposal_pdf`](tools/python/proposal_pdf.py) — Tool: proposal_pdf
- [`registry_build`](tools/python/registry_build.py) — Tool: registry_build
- [`sync_toolkit`](tools/python/sync_toolkit.py) — sync_toolkit.py — Mirror curated GSS skills + tools into the public gss-toolkit repo
- [`utils`](tools/python/utils.py) — Tool: utils
- [`youtube_transcriber`](tools/python/youtube_transcriber.py) — YouTube Transcriber — Fetches transcript from any YouTube video URL.

### Research

- [`ai-visibility-audit`](skills/ri-ai-presence-audit) — Audit a B2B company's AI visibility across Google AI Mode, Perplexity and ChatGPT. Scores 4 dimensions: AI Citation Presence, Entity Recognition, Content Structure, and Citation Breadth. Produces a scored report (0-100) with a prioritized fix list and PDF.
- [`icp-research-agent`](skills/ri-icp-research-agent) — Research what ICPs are talking about, asking, and struggling with across communities and forums. Produces structured topic bank with sources, dates, angles, and urgency ratings. Pushes to Airtable and feeds content agents. Use when: "research icps", "icp research", "find topics", "what are icps talking about", "topic research", "research agent", or /icp-research-agent.
- [`ri-linkedin-signal`](skills/ri-linkedin-signal) — Scan a LinkedIn profile or company for buying signals, score outreach readiness, and generate a signal-led personalized message. Input a name, company, or LinkedIn URL.
- [`ri-linkedin-signal-report-pdf`](skills/ri-linkedin-signal-report-pdf) — Generate a professional PDF report from the most recent LinkedIn signal scan (single or batch). Produces a branded, client-ready PDF with signal scores, outreach messages, and prioritization dashboard.
- [`ri-linkedin-signals-batch`](skills/ri-linkedin-signals-batch) — Batch scan 5-10 target companies or people for LinkedIn buying signals. Prioritizes who to contact first and generates personalized outreach for the top 3. Input a list of names, companies, or URLs.
- [`ri-martech-audit`](skills/ri-martech-audit) — Scan any website to detect installed marketing tools, score the stack, and generate a branded PDF report.
- [`signal-source-method`](skills/ri-signal-source-method) — Run The Signal Source Method: GSS's 6-step research framework for producing original data that AI platforms cite. Steps: Signal, Scope, Scan, Score, Source, Seed.
- [`signalled-agent`](skills/ri-signalled-agent) — Run the SignalLed lead qualification pipeline: fetch signals from Signalbase API, research via Exa, qualify against ICP, enrich emails via Hunter.io, push to Airtable.

### Sales & Outreach

- [`daily-outreach`](skills/so-daily-outreach) — Guide the daily manual outreach workflow: Google Maps prospecting, AI Mode visibility check, Gmail email. Target: 5 emails/day to local Kent businesses before noon.
- [`so-gtm-audit`](skills/so-gtm-audit) — Run a full Go-To-Market audit on any B2B company website. Single-pass analysis — no sub-agents. Fetches key pages in parallel, scores 6 categories (including AI Visibility), produces a branded report with prioritized action plan.
- [`so-gtm-channels`](skills/so-gtm-channels) — Audit a B2B company's marketing and sales channel mix. Evaluates presence, activity, and effectiveness across all GTM channels including LinkedIn, blog, email, paid ads, SEO, community, and partnerships.
- [`so-gtm-content`](skills/so-gtm-content) — Analyze whether a B2B company's content maps to buyer pain points, funnel stages, and search intent. Evaluates content-market fit, topic coverage, and content strategy effectiveness.
- [`so-gtm-icp`](skills/so-gtm-icp) — Analyze a B2B company's Ideal Customer Profile clarity. Evaluates who they target, how well-defined their ICP is, and whether their messaging aligns with their intended audience.
- [`so-gtm-messaging`](skills/so-gtm-messaging) — Evaluate a B2B company's messaging and positioning. Analyzes value propositions, differentiation, headline clarity, CTA effectiveness, and positioning against established frameworks.
- [`so-gtm-report-pdf`](skills/so-gtm-report-pdf) — Generate a professional PDF report from the most recent GTM audit. Converts the markdown audit report into a branded, client-ready PDF with scoring visuals, findings tables, and action plans.
- [`so-gtm-signals`](skills/so-gtm-signals) — Detect growth, risk, and competitive signals for a B2B company. Analyzes hiring patterns, funding news, tech stack, competitive landscape, and market positioning signals.

## License

MIT. See [LICENSE](LICENSE).

## About

Built by [Oloye Adeosun](https://gtmsignalstudio.com/about). Enterprise marketing practitioner publishing what works.
