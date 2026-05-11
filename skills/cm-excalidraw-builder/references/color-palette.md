# Color Palette & Brand Style — GTM Signal Studio

**This is the single source of truth for all colors and brand-specific styles.** To customize diagrams for your own brand, edit this file — everything else in the skill is universal.

---

## Shape Colors (Semantic)

Colors encode meaning, not decoration. Each semantic purpose has a fill/stroke pair.

| Semantic Purpose | Fill | Stroke |
|------------------|------|--------|
| Primary/Neutral | `#07202b` (dark navy) | `#0a3d4f` (deep teal) |
| Secondary | `#0a3d4f` (deep teal) | `#07202b` (dark navy) |
| Accent/Highlight | `#f17021` (signal orange) | `#c45a1a` (dark orange) |
| Start/Trigger | `#fed7aa` (light peach) | `#f17021` (signal orange) |
| End/Success | `#a7f3d0` (light green) | `#047857` (dark green) |
| Warning/Reset | `#fee2e2` (light red) | `#dc2626` (red) |
| Decision | `#fef3c7` (light amber) | `#b45309` (dark amber) |
| AI/LLM | `#ddd6fe` (light violet) | `#6d28d9` (violet) |
| Inactive/Disabled | `#1a3a4a` (muted navy) | `#0a3d4f` (use dashed stroke) |
| Error | `#fecaca` (light red) | `#b91c1c` (dark red) |

**Rule**: Always pair a darker stroke with a lighter fill for contrast.

---

## Text Colors (Hierarchy)

Use color on free-floating text to create visual hierarchy without containers.

| Level | Color | Use For |
|-------|-------|---------|
| Title | `#f17021` (signal orange) | Section headings, major labels |
| Subtitle | `#ffffff` (white) | Subheadings, secondary labels |
| Body/Detail | `#94a3b8` (slate) | Descriptions, annotations, metadata |
| On light fills | `#07202b` (dark navy) | Text inside light-colored shapes |
| On dark fills | `#ffffff` (white) | Text inside dark-colored shapes |
| On orange fills | `#07202b` (dark navy) | Text inside orange shapes |

---

## Evidence Artifact Colors

Used for code snippets, data examples, and other concrete evidence inside technical diagrams.

| Artifact | Background | Text Color |
|----------|-----------|------------|
| Code snippet | `#07202b` (dark navy) | Syntax-colored (language-appropriate) |
| JSON/data example | `#07202b` (dark navy) | `#22c55e` (green) |

---

## Default Stroke & Line Colors

| Element | Color |
|---------|-------|
| Arrows | Use the stroke color of the source element's semantic purpose |
| Structural lines (dividers, trees, timelines) | `#0a3d4f` (deep teal) or `#94a3b8` (slate) |
| Marker dots (fill + stroke) | `#f17021` (signal orange) |

---

## Background

| Property | Value |
|----------|-------|
| Canvas background | `transparent` |

---

## GSS Brand Reference

| Role | Hex | Name |
|------|-----|------|
| Dark background | `#07202b` | Dark Navy |
| Accent | `#f17021` | Signal Orange |
| White | `#ffffff` | White |
| Deep teal | `#0a3d4f` | Deep Teal |
| Gradient | `#f17021` → `#07202b` | Orange to Navy |
| Texture | Noise grain on dark backgrounds | — |
