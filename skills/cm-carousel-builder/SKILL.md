---
name: cm-carousel-builder
description: Generate a 6-slide LinkedIn carousel for GSS with Twitter-style headers (avatar + blue tick + handle). Uses Python + Playwright. Triggers on "carousel about", "build a carousel", "linkedin carousel", "carousel for", or /carousel.
---

# Carousel Builder (GSS · LinkedIn · 1080×1350)

Render a LinkedIn carousel from a Markdown spec. Each slide carries a Twitter-style header with the founder's avatar, name, blue verification tick, and handle — making the carousel feel like a series of authority posts.

## When to use

- User asks for a LinkedIn carousel ("carousel about X", "build a carousel from this research", "/carousel")
- User has a research finding, framework, or insight that deserves multi-slide unpacking
- User wants to repurpose a blog post, newsletter, or report into LinkedIn

Do NOT use for: single-image LinkedIn posts (use `cm-infographic-builder`), text-only posts (use `cm-linkedin-creator`).

## Slide types available

| Type | Use for |
|------|---------|
| `cover` | Slide 1 — eyebrow + display headline + sub |
| `stat` | One big number (e.g., "81%") + label + source |
| `text` | Narrative slide — h1 + body paragraph |
| `list` | Arrow-bulleted list (3–5 items) |
| `comparison` | Two-column side-by-side (e.g., bottom 50% vs top 10%) |
| `cta` | Final slide — h1 + body + button + URL |

A standard 6-slide carousel: cover → stat → text → list → comparison → cta.

## How to invoke

1. **Author the spec.** Create a `.md` file with YAML front-matter listing the slides. See [`tools/python/carousel_examples/example-ai-visibility.md`](../../tools/python/carousel_examples/example-ai-visibility.md) for the canonical shape.

2. **Required front-matter:**
   ```yaml
   ---
   title: "<carousel title>"
   slug: <kebab-case>           # optional, derived from title
   author_name: Oloye Adeosun
   author_handle: "@oloye_adeosun"
   avatar: <path/to/avatar.png>  # absolute or relative to repo root
   header_meta: "MAY 2026"       # uppercase mono caption top-right
   end_label: "FOLLOW FOR MORE"  # optional, replaces "SWIPE →" on last slide

   slides:
     - type: cover
       eyebrow: "..."
       headline: "..."
       sub: "..."
     # ... 5 more
   ---
   ```

3. **Run the engine:**
   ```bash
   python tools/python/carousel_builder.py path/to/spec.md
   ```

4. **Output:**
   - `outputs/carousels/<date>_<slug>/slide-01.png` … `slide-06.png` (1080×1350 @ 2x)
   - `outputs/carousels/<date>_<slug>/preview.html` — view all slides at once
   - `outputs/carousels/<date>_<slug>/carousel.pdf` — upload directly to LinkedIn

## Design rules baked in

- **Brand:** GSS (navy `#07202b`, orange `#f17021`, Roboto Mono + Montserrat)
- **Format:** 1080×1350 (LinkedIn 4:5 carousel spec) at 2× pixel density
- **Header on every slide:** avatar (72px circle) + name + blue tick SVG + handle + page meta
- **Footer on every slide:** page indicator (`01 / 06`) + "SWIPE →" or end label
- **Texture:** subtle noise grain on dark surfaces (4% opacity)
- **No emojis. No drop shadows. No stock photo.** Per `brand-guidelines.md`.

## Authoring guidance for Claude

When the user asks for a carousel:

1. Confirm the **single insight** the carousel will land. One carousel = one idea.
2. Draft the spec following the 6-slide arc: hook → proof → pattern → mechanism → contrast → CTA.
3. Headlines on `cover` and `stat` should be ≤ 6 words. The number on `stat` should be 2–4 chars max ("81%", "28.7").
4. Body text on `text` slides: 2–3 sentences max. Every word earns its place.
5. `list` items: parallel construction, ≤ 14 words each.
6. `comparison` left value should always be the worse / status-quo side; right (`vs-good`) is the brand's case.
7. `cta` URL must be real. Default: `score.gtmsignalstudio.com`.

## Adjacent

- Tokens live at `brands/gss/system/tokens.css` and `tokens.json` (this skill inlines them in the base template for headless render reliability — sync if tokens change).
- Templates: `tools/python/carousel_templates/`
- Example spec: `tools/python/carousel_examples/example-ai-visibility.md`
