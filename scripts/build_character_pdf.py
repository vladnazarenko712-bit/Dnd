from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Characters" / "Скиталец" / "Скиталец.pdf"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DV", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DV-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))

NAVY = colors.HexColor("#23364D")
PALE = colors.HexColor("#EEF2F6")
GRID = colors.HexColor("#C9D1DA")
MUTED = colors.HexColor("#596575")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Cover", fontName="DV-Bold", fontSize=22, leading=27, alignment=TA_CENTER, textColor=NAVY, spaceAfter=5*mm))
styles.add(ParagraphStyle(name="Sub", fontName="DV", fontSize=9, leading=13, alignment=TA_CENTER, textColor=MUTED, spaceAfter=4*mm))
styles.add(ParagraphStyle(name="H1ru", fontName="DV-Bold", fontSize=15, leading=19, textColor=NAVY, spaceBefore=4*mm, spaceAfter=2*mm))
styles.add(ParagraphStyle(name="H2ru", fontName="DV-Bold", fontSize=10.5, leading=13, textColor=NAVY, spaceBefore=2.5*mm, spaceAfter=1*mm))
styles.add(ParagraphStyle(name="Bodyru", fontName="DV", fontSize=8.3, leading=11.5, spaceAfter=1.2*mm))
styles.add(ParagraphStyle(name="Smallru", fontName="DV", fontSize=7.1, leading=9.2, textColor=MUTED))
styles.add(ParagraphStyle(name="Cellru", fontName="DV", fontSize=7.5, leading=9.2))
styles.add(ParagraphStyle(name="Headru", fontName="DV-Bold", fontSize=7.5, leading=9.2, textColor=NAVY))

def fmt(s):
    s = escape(s.strip())
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
    return s

def parse_table(block):
    rows = []
    for line in block:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", c or "-") for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return None
    n = max(len(x) for x in rows)
    data = []
    for ri, row in enumerate(rows):
        row += [""] * (n-len(row))
        data.append([Paragraph(fmt(c), styles["Headru"] if ri == 0 else styles["Cellru"]) for c in row])
    widths = [174*mm/n] * n
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),0.35,GRID), ("BACKGROUND",(0,0),(-1,0),PALE),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"), ("LEFTPADDING",(0,0),(-1,-1),5),
        ("RIGHTPADDING",(0,0),(-1,-1),5), ("TOPPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),4)
    ]))
    return t

src = ROOT / "Characters" / "Скиталец" / "Полная карточка.md"
lines = src.read_text(encoding="utf-8").splitlines()
story = []
i = 0
first_title = True
while i < len(lines):
    s = lines[i].strip()
    if not s or s == "---" or s.startswith("title:") or s.startswith("lang:"):
        i += 1
        continue
    if s.startswith("|") and s.endswith("|"):
        block = []
        while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
            block.append(lines[i].strip())
            i += 1
        t = parse_table(block)
        if t:
            story.extend([Spacer(1, 1.5*mm), t, Spacer(1, 1.5*mm)])
        continue
    if s.startswith("# "):
        heading = s[2:].strip()
        if heading in ("История Скитальца", "Поля для заполнения", "Замечания по правилам — проверить с мастером"):
            story.append(PageBreak())
        story.append(Paragraph(fmt(heading), styles["Cover"] if first_title else styles["H1ru"]))
        first_title = False
        i += 1
        continue
    if s.startswith("## "):
        story.append(Paragraph(fmt(s[3:]), styles["H2ru"]))
        i += 1
        continue
    if s.startswith("> "):
        story.append(Paragraph("<i>" + fmt(s[2:]) + "</i>", styles["Bodyru"]))
        i += 1
        continue
    if s.startswith("- "):
        story.append(Paragraph("• " + fmt(s[2:]), styles["Bodyru"]))
        i += 1
        continue
    if re.match(r"^\d+\.\s", s):
        story.append(Paragraph("• " + fmt(re.sub(r"^\d+\.\s*", "", s)), styles["Bodyru"]))
        i += 1
        continue
    para = [s]
    i += 1
    while i < len(lines):
        nxt = lines[i].strip()
        if not nxt or nxt == "---" or nxt.startswith(("#", "|", ">", "- ")) or re.match(r"^\d+\.\s", nxt):
            break
        para.append(nxt)
        i += 1
    story.append(Paragraph(fmt(" ".join(para)), styles["Bodyru"]))

def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(GRID)
    canvas.line(18*mm, 14*mm, w-18*mm, 14*mm)
    canvas.setFont("DV", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 9*mm, "Скиталец • карточка персонажа D&D")
    canvas.drawRightString(w-18*mm, 9*mm, f"Страница {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=15*mm, bottomMargin=20*mm, title="Скиталец — карточка для печати")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Created {OUT} ({OUT.stat().st_size} bytes)")
