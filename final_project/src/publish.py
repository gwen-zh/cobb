"""Build the course report from its Markdown text and scientific figures."""
from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

from matplotlib import get_data_path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from settings import RESULTS, ROOT


INK = colors.HexColor("#192e41")
TEAL = colors.HexColor("#10695f")
MUTED = colors.HexColor("#516679")
RULE = colors.HexColor("#d5e1e6")
PALE = colors.HexColor("#f0f7f7")
WHITE = colors.white
AUTHORS = "Yu-Hsin Chen, Ziyi Huang, and Wenxin Zhang"
TITLE = "When Do Structural Features Complement Protein Language Models in Predicting Mutational Effects?"


def register_fonts() -> None:
    target = Path("/usr/share/fonts/truetype/lato")
    sources = {"Paper": "Regular", "PaperBold": "Bold", "PaperItalic": "Italic", "PaperBoldItalic": "BoldItalic"}
    use_lato = all((target / f"Lato-{variant}.ttf").is_file() for variant in sources.values())
    for name, style in sources.items():
        if use_lato:
            path = target / f"Lato-{style}.ttf"
        else:
            suffix = {"Regular": "", "Bold": "-Bold", "Italic": "-Oblique", "BoldItalic": "-BoldOblique"}[style]
            path = Path(get_data_path()) / "fonts" / "ttf" / f"DejaVuSans{suffix}.ttf"
        pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily("Paper", normal="Paper", bold="PaperBold", italic="PaperItalic", boldItalic="PaperBoldItalic")


def rich(text: str) -> str:
    text = escape(text.strip())
    text = re.sub(r"\[([^\[\]]+)\]\((https://[^\s)]+)\)", r'<link href="\2" color="#10695f">\1</link>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)


def style(name: str, size: float, leading: float, *, font="Paper", color=INK, after=0, before=0):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=leading, textColor=color,
                          spaceAfter=after, spaceBefore=before, keepWithNext=name in {"title", "h1", "h2"})


def paper_header(pdf, doc) -> None:
    width, height = letter
    pdf.setStrokeColor(RULE)
    pdf.line(53, height - 44, width - 53, height - 44)
    pdf.setFillColor(TEAL)
    pdf.setFont("PaperBold", 8)
    pdf.drawString(53, height - 35, "COBB 2035   /   STRUCTURE AND MUTATIONAL EFFECTS")
    pdf.setFillColor(MUTED)
    pdf.setFont("Paper", 8)
    pdf.drawString(53, 31, "Chen, Huang, and Zhang")
    pdf.drawRightString(width - 53, 31, str(doc.page))


def paper_figure(source: str, caption: str, caption_style):
    path = ROOT / source
    file = ImageReader(str(path))
    width, height = file.getSize()
    max_height = {"fig01": 184, "fig02": 211, "fig03": 142, "fig04": 176, "fig05": 153}
    scale = min(498 / width, max_height[path.name[:5]] / height)
    panel = Image(str(path), width=width * scale, height=height * scale, hAlign="CENTER")
    return KeepTogether([Spacer(1, 3), panel, Spacer(1, 3), Paragraph(rich(caption), caption_style)])


def paper_table(chunk: str, cell_style):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")]
            for i, line in enumerate(chunk.splitlines()) if i != 1]
    cells = [[Paragraph(rich(cell), cell_style if i else style("tablehead", 9.1, 10.7, font="PaperBold", color=WHITE))
              for cell in row] for i, row in enumerate(rows)]
    table = Table(cells, colWidths=[97, 106, 89, 92, 112], hAlign="LEFT", repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALE, WHITE]),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("TOPPADDING", (0, 0), (-1, -1), 6),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                               ("LINEBELOW", (0, -1), (-1, -1), 0.5, RULE)]))
    return table


def build_report() -> None:
    destination = RESULTS / "final_report.pdf"
    document = SimpleDocTemplate(str(destination), pagesize=letter, leftMargin=53, rightMargin=53,
                                 topMargin=62, bottomMargin=49, title=TITLE, author=AUTHORS)
    styles = {"title": style("title", 26, 30.5, font="PaperBold", after=10),
              "author": style("author", 10.2, 15, color=TEAL, after=10),
              "h1": style("h1", 15.7, 19, font="PaperBold", color=TEAL, before=8, after=6),
              "h2": style("h2", 11.6, 14.2, font="PaperBold", before=6, after=5),
              "body": style("body", 10.3, 13.5, after=7),
              "caption": style("caption", 8.55, 11.4, color=MUTED, after=6),
              "reference": style("reference", 8.45, 10.6, after=2),
              "cell": style("cell", 9.1, 10.7)}
    story = []
    for chunk in re.split(r"\n\s*\n", (ROOT / "REPORT.md").read_text().strip()):
        if chunk == "<!-- pagebreak -->":
            story.append(PageBreak())
            continue
        if chunk.startswith("|"):
            story.append(paper_table(chunk, styles["cell"]))
            continue
        if match := re.fullmatch(r"!\[(.*)\]\(([^()]+)\)", chunk):
            story.append(paper_figure(match[2], match[1], styles["caption"]))
            continue
        if re.match(r"^1\. ", chunk):
            story.extend(Paragraph(rich(line), styles["reference"]) for line in chunk.splitlines())
            continue
        role, text = "body", chunk
        if chunk.startswith(("# ", "## ", "### ")):
            level, text = chunk.split(" ", 1)
            role = {"#": "title", "##": "h1", "###": "h2"}[level]
        elif chunk.startswith(AUTHORS):
            role = "author"
        story.append(Paragraph(rich(text), styles[role]))
    document.build(story, onFirstPage=paper_header, onLaterPages=paper_header)
    print(f"Wrote {destination}")


def main() -> None:
    register_fonts()
    build_report()


if __name__ == "__main__":
    main()
