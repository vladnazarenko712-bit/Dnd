from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether, HRFlowable
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Characters" / "Скиталец" / "Скиталец.pdf"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DV", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", str(FONT_DIR / "DejaVuSans-Bold.ttf")))

INK = colors.HexColor("#30271F")
BROWN = colors.HexColor("#68472D")
GOLD = colors.HexColor("#B18A4A")
PARCHMENT = colors.HexColor("#F4E9D2")
PALE = colors.HexColor("#FBF6EA")
LINE = colors.HexColor("#BDA77F")
MUTED = colors.HexColor("#756B5D")
GREEN = colors.HexColor("#53634A")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Name", fontName="DVB", fontSize=25, leading=29, alignment=TA_CENTER, textColor=INK, spaceAfter=2*mm))
styles.add(ParagraphStyle(name="Sub", fontName="DV", fontSize=9, leading=12, alignment=TA_CENTER, textColor=BROWN))
styles.add(ParagraphStyle(name="Section", fontName="DVB", fontSize=10, leading=12, textColor=colors.white, backColor=BROWN, borderPadding=(4,6,4,6), spaceBefore=2*mm, spaceAfter=2*mm))
styles.add(ParagraphStyle(name="Body", fontName="DV", fontSize=7.6, leading=10.2, textColor=INK, spaceAfter=1.2*mm))
styles.add(ParagraphStyle(name="Small", fontName="DV", fontSize=6.6, leading=8.2, textColor=MUTED))
styles.add(ParagraphStyle(name="Tiny", fontName="DV", fontSize=6, leading=7.4, textColor=MUTED))
styles.add(ParagraphStyle(name="Cell", fontName="DV", fontSize=7.2, leading=8.8, textColor=INK))
styles.add(ParagraphStyle(name="CellBold", fontName="DVB", fontSize=7.2, leading=8.8, textColor=INK))
styles.add(ParagraphStyle(name="Stat", fontName="DVB", fontSize=18, leading=20, alignment=TA_CENTER, textColor=INK))
styles.add(ParagraphStyle(name="StatLabel", fontName="DVB", fontSize=6.2, leading=7.2, alignment=TA_CENTER, textColor=BROWN))
styles.add(ParagraphStyle(name="Big", fontName="DVB", fontSize=13, leading=15, alignment=TA_CENTER, textColor=INK))
styles.add(ParagraphStyle(name="Story", fontName="DV", fontSize=8, leading=11.2, textColor=INK, spaceAfter=2*mm))
styles.add(ParagraphStyle(name="CenteredSmall", fontName="DV", fontSize=6.5, leading=8, alignment=TA_CENTER, textColor=MUTED))

def P(text, style="Cell"):
    return Paragraph(text, styles[style])

def section(title):
    return Paragraph(title.upper(), styles["Section"])

def panel(data, widths, header=True, font=7):
    t = Table(data, colWidths=widths, hAlign="LEFT", repeatRows=1 if header else 0)
    cmds = [
        ("BOX", (0,0), (-1,-1), 0.7, LINE),
        ("INNERGRID", (0,0), (-1,-1), 0.35, LINE),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("BACKGROUND", (0,0), (-1,-1), PALE),
    ]
    if header:
        cmds += [("BACKGROUND",(0,0),(-1,0),PARCHMENT)]
    t.setStyle(TableStyle(cmds))
    return t

def stat_box(label, value, width):
    t = Table([[P(str(value), "Stat")],[P(label.upper(), "StatLabel")]], colWidths=[width], rowHeights=[9*mm, 7*mm])
    t.setStyle(TableStyle([
        ("BOX",(0,0),(-1,-1),0.9,BROWN),("BACKGROUND",(0,0),(-1,-1),PALE),
        ("LINEBELOW",(0,0),(-1,0),0.5,LINE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2),
        ("TOPPADDING",(0,0),(-1,-1),1),("BOTTOMPADDING",(0,0),(-1,-1),1)
    ]))
    return t

def page_decor(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(PARCHMENT)
    canvas.rect(0, 0, w, h, fill=1, stroke=0)
    canvas.setStrokeColor(BROWN)
    canvas.setLineWidth(1.2)
    canvas.rect(8*mm, 8*mm, w-16*mm, h-16*mm, fill=0, stroke=1)
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(0.45)
    canvas.rect(10*mm, 10*mm, w-20*mm, h-20*mm, fill=0, stroke=1)
    canvas.setFont("DVB", 7)
    canvas.setFillColor(BROWN)
    canvas.drawCentredString(w/2, 12*mm, f"✦  СКИТАЛЕЦ  •  ЛИСТ ПЕРСОНАЖА D&D  •  {doc.page}  ✦")
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=15*mm, leftMargin=15*mm,
                        topMargin=14*mm, bottomMargin=19*mm,
                        title="Скиталец — лист персонажа D&D", author="Character Sheet")
W = A4[0] - 30*mm
story = []

# PAGE 1 — playable character sheet
story += [Spacer(1, 1*mm), P("СКИТАЛЕЦ", "Name"),
          P("ЭЛЬФ  •  СЛЕДОПЫТ 1 УРОВНЯ  •  ПРЕСТУПНИК", "Sub"),
          Spacer(1, 3*mm)]
identity = [
    [P("<b>КЛАСС И УРОВЕНЬ</b><br/>Следопыт 1", "Cell"),
     P("<b>ПРЕДЫСТОРИЯ</b><br/>Преступник", "Cell"),
     P("<b>РАСА</b><br/>Эльф", "Cell"),
     P("<b>МИРОВОЗЗРЕНИЕ</b><br/>Хаотично-злой", "Cell")],
    [P("<b>БОНУС МАСТЕРСТВА</b><br/>+2", "Cell"),
     P("<b>ОПЫТ</b><br/>Не указан", "Cell"),
     P("<b>РАЗМЕР</b><br/>Средний", "Cell"),
     P("<b>СКОРОСТЬ</b><br/>35 футов", "Cell")]
]
story += [panel(identity, [W*.29,W*.25,W*.18,W*.28], header=False), Spacer(1,3*mm)]

# stats and combat
stats = []
for name, val, mod, save in [
    ("СИЛА",12,"+1","+3"),("ЛОВКОСТЬ",15,"+2","+4"),
    ("ТЕЛОСЛОЖЕНИЕ",13,"+1","+1"),("ИНТЕЛЛЕКТ",8,"−1","−1"),
    ("МУДРОСТЬ",14,"+2","+2"),("ХАРИЗМА",10,"+0","+0")]:
    stats.append([P(name,"StatLabel"),P(str(val),"Stat"),P(mod,"Big"),P("Спасбросок "+save,"Tiny")])
st = Table([stats], colWidths=[W/6]*6, rowHeights=[24*mm])
st.setStyle(TableStyle([
    ("BOX",(0,0),(-1,-1),0.8,BROWN),("INNERGRID",(0,0),(-1,-1),0.5,LINE),
    ("BACKGROUND",(0,0),(-1,-1),PALE),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
    ("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2)
]))
story += [st, Spacer(1,3*mm)]
combat = [[stat_box("Класс доспеха","12",W*.19),stat_box("Хиты","11 / 11",W*.19),
           stat_box("Инициатива","+4*",W*.19),stat_box("Кость хитов","d10",W*.19),
           stat_box("Вдохновение","0",W*.19)]]
ct = Table(combat, colWidths=[W/5]*5)
ct.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2)]))
story += [ct, Spacer(1,2*mm)]

# skills and senses side by side
left = [[P("НАВЫК","CellBold"),P("БОНУС","CellBold")]]
for n,v in [("Атлетика","+1"),("Акробатика","+2"),("Ловкость рук","+4"),("Скрытность","+4"),
            ("Восприятие","+2"),("Выживание","+2"),("Медицина","+2"),("Проницательность","+2"),("Уход за животными","+2")]:
    left.append([P(n),P(v,"CellBold")])
right = [[P("СПАСБРОСКИ","CellBold"),P("БОНУС","CellBold")]]
for n,v in [("Сила","+3"),("Ловкость","+4"),("Телосложение","+1"),("Интеллект","−1"),("Мудрость","+2"),("Харизма","+0")]:
    right.append([P(n),P(v,"CellBold")])
right += [[P("ПАССИВНЫЕ ЧУВСТВА","CellBold"),P("ЗНАЧЕНИЕ","CellBold")],
          [P("Пассивное значение 1"),P("12")],[P("Пассивное значение 2"),P("12")],[P("Пассивное значение 3"),P("9")]]
lt = Table(left,colWidths=[W*.31,W*.09])
rt = Table(right,colWidths=[W*.31,W*.09])
for t in (lt,rt):
    t.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.6,LINE),("INNERGRID",(0,0),(-1,-1),0.3,LINE),
        ("BACKGROUND",(0,0),(-1,0),PARCHMENT),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),
        ("TOPPADDING",(0,0),(-1,-1),2.5),("BOTTOMPADDING",(0,0),(-1,-1),2.5)]))
skills = Table([[lt,rt]],colWidths=[W*.48,W*.48])
skills.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),4)]))
story += [section("Навыки и спасброски"), skills, Spacer(1,2*mm)]

# weapons and gear
gear = [
    [P("ОРУЖИЕ / СНАРЯЖЕНИЕ","CellBold"),P("КОЛИЧЕСТВО / ПРИМЕЧАНИЕ","CellBold")],
    [P("Короткий меч"),P("2")],[P("Длинный лук и стрелы"),P("1 лук, 20 стрел, колчан")],
    [P("Кинжал"),P("2")],[P("Проклёпанный кожаный доспех"),P("1")],
    [P("Набор исследователя"),P("1")],[P("Воровские инструменты"),P("1 набор")],
    [P("Монтировка, кошельки"),P("1 монтировка, 2 кошелька")],
    [P("Одежда путешественника"),P("1 комплект")]
]
story += [section("Снаряжение и владения"), panel(gear,[W*.54,W*.46]), Spacer(1,2*mm)]
bottom = [[P("<b>ЗОЛОТО</b><br/><font size='15'><b>200 зм</b></font><br/>Общий текущий запас монет", "Cell"),
           P("<b>ОСОБЕННОСТИ</b><br/>Избранный враг • Владение оружием • Наследие фей • Транс • Тёмное зрение • Черта «Бдительный»","Cell"),
           P("<b>ДВИЖЕНИЕ И ГРУЗ</b><br/>Прыжок: 12 фт в длину / 4 фт в высоту<br/>Грузоподъёмность: 180 / 360 фунтов","Cell")]]
story += [panel(bottom,[W*.22,W*.46,W*.32],header=False),
          Spacer(1,2*mm),P("* Инициатива и три пассивных значения перенесены из прежней карточки; их точные основания и названия требуют сверки с актуальным листом.", "Small"),
          PageBreak()]

# PAGE 2 — magic, identity, roleplay and backstory
story += [Spacer(1,2*mm),P("ПУТЬ СКИТАЛЬЦА","Name"),
          P("ЗАКЛИНАНИЯ • ЛИЧНОСТЬ • ПРОШЛОЕ • ЗАМЕТКИ", "Sub"),Spacer(1,3*mm)]
story += [section("Магия")]
magic = [
    [P("ЗАКЛИНАНИЕ","CellBold"),P("УРОВЕНЬ / ТИП","CellBold"),P("ДИСТАНЦИЯ / ЗАМЕТКА","CellBold")],
    [P("Друидизм"),P("Заговор"),P("Указан в цифровой карточке")],
    [P("Метка охотника"),P("1 круг"),P("Заклинание из ранее присланного PDF")],
    [P("Туманное облако"),P("1 круг"),P("Заклинание из ранее присланного PDF")],
]
story += [panel(magic,[W*.34,W*.23,W*.43]),Spacer(1,2*mm)]
spellstats = [[P("<b>ХАРАКТЕРИСТИКА</b><br/>Мудрость +2","Cell"),
               P("<b>СЛОЖНОСТЬ СПАСБРОСКА</b><br/>12","Cell"),
               P("<b>АТАКА ЗАКЛИНАНИЕМ</b><br/>+4","Cell"),
               P("<b>ЯЧЕЙКИ</b><br/>Не указаны","Cell")]]
story += [panel(spellstats,[W*.25]*4,header=False),Spacer(1,2*mm)]
story += [P("Важно: происхождение заклинаний и доступность магии следопыту 1-го уровня нужно подтвердить у мастера. Значения сохранены без самовольного исправления.","Small")]
story += [section("Образ персонажа")]
story += [P("<b>Концепция.</b> Скиталец — эльф-следопыт с криминальным прошлым. Он наблюдателен, осторожен, умеет выслеживать цели и находить безопасные пути. Ценит свободу, не доверяет пустым обещаниям и судит людей по поступкам.","Story")]
traits = [
    [P("<b>ЧЕРТЫ ХАРАКТЕРА</b><br/>Наблюдательный и осторожный. Не раскрывает планы незнакомцам. Предпочитает подготовку прямому риску.","Cell"),
     P("<b>ИДЕАЛЫ</b><br/>Свобода и независимость. Никто не должен распоряжаться его жизнью.","Cell")],
    [P("<b>ПРИВЯЗАННОСТИ</b><br/>Помнит знак, связывающий его с прежними нанимателями. Хочет узнать правду о старом грузе.","Cell"),
     P("<b>СЛАБОСТИ</b><br/>Долго помнит предательство. С трудом доверяет другим и может упустить союзника из-за подозрительности.","Cell")]
]
story += [panel(traits,[W*.5,W*.5],header=False),Spacer(1,2*mm)]
story += [section("История — творческий черновик")]
story += [P("Некоторое время Скиталец сопровождал тайные грузы через пограничные земли. Заказчики скрывали истинное происхождение товара и использовали наёмных проводников как удобных виновников, когда перевозка срывалась. После одного такого дела Скиталец оказался втянут в чужую игру и был вынужден скрыться.","Story")]
story += [P("С тех пор он живёт умением находить следы, проводить людей через опасные места и разыскивать пропавшее. Он не считает себя героем и редко помогает без причины, но помнит предательство и не любит, когда им пытаются распоряжаться.","Story")]
story += [section("Цели и сюжетные зацепки")]
goals = [
    [P("1. Выяснить, кто использовал его в прежних перевозках.","Cell"),P("2. Узнать, что именно перевозилось и почему груз был важен.","Cell")],
    [P("3. Найти деньги и связи, чтобы не зависеть от чужих приказов.","Cell"),P("4. Решить, мстить ли бывшим нанимателям или использовать их тайну.","Cell")]
]
story += [panel(goals,[W*.5,W*.5],header=False),Spacer(1,2*mm)]
story += [section("Записи игрока и мастера")]
for label in ["Союзники / организации","Враги / бывший наниматель","Внешность / приметы","Важные события и заметки"]:
    story.append(P("<b>"+label+":</b> __________________________________________________________________________________","Body"))
    story.append(Spacer(1,2*mm))
story += [Spacer(1,1*mm),P("Проверить с мастером: редакцию D&D; источник черты «Бдительный»; происхождение заклинаний; скорость 35 футов; инициативу +4; КД 12 и отметки владения доспехами/оружием.","Small")]

doc.build(story, onFirstPage=page_decor, onLaterPages=page_decor)
print(f"Created {OUT} ({OUT.stat().st_size} bytes)")
