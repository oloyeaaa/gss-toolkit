"""
Tool: proposal_pdf
Purpose: Convert a proposal markdown file into a branded PDF.
Inputs: input_path (str), output_path (str)
Dependencies: reportlab
"""

import sys
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

NAVY = HexColor("#1a1a2e")
ORANGE = HexColor("#e67e22")
DGRAY = HexColor("#2c2c2c")
MGRAY = HexColor("#666666")
LGRAY = HexColor("#f5f5f5")
WHITE = HexColor("#ffffff")


def get_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("CT", parent=styles["Title"], fontSize=26, textColor=NAVY, spaceAfter=4*mm, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle("CS", parent=styles["Normal"], fontSize=13, textColor=ORANGE, spaceAfter=2*mm))
    styles.add(ParagraphStyle("CM", parent=styles["Normal"], fontSize=10, textColor=MGRAY, spaceAfter=1.5*mm))
    styles.add(ParagraphStyle("H1", parent=styles["Heading2"], fontSize=15, textColor=NAVY, spaceBefore=6*mm, spaceAfter=3*mm, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle("H2", parent=styles["Heading3"], fontSize=11, textColor=ORANGE, spaceBefore=3*mm, spaceAfter=2*mm, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle("B", parent=styles["Normal"], fontSize=10, textColor=DGRAY, spaceAfter=2*mm, leading=14))
    styles.add(ParagraphStyle("BL", parent=styles["Normal"], fontSize=10, textColor=DGRAY, spaceAfter=1.5*mm, leading=14, leftIndent=6*mm))
    styles.add(ParagraphStyle("SM", parent=styles["Normal"], fontSize=9, textColor=MGRAY, spaceAfter=1*mm, leading=12))
    return styles


_doc_type = "Document"
_doc_author = "Oloye Adeosun"

def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MGRAY)
    canvas.drawCentredString(A4[0] / 2, 15*mm, f"{_doc_author} | {_doc_type} | Page {doc.page}")
    canvas.setStrokeColor(ORANGE)
    canvas.setLineWidth(2)
    canvas.line(15*mm, A4[1] - 12*mm, A4[0] - 15*mm, A4[1] - 12*mm)
    canvas.restoreState()


def clean_md(line):
    if not line.strip():
        return None
    l = line.strip()
    if l.startswith("---"):
        return None
    l = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", l)
    l = re.sub(r"\*(.+?)\*", r"<i>\1</i>", l)
    l = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", l)
    l = l.replace("&", "&amp;")
    # Fix double-escaped ampersands
    l = l.replace("&amp;amp;", "&amp;")
    return l


def parse_sections(md):
    sections = []
    current_heading = None
    current_lines = []
    title = ""
    subtitle = ""

    for line in md.split("\n"):
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            # Try to split title
            if " — " in title:
                parts = title.split(" — ", 1)
                title = parts[0].strip()
                subtitle = parts[1].strip()
        elif line.startswith("## "):
            if current_heading:
                sections.append((current_heading, "\n".join(current_lines)))
            current_heading = line[3:].strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_heading:
        sections.append((current_heading, "\n".join(current_lines)))

    return title, subtitle, sections


def render_table(rows, styles):
    tdata = []
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row.split("|") if c.strip()]
        if i == 0:
            tdata.append([Paragraph(f"<b>{c}</b>", styles["SM"]) for c in cells])
        else:
            cleaned = [re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", c) for c in cells]
            tdata.append([Paragraph(c, styles["SM"]) for c in cleaned])

    if not tdata:
        return None

    ncols = len(tdata[0])
    col_w = 160 * mm / ncols
    t = Table(tdata, colWidths=[col_w] * ncols)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LGRAY]),
        ("GRID", (0, 0), (-1, -1), 0.5, MGRAY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def build_pdf(input_path, output_path, doc_type=None, author=None):
    global _doc_type, _doc_author

    with open(input_path, "r", encoding="utf-8") as f:
        md = f.read()

    # Strip frontmatter
    md = re.sub(r"^---[\s\S]*?---\s*\n", "", md)

    title, subtitle, sections = parse_sections(md)
    styles = get_styles()

    # Set doc type from flag, or derive from title
    _doc_type = doc_type or title or "Document"
    if author:
        _doc_author = author

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=25*mm
    )
    story = []

    # Cover page
    story.append(Spacer(1, 30*mm))
    story.append(Paragraph(_doc_type.upper(), styles["CS"]))
    story.append(Paragraph(title or "Document", styles["CT"]))
    if subtitle:
        story.append(Paragraph(subtitle, styles["CT"]))
    story.append(HRFlowable(width="50%", color=ORANGE, thickness=2))
    story.append(Spacer(1, 8*mm))

    # Extract meta from first section or hardcode
    story.append(Paragraph("Prepared by: Oloye Adeosun", styles["CM"]))
    story.append(PageBreak())

    # Render each section
    for heading, content in sections:
        story.append(Paragraph(heading, styles["H1"]))

        lines = content.split("\n")
        table_rows = []
        in_table = False

        for line in lines:
            stripped = line.strip()

            if not stripped:
                # Flush table if we were in one
                if in_table and table_rows:
                    t = render_table(table_rows, styles)
                    if t:
                        story.append(t)
                        story.append(Spacer(1, 2*mm))
                    table_rows = []
                    in_table = False
                continue

            # Table separator row
            if re.match(r"^\|[\s\-:]+\|", stripped):
                continue

            # Table row (must have pipes but not be a heading)
            if "|" in stripped and not re.match(r"^#{1,6}\s", stripped):
                in_table = True
                table_rows.append(stripped)
                continue

            # Code block markers — skip the ``` lines
            if stripped.startswith("```"):
                continue

            # H4+ headings (####, #####)
            h4_match = re.match(r"^#{4,6}\s+(.+)", stripped)
            if h4_match:
                c = clean_md(h4_match.group(1))
                if c:
                    story.append(Paragraph(c, styles["H2"]))
                continue

            # H3 heading
            if stripped.startswith("### "):
                c = clean_md(stripped[4:])
                if c:
                    story.append(Paragraph(c, styles["H2"]))
                continue

            # Bullet
            if stripped.startswith("- ") or stripped.startswith("* "):
                c = clean_md(stripped[2:])
                if c:
                    story.append(Paragraph("\u2022 " + c, styles["BL"]))
                continue

            # Numbered list
            m = re.match(r"^(\d+)\.\s+(.+)", stripped)
            if m:
                c = clean_md(m.group(2))
                if c:
                    story.append(Paragraph(m.group(1) + ". " + c, styles["BL"]))
                continue

            # Regular paragraph
            c = clean_md(stripped)
            if c:
                story.append(Paragraph(c, styles["B"]))

        # Flush remaining table
        if table_rows:
            t = render_table(table_rows, styles)
            if t:
                story.append(t)
                story.append(Spacer(1, 2*mm))

    # Footer note
    story.append(Spacer(1, 8*mm))
    story.append(HRFlowable(width="100%", color=ORANGE, thickness=1))

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    print(f"PDF generated: {output_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Convert markdown to branded PDF")
    parser.add_argument("input", help="Input markdown file")
    parser.add_argument("output", nargs="?", help="Output PDF file (defaults to input with .pdf)")
    parser.add_argument("--type", default=None, help="Document type for cover and footer (e.g. 'Playbook', 'Proposal', 'Report')")
    parser.add_argument("--author", default="Oloye Adeosun", help="Author name for footer")
    args = parser.parse_args()

    out = args.output or args.input.replace(".md", ".pdf")
    build_pdf(args.input, out, doc_type=args.type, author=args.author)
