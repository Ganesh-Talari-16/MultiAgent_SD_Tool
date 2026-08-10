import io
import re
import html
from typing import List
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Preformatted
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def clean_markdown_text(text: str) -> str:
    """Helper to convert Markdown inline formatting to ReportLab Paragraph HTML safely."""
    code_placeholders = {}

    def extract_code(match):
        idx = len(code_placeholders)
        key = f"__CODE_PH_{idx}__"
        code_content = match.group(1)
        escaped_code = html.escape(code_content)
        code_placeholders[key] = f'<font face="Courier" color="#c7254e" bgcolor="#f9f2f4">&nbsp;{escaped_code}&nbsp;</font>'
        return key

    # 1. Extract inline code blocks first to protect internal underscores/asterisks
    text = re.sub(r'`(.*?)`', extract_code, text)

    # 2. Escape HTML on non-code text
    text = html.escape(text)

    # 3. Convert bold **text** to <b>text</b>
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)

    # 4. Convert italic *text* or _text_
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    text = re.sub(r'\b_([^_]+)_\b', r'<i>\1</i>', text)

    # 5. Restore inline code placeholders
    for key, val in code_placeholders.items():
        text = text.replace(key, val)

    return text

def safe_paragraph(html_text: str, raw_text: str, style: ParagraphStyle) -> Paragraph:
    """Safely creates a ReportLab Paragraph, falling back to plain text if XML parsing fails."""
    try:
        return Paragraph(html_text, style)
    except Exception:
        return Paragraph(html.escape(raw_text), style)

def generate_pdf_report(title: str, full_markdown_report: str) -> bytes:
    """
    Generates a beautifully styled PDF document from markdown text using ReportLab.
    Returns bytes of the PDF file.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom White & Imperial Gold Luxury Palette
    PRIMARY_COLOR = colors.HexColor("#795210")   # Deep Imperial Gold / Bronze
    ACCENT_COLOR = colors.HexColor("#B8860B")    # Rich Metallic Gold
    TEXT_COLOR = colors.HexColor("#2A241B")      # Warm Dark Obsidian Text
    BG_CODE_COLOR = colors.HexColor("#FAF7F2")   # Ivory Porcelain Background
    BORDER_CODE = colors.HexColor("#E5D5B5")     # Gold Border Accent

    # Define Custom Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=PRIMARY_COLOR,
        spaceAfter=15
    )
    
    h1_style = ParagraphStyle(
        'Header1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=ACCENT_COLOR,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Header2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=PRIMARY_COLOR,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        'Header3',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=PRIMARY_COLOR,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=TEXT_COLOR,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=15,
        spaceAfter=3
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        fontName='Courier',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0F172A"),
        backColor=BG_CODE_COLOR,
        borderColor=BORDER_CODE,
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=6,
        spaceAfter=8
    )

    story = []

    # Cover / Header Title block
    story.append(safe_paragraph(html.escape(title), title, title_style))
    story.append(safe_paragraph("<font color='#64748B'>Multi-Agent AI Software Development Team Project Report</font>", "Multi-Agent AI Software Development Team Project Report", body_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT_COLOR, spaceAfter=15, spaceBefore=0))

    # Parse Markdown into flowables
    lines = full_markdown_report.split('\n')
    in_code_block = False
    code_buffer = []

    for line in lines:
        stripped = line.rstrip()

        # Handle Code Blocks
        if stripped.startswith("```"):
            if in_code_block:
                # Close code block
                code_text = "\n".join(code_buffer)
                story.append(Preformatted(code_text, code_style))
                code_buffer = []
                in_code_block = False
            else:
                in_code_block = True
                code_buffer = []
            continue

        if in_code_block:
            code_buffer.append(line)
            continue

        # Skip empty lines
        if not stripped:
            story.append(Spacer(1, 4))
            continue

        # Headings
        if stripped.startswith("# "):
            clean_t = clean_markdown_text(stripped[2:])
            story.append(safe_paragraph(clean_t, stripped[2:], h1_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_CODE, spaceAfter=8, spaceBefore=2))
        elif stripped.startswith("## "):
            clean_t = clean_markdown_text(stripped[3:])
            story.append(safe_paragraph(clean_t, stripped[3:], h2_style))
        elif stripped.startswith("### "):
            clean_t = clean_markdown_text(stripped[4:])
            story.append(safe_paragraph(clean_t, stripped[4:], h3_style))
        elif stripped.startswith("- ") or stripped.startswith("* "):
            clean_t = clean_markdown_text(stripped[2:])
            story.append(safe_paragraph(f"• {clean_t}", stripped[2:], bullet_style))
        elif re.match(r'^\d+\.\s', stripped):
            clean_t = clean_markdown_text(re.sub(r'^\d+\.\s', '', stripped))
            num_match = re.match(r'^(\d+\.)\s', stripped)
            prefix = num_match.group(1) if num_match else "•"
            story.append(safe_paragraph(f"<b>{prefix}</b> {clean_t}", stripped, bullet_style))
        else:
            clean_t = clean_markdown_text(stripped)
            story.append(safe_paragraph(clean_t, stripped, body_style))

    # Build PDF
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
