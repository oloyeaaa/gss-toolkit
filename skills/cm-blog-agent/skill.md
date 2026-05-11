---
name: blog-agent
description: >
  Run the full blog post pipeline: research, write, generate header image,
  format for publishing, and save outputs locally. Triggers on: "run blog",
  "blog pipeline", "blog agent", "write a blog post", or /blog-agent.
  Orchestrates blog-writer and infographic-builder skills with Perplexity
  research, AEO optimization, schema markup, and Google Drive upload.
---

# Blog Agent Launcher

## Goal

Launch the full blog post production pipeline by loading and executing the blog-agent and blog-routine.

## Required Context

Load these files in order:

1. `agents/blog/agent.md` — Agent definition (scope, process, quality gates)
2. `agents/blog/routine.md` — Step-by-step execution process
3. `departments/content-media/references/aeo-guide.md` — AEO structure and schema templates
4. `departments/content-media/references/blog-structure.md` — Blog format and title formulas
5. `knowledge/signal-types.md` — Topic classification

## Instructions

When this skill is triggered:

1. Read `agents/blog/agent.md` for the full agent definition
2. Read `agents/blog/routine.md` for the step-by-step process
3. Follow the routine steps exactly as defined:
   - Step 1: Validate inputs (topic required, classify type A/B/C/D)
   - Step 2: Research via `departments/research-intelligence/tools/perplexity_research.py` (Perplexity Sonar API)
   - Step 3: Write blog via blog-writer skill (pass research brief)
   - Step 4: Generate featured image via `departments/content-media/tools/blog_featured_image.py` (1200x630 branded) or fallback to infographic-builder skill
   - Step 5: Present draft for human review (FAQ section with 3-5 questions is MANDATORY. Do not proceed to review without FAQs.)
   - Step 6: Save outputs to `outputs/`
   - Step 7: Format to HTML via `agents/blog/tools/markdown_to_blog_html.py`
   - Step 8: Upload to Google Drive via `departments/product-engineering/tools/google_drive_upload.py`
   - Step 9: Log execution

Do NOT duplicate the agent or routine logic in this file. This is a launcher only.

## Topic Category (MANDATORY)

Every blog post must be assigned to one of two pillar topics on the website:
- **Enterprise Marketing** (/topics/enterprise-marketing) — frameworks, systems, GTM strategy, leadership, pipeline, outreach
- **AI Visibility** (/topics/ai-visibility) — AI citations, benchmarks, scanner methodology, AI search, visibility scores

Pass the assigned category to the blog-writer skill. It determines the `--category` flag when publishing via `publish-post.js`.

## Content Funnel Rule

Blog CTAs drive to newsletter (primary) and resources (secondary). End-of-post can link to /ai-visibility-audit. Never to Calendly. No price on CTA buttons.

## Rules

1. Always load the agent and routine files before executing
2. Never skip the human review step (Step 5)
3. If any API key is missing, inform the user which key is needed and where to set it (config/.env)
4. If the Perplexity API fails, ask the user to provide research manually — do not block the entire pipeline
5. If image generation fails, proceed without the header image — log the failure
6. Save all outputs before logging execution
7. Always generate the header image as part of the pipeline — do not skip it. Preferred: `departments/content-media/tools/blog_featured_image.py`. Fallback: cm-infographic-builder skill.
8. Blog output naming uses slugs, not issue numbers: blog-{slug}-{date}
9. Before publishing, verify the post has: meta title with primary keyword, meta description with primary keyword, and keywords array for the website metadata export.
10. Before publishing, verify the post contains: at least 3 internal links (to /ai-visibility, /research, a resource page, and /ai-visibility-audit), at least 1 external link (to a credible third-party source), and is linked to its topic cluster/pillar page if one exists.
11. FAQ section with 3-5 questions is MANDATORY. Do not proceed to review without FAQs.
12. After approval, publish using `scripts/publish-post.js` in the website project at `<your-path>`.
