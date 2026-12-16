from pathlib import Path
import re, html
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Characters" / "Скиталец" / "Полная карточка.md"
OUTPUT = ROOT / "Characters" / "Скиталец" / "Скиталец.pdf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
pdfmetrics.registerFont(TTFont("DV", FONT))
navy = colors.HexColor("#23364D")
muted = colors.HexColor("#5D6875")
pale = colors.HexColor("#EEF2F6")
grid = colors.HexColor("#C9D1DA")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleRu", fontName="DV", fontSize=22, leading=27, alignment=TA_CENTER, textColor=navy, spaceAfter=8*mm))
styles.add(ParagraphStyle(name="H1Ru", fontName="DV", fontSize=16, leading=20, textColor=navy, spaceBefore=4*mm, spaceAfter=3*mm))
styles.add(ParagraphStyle(name="H2Ru", fontName="DV", fontSize=11, leading=14, textColor=navy, spaceBefore=3*mm, spaceAfter=1.5*mm))
styles.add(ParagraphStyle(name="BodyRu", fontName="DV", fontSize=8.5, leading=12, spaceAfter=1.5*mm))
styles.add(ParagraphStyle(name="SmallRu", fontName="DV", fontSize=7.2, leading=9.5, textColor=muted))
styles.add(ParagraphStyle(name="CellRu", fontName="DV", fontSize=7.5, leading=9.5))
styles.add(ParagraphStyle(name="CellHeadRu", fontName="DV", fontSize=7.5, leading=9.5, textColor=navy))

def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\\*\\*(.+?)\\*\\*", r"<b>\\1</b>", text)
    text = re.sub(r"\\*(.+?)\\*", r"<i>\\1</i>", text)
    text = text.replace("  ", " ")
    return text

def is_table_line(line):
    return line.strip().startswith("|") and line.strip().endswith("|")

def parse_table(lines):
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", c or "-") for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return None
    n = max(map(len, rows))
    data = []
    for ri, row in enumerate(rows):
        row += [""] * (n-len(row))
        data.append([Paragraph(inline(c), styles["CellHeadRu" if ri == 0 else "CellRu"]) for c in row])
    widths = [170*mm/n] * n
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),0.35,grid), ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5),
        ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("BACKGROUND",(0,0),(-1,0),pale),
    ]))
    return t

lines = SOURCE.read_text(encoding="utf-8").splitlines()
story = []
i = 0
first_h1 = True
while i < len(lines):
    line = lines[i].strip()
    if not line or line == "---" or line.startswith("title:") or line.startswith("lang:"):
        i += 1
        continue
    if line == "---":
        i += 1
        continue
    if is_table_line(line):
        block = []
        while i < len(lines) and is_table_line(lines[i].strip()):
            block.append(lines[i].strip())
            i += 1
        table = parse_table(block)
        if table:
            story.extend([Spacer(1, 2*mm), table, Spacer(1, 2*mm)])
        continue
    if line.startswith("# "):
        heading = line[2:].strip()
        if heading == "История Скитальца":
            story.append(PageBreak())
        elif heading == "Поля для заполнения":
            story.append(PageBreak())
        elif heading == "Замечания по правилам — проверить с мастером":
            story.append(PageBreak())
        story.append(Paragraph(inline(heading), styles["TitleRu"] if first_h1 else styles["H1Ru"]))
        first_h1 = False
        i += 1
        continue
    if line.startswith("## "):
        story.append(Paragraph(inline(line[3:]), styles["H2Ru"]))
        i += 1
        continue
    if line.startswith("> "):
        story.append(Paragraph("<i>" + inline(line[2:]) + "</i>", styles["BodyRu"]))
        i += 1
        continue
    if line.startswith("- ") or re.match(r"^\\d+\\. ", line):
        text = re.sub(r"^(?:- |\\d+\\. )", "", line)
        story.append(Paragraph("• " + inline(text), styles["BodyRu"]))
        i += 1
        continue
    paragraph = [line]
    i += 1
    while i < len(lines):
        nxt = lines[i].strip()
        if not nxt or nxt.startswith("#") or nxt.startswith("- ") or nxt.startswith("> ") or is_table_line(nxt) or nxt == "---" or re.match(r"^\\d+\\. ", nxt):
            break
        paragraph.append(nxt)
        i += 1
    story.append(Paragraph(inline(" ".join(paragraph)), styles["BodyRu"]))

def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(grid)
    canvas.line(17*mm, 14*mm, w-17*mm, 14*mm)
    canvas.setFont("DV", 7)
    canvas.setFillColor(muted)
    canvas.drawString(17*mm, 9*mm, "Скиталец • сводная карточка D&D")
    canvas.drawRightString(w-17*mm, 9*mm, f"Страница {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=20*mm, title="Скиталец — полная карточка для печати")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Created {OUTPUT} ({OUTPUT.stat().st_size} bytes)")
