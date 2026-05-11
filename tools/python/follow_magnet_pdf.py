"""
Tool: follow_magnet_pdf
Purpose: Convert a follow magnet markdown guide into a branded PDF
Inputs: input_path (str), output_path (str)
Dependencies: reportlab
"""

import sys
import re
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Preformatted
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus.doctemplate import BaseDocTemplate, PageTemplate, Frame

# Brand colours
NAVY = HexColor("#1a1a2e")
ORANGE = HexColor("#e67e22")
DARK_GRAY = HexColor("#2c2c2c")
MED_GRAY = HexColor("#666666")
LIGHT_GRAY = HexColor("#f5f5f5")
WHITE = HexColor("#ffffff")
CODE_BG = HexColor("#f0f0f0")


def get_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "CoverTitle", parent=styles["Title"],
        fontSize=32, textColor=NAVY, spaceAfter=6*mm,
        fontName="Helvetica-Bold", leading=38
    ))
    styles.add(ParagraphStyle(
        "CoverSubtitle", parent=styles["Normal"],
        fontSize=14, textColor=ORANGE, spaceAfter=3*mm,
        fontName="Helvetica"
    ))
    styles.add(ParagraphStyle(
        "CoverAuthor", parent=styles["Normal"],
        fontSize=11, textColor=MED_GRAY, spaceAfter=2*mm,
        fontName="Helvetica"
    ))
    styles.add(ParagraphStyle(
        "SectionHead", parent=styles["Heading1"],
        fontSize=18, textColor=NAVY, spaceBefore=8*mm, spaceAfter=4*mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "SubHead", parent=styles["Heading2"],
        fontSize=13, textColor=DARK_GRAY, spaceBefore=5*mm, spaceAfter=2*mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "BodyText2", parent=styles["Normal"],
        fontSize=10, textColor=DARK_GRAY, spaceAfter=2*mm,
        fontName="Helvetica", leading=14
    ))
    styles.add(ParagraphStyle(
        "BulletText", parent=styles["Normal"],
        fontSize=10, textColor=DARK_GRAY, spaceAfter=1.5*mm,
        fontName="Helvetica", leading=14, leftIndent=10*mm
    ))
    styles.add(ParagraphStyle(
        "CodeBlock", parent=styles["Normal"],
        fontSize=8.5, textColor=DARK_GRAY, spaceAfter=3*mm,
        fontName="Courier", leading=11, leftIndent=5*mm,
        backColor=CODE_BG, borderPadding=3*mm
    ))
    styles.add(ParagraphStyle(
        "Quote", parent=styles["Normal"],
        fontSize=11, textColor=ORANGE, spaceAfter=3*mm, spaceBefore=3*mm,
        fontName="Helvetica-Oblique", leftIndent=10*mm, leading=15
    ))
    styles.add(ParagraphStyle(
        "Footer", parent=styles["Normal"],
        fontSize=8, textColor=MED_GRAY, fontName="Helvetica"
    ))
    return styles


class GuidePDF(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        page_w, page_h = A4
        margin = 20*mm
        frame = Frame(margin, margin, page_w - 2*margin, page_h - 2*margin,
                      id='main', showBoundary=0)
        self.addPageTemplates([
            PageTemplate(id='main', frames=[frame], onPage=self._draw_page)
        ])

    def _draw_page(self, canvas, doc):
        page_w, page_h = A4
        # Top accent bar
        canvas.setFillColor(NAVY)
        canvas.rect(0, page_h - 8*mm, page_w, 8*mm, fill=1, stroke=0)
        canvas.setFillColor(ORANGE)
        canvas.rect(0, page_h - 10*mm, page_w, 2*mm, fill=1, stroke=0)
        # Footer
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MED_GRAY)
        canvas.drawString(20*mm, 10*mm, "gtmsignalstudio.com")
        canvas.drawRightString(page_w - 20*mm, 10*mm, f"Page {doc.page}")


def parse_markdown(md_text, styles):
    """Parse markdown into reportlab flowables."""
    elements = []
    lines = md_text.split('\n')
    i = 0
    in_code_block = False
    code_lines = []

    while i < len(lines):
        line = lines[i]

        # Code block handling
        if line.strip().startswith('```'):
            if in_code_block:
                # End code block
                code_text = '\n'.join(code_lines)
                # Escape XML entities
                code_text = code_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                elements.append(Paragraph(code_text.replace('\n', '<br/>'), styles["CodeBlock"]))
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Skip empty lines
        if not line.strip():
            elements.append(Spacer(1, 2*mm))
            i += 1
            continue

        # Horizontal rule
        if line.strip() == '---':
            elements.append(Spacer(1, 2*mm))
            elements.append(HRFlowable(width="100%", thickness=1, color=ORANGE))
            elements.append(Spacer(1, 2*mm))
            i += 1
            continue

        # H1
        if line.startswith('# ') and not line.startswith('## '):
            text = line[2:].strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            elements.append(Paragraph(text, styles["CoverTitle"]))
            i += 1
            continue

        # H2
        if line.startswith('## '):
            text = line[3:].strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            elements.append(Paragraph(text, styles["SectionHead"]))
            i += 1
            continue

        # H3
        if line.startswith('### '):
            text = line[4:].strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            elements.append(Paragraph(text, styles["SubHead"]))
            i += 1
            continue

        # Blockquote
        if line.startswith('>'):
            text = line.lstrip('> ').strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            elements.append(Paragraph(text, styles["Quote"]))
            i += 1
            continue

        # Arrow bullet
        if line.strip().startswith('→') or line.strip().startswith('- '):
            prefix = '→ ' if line.strip().startswith('→') else '→ '
            text = line.strip().lstrip('→-').strip()
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            text = re.sub(r'`(.*?)`', r'<font face="Courier" size="9">\1</font>', text)
            elements.append(Paragraph(f"{prefix}{text}", styles["BulletText"]))
            i += 1
            continue

        # Bold line (standalone)
        if line.strip().startswith('**') and line.strip().endswith('**'):
            text = line.strip().strip('*')
            elements.append(Paragraph(f"<b>{text}</b>", styles["BodyText2"]))
            i += 1
            continue

        # Regular paragraph
        text = line.strip()
        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'`(.*?)`', r'<font face="Courier" size="9">\1</font>', text)
        elements.append(Paragraph(text, styles["BodyText2"]))
        i += 1

    return elements


def generate_pdf(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        md_text = f.read()

    styles = get_styles()
    doc = GuidePDF(output_path, pagesize=A4)

    elements = parse_markdown(md_text, styles)
    doc.build(elements)
    print(f"PDF generated: {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python follow_magnet_pdf.py <input.md> <output.pdf>")
        sys.exit(1)
    generate_pdf(sys.argv[1], sys.argv[2])
