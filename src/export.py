"""Export helpers for markdown/PDF artifacts.

Respect docs/constraints.md.
"""

from __future__ import annotations

import re
from pathlib import Path


def _register_pdf_fonts() -> tuple[str, str]:
    """Register a Windows TTF font for stable glyph rendering across viewers."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.fonts import addMapping

    regular_name = "Helvetica"
    bold_name = "Helvetica-Bold"
    candidates = [
        ("AppSans", r"C:\Windows\Fonts\tahoma.ttf", r"C:\Windows\Fonts\tahomabd.ttf"),
        ("AppSans", r"C:\Windows\Fonts\calibri.ttf", r"C:\Windows\Fonts\calibrib.ttf"),
        ("AppSans", r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf"),
        ("AppSans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for family, regular_path, bold_path in candidates:
        try:
            if Path(regular_path).exists():
                if family not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(family, regular_path))
                regular_name = family
                bold_family = family
                if Path(bold_path).exists():
                    bold_family = f"{family}-Bold"
                    if bold_family not in pdfmetrics.getRegisteredFontNames():
                        pdfmetrics.registerFont(TTFont(bold_family, bold_path))
                bold_name = bold_family
                addMapping(family, 0, 0, regular_name)
                addMapping(family, 1, 0, bold_name)
                addMapping(family, 0, 1, regular_name)
                addMapping(family, 1, 1, bold_name)
                break
        except Exception:
            continue
    return regular_name, bold_name


def _build_md_story(md_text: str):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Preformatted, Spacer

    def sanitize(text: str) -> str:
        replacements = {
            "\u2014": "-",
            "\u2013": "-",
            "\u2019": "'",
            "\u2018": "'",
            "\u201c": '"',
            "\u201d": '"',
            "\u2022": "-",
            "\u00b7": "-",
            "\u00a0": " ",
            "\ufffd": "",
            "\u200b": "",
            "\u200e": "",
            "\u200f": "",
            "\ufeff": "",
        }
        for k, v in replacements.items():
            text = text.replace(k, v)
        # Remove any remaining non-ASCII chars to prevent PDF square-box glyphs.
        text = text.encode("ascii", errors="ignore").decode("ascii")
        return text

    def escape(text: str) -> str:
        return sanitize(str(text)).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def _soften_long_tokens(text: str) -> str:
        # Insert zero-width break opportunities so long URLs/tokens wrap inside the PDF frame.
        def repl(m: re.Match[str]) -> str:
            token = m.group(0)
            # Don't break numbered list markers like "1.)"
            if re.match(r"^\d+\.\)$", token):
                return token
            return re.sub(r"([/\-\._?=&%#:])", lambda x: x.group(1) + "&#8203;", token)
        # Soften URLs and any token containing common break punctuation.
        return re.sub(r"https?://\S+|\S+[\/\-\._?=&%#:]\S+", repl, text)

    def render(text: str) -> str:
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", _soften_long_tokens(escape(text)))

    regular_font, bold_font = _register_pdf_fonts()
    styles = getSampleStyleSheet()
    accent_purple = colors.HexColor("#500C6B")
    dark = colors.HexColor("#12212B")
    if "BodySmall" not in styles:
        styles.add(ParagraphStyle(name="BodySmall", parent=styles["Normal"], fontName=regular_font, fontSize=10, leading=13, splitLongWords=0, breakLongWords=0, wordWrap="LTR"))
    else:
        styles["BodySmall"].fontName = regular_font
        styles["BodySmall"].splitLongWords = 0
        styles["BodySmall"].breakLongWords = 0
        styles["BodySmall"].wordWrap = "LTR"
    if "MdH1" not in styles:
        styles.add(ParagraphStyle(name="MdH1", parent=styles["Heading1"], fontName=bold_font, fontSize=16, leading=20, textColor=dark))
    else:
        styles["MdH1"].fontName = bold_font
        styles["MdH1"].textColor = dark
    if "MdH1Accent" not in styles:
        styles.add(ParagraphStyle(name="MdH1Accent", parent=styles["Heading1"], fontName=bold_font, fontSize=16, leading=20, textColor=accent_purple))
    else:
        styles["MdH1Accent"].fontName = bold_font
        styles["MdH1Accent"].textColor = accent_purple
    if "MdH2" not in styles:
        styles.add(ParagraphStyle(name="MdH2", parent=styles["Heading2"], fontName=bold_font, fontSize=13, leading=16, textColor=accent_purple))
    else:
        styles["MdH2"].fontName = bold_font
        styles["MdH2"].textColor = accent_purple
    if "MdH3" not in styles:
        styles.add(ParagraphStyle(name="MdH3", parent=styles["Normal"], fontName=bold_font, fontSize=11, leading=14, textColor=dark))
    else:
        styles["MdH3"].fontName = bold_font
        styles["MdH3"].textColor = dark
    if "MdBoldLine" not in styles:
        styles.add(ParagraphStyle(name="MdBoldLine", parent=styles["Normal"], fontName=bold_font, fontSize=10, leading=13, textColor=dark))
    else:
        styles["MdBoldLine"].fontName = bold_font

    accent_h1_prefixes = (
        "Your Next-Cycle Care Plan:",
        "Your Own Care Plan: Planning Cues",
        "Insta Talk session",
        "Personal reflection checklist",
        "Continuity loop summary",
        "How your AI Discovery Engine works",
        "AI Evidence Log of Insta Talk",
    )

    story = []
    for raw_line in md_text.splitlines():
        line = sanitize(raw_line.rstrip())
        if not line.strip():
            story.append(Spacer(1, 4 * mm))
            continue
        if line.startswith("# "):
            heading = line[2:].strip()
            if heading:
                h1_style = styles["MdH1Accent"] if heading.startswith(accent_h1_prefixes) else styles["MdH1"]
                story.append(Paragraph(render(heading), h1_style))
        elif line.startswith("## "):
            heading = line[3:].strip()
            if heading:
                story.append(Paragraph(render(heading), styles["MdH2"]))
        elif line.startswith("### "):
            heading = line[4:].strip()
            if heading:
                story.append(Paragraph(render(heading), styles["MdH3"]))
        elif line in ("From Urban Company,", "Insta Talk (Next-Cycle Care Plan)", "Insta Talk (Own Care Plan)"):
            story.append(Paragraph(render(line), styles["MdBoldLine"]))
        elif line.startswith("|"):
            story.append(Preformatted(line, styles["BodySmall"]))
        elif line.startswith("- "):
            story.append(Paragraph("- " + render(line[2:].strip()), styles["BodySmall"]))
        elif re.match(r"^\d+\.\)\s", line):
            story.append(Paragraph(render(line), styles["BodySmall"]))
        else:
            story.append(Paragraph(render(line), styles["BodySmall"]))
    if not story:
        story.append(Paragraph("Empty document", styles["Normal"]))
    return story


def md_to_pdf_bytes(md_text: str) -> bytes:
    """Render markdown-like text to PDF bytes (ephemeral-disk friendly)."""
    try:
        from io import BytesIO
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate
    except Exception as e:  # pragma: no cover
        raise RuntimeError(
            "reportlab is required for PDF export. Install requirements.txt or use MD export."
        ) from e

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )
    doc.build(_build_md_story(md_text))
    return buf.getvalue()


def md_to_pdf(md_text: str, out_path: str | Path) -> Path:
    """Write a simple PDF from markdown-like text.

    This is a lightweight renderer for evidence logs; deck PDF uses src/deck.py.
    """
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(md_to_pdf_bytes(md_text))
    return out