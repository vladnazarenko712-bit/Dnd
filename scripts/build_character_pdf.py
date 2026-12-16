from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Characters" / "Скиталец" / "Скиталец.pdf"
FONT = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DV", str(FONT / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", str(FONT / "DejaVuSans-Bold.ttf")))
BLACK = colors.HexColor("#222222")
GREY = colors.HexColor("#666666")
LIGHT = colors.HexColor("#F2F2F2")
MID = colors.HexColor("#D7D7D7")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Name", fontName="DVB", fontSize=20, leading=23, alignment=1, textColor=BLACK))
styles.add(ParagraphStyle(name="Sub", fontName="DV", fontSize=8, leading=10, alignment=1, textColor=GREY))
styles.add(ParagraphStyle(name="Head", fontName="DVB", fontSize=8, leading=9, textColor=BLACK, spaceBefore=1.5*mm, spaceAfter=1*mm))
styles.add(ParagraphStyle(name="BodyX", fontName="DV", fontSize=7, leading=9, textColor=BLACK))
styles.add(ParagraphStyle(name="TinyX", fontName="DV", fontSize=5.8, leading=7, textColor=GREY))
styles.add(ParagraphStyle(name="Score", fontName="DVB", fontSize=15, leading=17, alignment=1, textColor=BLACK))
styles.add(ParagraphStyle(name="Mod", fontName="DVB", fontSize=10, leading=12, alignment=1, textColor=BLACK))
def p(s, st="BodyX"): return Paragraph(s, styles[st])
def box(data, widths, header=False, padding=3):
    t=Table(data,colWidths=widths,repeatRows=1 if header else 0)
    cmds=[("BOX",(0,0),(-1,-1),0.7,BLACK),("INNERGRID",(0,0),(-1,-1),0.35,MID),
          ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),padding),
          ("RIGHTPADDING",(0,0),(-1,-1),padding),("TOPPADDING",(0,0),(-1,-1),padding),
          ("BOTTOMPADDING",(0,0),(-1,-1),padding)]
    if header: cmds.append(("BACKGROUND",(0,0),(-1,0),LIGHT))
    t.setStyle(TableStyle(cmds)); return t
def head(s): return p(s.upper(),"Head")
def stat(name, score, mod):
    t=Table([[p(name.upper(),"TinyX")],[p(str(score),"Score")],[p(mod,"Mod")]],colWidths=[27*mm],rowHeights=[5*mm,10*mm,8*mm])
    t.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.8,BLACK),("INNERGRID",(0,0),(-1,-1),0.3,MID),
                           ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("BACKGROUND",(0,0),(-1,0),LIGHT)]))
    return t
def footer(c,doc):
    c.saveState(); w,h=A4
    c.setFont("DV",6); c.setFillColor(GREY)
    c.drawCentredString(w/2,8*mm,f"СКИТАЛЕЦ  •  ЛИСТ ПЕРСОНАЖА D&D 5e  •  {doc.page}")
    c.setStrokeColor(MID); c.line(12*mm,11*mm,w-12*mm,11*mm); c.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=A4,leftMargin=12*mm,rightMargin=12*mm,topMargin=10*mm,bottomMargin=15*mm,
                      title="Скиталец — лист персонажа D&D 5e")
W=A4[0]-24*mm
s=[]
# PAGE 1: conventional D&D 5e character sheet layout
s += [p("СКИТАЛЕЦ","Name"),p("ЭЛЬФ  •  СЛЕДОПЫТ 1 УРОВНЯ  •  ПРЕСТУПНИК","Sub"),Spacer(1,2*mm)]
identity=[
 [p("<b>ИМЯ ПЕРСОНАЖА</b><br/>Скиталец"),p("<b>КЛАСС И УРОВЕНЬ</b><br/>Следопыт 1"),p("<b>ПРЕДЫСТОРИЯ</b><br/>Преступник"),p("<b>ИГРОК</b><br/>—")],
 [p("<b>РАСА</b><br/>Эльф"),p("<b>МИРОВОЗЗРЕНИЕ</b><br/>Хаотично-злой"),p("<b>ОПЫТ</b><br/>—"),p("<b>БОНУС МАСТЕРСТВА</b><br/>+2")]
]
s += [box(identity,[W*.29,W*.25,W*.23,W*.23]),Spacer(1,2*mm)]
# Main 3-column grid: abilities / saves & skills / combat
abilities=[ [stat("Сила",12,"+1")],[stat("Ловкость",15,"+2")],[stat("Телосложение",13,"+1")],
            [stat("Интеллект",8,"−1")],[stat("Мудрость",14,"+2")],[stat("Харизма",10,"+0")] ]
ab=Table(abilities,colWidths=[29*mm]*1,rowHeights=[24*mm]*6)
# center skills and saves
sv=[[p("<b>СПАСБРОСКИ</b>","BodyX"),p("<b>БОНУС</b>","BodyX")]]
for a,b in [("Сила","+3"),("Ловкость","+4"),("Телосложение","+1"),("Интеллект","−1"),("Мудрость","+2"),("Харизма","+0")]: sv.append([p(a),p(b)])
sv += [[p("<b>НАВЫКИ</b>","BodyX"),p("<b>БОНУС</b>","BodyX")]]
for a,b in [("Акробатика","+2"),("Атлетика","+1"),("Восприятие","+2"),("Выживание","+2"),("Ловкость рук","+4"),("Медицина","+2"),("Проницательность","+2"),("Скрытность","+4"),("Уход за животными","+2")]: sv.append([p(a),p(b)])
sv += [[p("<b>ПАССИВНЫЕ ЗНАЧЕНИЯ</b>","BodyX"),p("12 / 12 / 9")]]
saves=box(sv,[33*mm,12*mm],header=True,padding=2)
# right column
combat=[
 [p("<b>КЛАСС ДОСПЕХА</b>","TinyX"),p("<b>ИНИЦИАТИВА</b>","TinyX"),p("<b>СКОРОСТЬ</b>","TinyX")],
 [p("12","Score"),p("+4*","Score"),p("35 фт","Mod")],
 [p("<b>МАКС. ХИТЫ</b>","TinyX"),p("<b>ТЕКУЩИЕ ХИТЫ</b>","TinyX"),p("<b>ВРЕМЕННЫЕ ХИТЫ</b>","TinyX")],
 [p("11","Score"),p("11","Score"),p("—","Score")],
 [p("<b>КОСТИ ХИТОВ</b>","TinyX"),p("<b>СПАСЕНИЕ ОТ СМЕРТИ</b>","TinyX"),p("<b>ВДОХНОВЕНИЕ</b>","TinyX")],
 [p("d10","Mod"),p("Успехи: □ □ □<br/>Провалы: □ □ □","TinyX"),p("0","Score")],
]
cb=box(combat,[W*.105,W*.105,W*.105],header=False,padding=3)
# assemble columns
main=Table([[ab,saves,cb]],colWidths=[31*mm,47*mm,W-78*mm])
main.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),1),("RIGHTPADDING",(0,0),(-1,-1),2)]))
s += [main,Spacer(1,2*mm)]
s += [head("Атаки и заклинания")]
attacks=[
 [p("<b>АТАКА</b>"),p("<b>БОНУС К АТАКЕ</b>"),p("<b>УРОН / ТИП</b>"),p("<b>ПРИМЕЧАНИЯ</b>")],
 [p("Короткий меч ×2"),p("—"),p("—"),p("Характеристики атаки не указаны")],
 [p("Длинный лук"),p("—"),p("—"),p("20 стрел, колчан")],
 [p("Кинжал ×2"),p("—"),p("—"),p("Дополнительное оружие")],
]
s += [box(attacks,[W*.25,W*.19,W*.2,W*.36],header=True),Spacer(1,2*mm)]
s += [head("Снаряжение")]
items=[
 [p("<b>ПРЕДМЕТ</b>"),p("<b>КОЛИЧЕСТВО / ДЕТАЛИ</b>"),p("<b>ПРЕДМЕТ</b>"),p("<b>КОЛИЧЕСТВО / ДЕТАЛИ</b>")],
 [p("Проклёпанный кожаный доспех"),p("1"),p("Набор исследователя"),p("1")],
 [p("Короткий меч"),p("2"),p("Воровские инструменты"),p("1 набор")],
 [p("Длинный лук и стрелы"),p("1 лук, 20 стрел"),p("Монтировка"),p("1")],
 [p("Кинжалы"),p("2"),p("Кошельки"),p("2")],
 [p("Одежда путешественника"),p("1 комплект"),p("Золото"),p("<b>200 зм всего</b>")],
]
s += [box(items,[W*.27,W*.23,W*.25,W*.25],header=True),Spacer(1,2*mm)]
s += [head("Владения и языки")]
s += [box([[p("Оружие: указано владение оружием. Доспехи, щиты и языки: отметки в исходных данных не читаются. Уточнить у мастера.")]],
          [W],padding=5),Spacer(1,1*mm)]
s += [p("Дополнительно: грузоподъёмность 180 / 360 фунтов • прыжок в длину 12 футов • прыжок в высоту 4 фута.","TinyX"),PageBreak()]

# PAGE 2
s += [p("СКИТАЛЕЦ — ДОПОЛНИТЕЛЬНЫЙ ЛИСТ","Name"),p("ЧЕРТЫ • ОСОБЕННОСТИ • МАГИЯ • ИСТОРИЯ","Sub"),Spacer(1,3*mm)]
s += [head("Черты характера и внешность")]
role=[
 [p("<b>ЧЕРТЫ ХАРАКТЕРА</b><br/>Наблюдательный и осторожный. Не раскрывает планы незнакомцам. Предпочитает подготовку прямому риску."),p("<b>ИДЕАЛЫ</b><br/>Свобода и независимость. Никто не должен распоряжаться его жизнью.")],
 [p("<b>ПРИВЯЗАННОСТИ</b><br/>Помнит знак, связывающий его с прежними нанимателями. Хочет узнать правду о старом грузе."),p("<b>СЛАБОСТИ</b><br/>Долго помнит предательство. С трудом доверяет другим.")],
 [p("<b>ВНЕШНОСТЬ / ВОЗРАСТ / РОСТ / ГЛАЗА / ВОЛОСЫ</b><br/><br/>____________________________________________________________"),p("<b>СОЮЗНИКИ / ОРГАНИЗАЦИИ / ВРАГИ</b><br/><br/>____________________________________________________________")]
]
s += [box(role,[W*.5,W*.5]),Spacer(1,2*mm)]
s += [head("Умения и особенности")]
features=[
 [p("<b>ОСОБЕННОСТЬ</b>"),p("<b>ЗАМЕТКА</b>")],
 [p("Избранный враг"),p("Указано в исходных данных; детали выбора не представлены.")],
 [p("Владение оружием"),p("Подробный список владений нужно сверить.")],
 [p("Наследие фей"),p("Расовая особенность эльфа.")],
 [p("Транс"),p("Расовая особенность эльфа.")],
 [p("Тёмное зрение"),p("Расовая особенность эльфа.")],
 [p("Бдительный"),p("Черта; источник получения на 1-м уровне уточнить.")],
]
s += [box(features,[W*.3,W*.7],header=True),Spacer(1,2*mm)]
s += [head("Заклинания")]
spells=[
 [p("<b>ХАРАКТЕРИСТИКА</b>"),p("<b>СЛОЖНОСТЬ СПАСБРОСКА</b>"),p("<b>АТАКА ЗАКЛИНАНИЕМ</b>"),p("<b>ЯЧЕЙКИ</b>")],
 [p("Мудрость +2"),p("12"),p("+4"),p("Не указаны")],
 [p("<b>ЗАГОВОРЫ</b>"),p("<b>ЗАКЛИНАНИЯ 1 КРУГА</b>"),p("<b>ПОДГОТОВЛЕННЫЕ</b>"),p("<b>ИЗВЕСТНЫЕ</b>")],
 [p("Друидизм"),p("Метка охотника<br/>Туманное облако"),p("—"),p("—")]
]
s += [box(spells,[W*.25]*4,header=False),Spacer(1,1*mm)]
s += [p("Проверить с мастером: источник Друидизма, Метки охотника и Туманного облака; следопыт 1-го уровня в базовых правилах 5e обычно ещё не получает классовые заклинания.","TinyX"),Spacer(1,2*mm)]
s += [head("История персонажа — творческий черновик")]
s += [p("Некоторое время Скиталец сопровождал тайные грузы через пограничные земли. Заказчики скрывали истинное происхождение товара и использовали наёмных проводников как удобных виновников, когда перевозка срывалась. После одного такого дела Скиталец оказался втянут в чужую игру и был вынужден скрыться.") ,Spacer(1,1*mm)]
s += [p("С тех пор он живёт умением находить следы, проводить людей через опасные места и разыскивать пропавшее. Он не считает себя героем и редко помогает без причины, но помнит предательство и не любит, когда им пытаются распоряжаться."),Spacer(1,2*mm)]
s += [head("Цели и заметки")]
notes=[
 [p("1. Выяснить, кто использовал его в прежних перевозках."),p("2. Узнать, что именно перевозилось и почему груз был важен.")],
 [p("3. Найти деньги и связи, чтобы не зависеть от чужих приказов."),p("4. Решить, мстить ли бывшим нанимателям или использовать их тайну.")],
 [p("<br/><br/>Заметки игрока:<br/><br/>____________________________________________________________<br/><br/>____________________________________________________________"),p("<br/><br/>Заметки мастера:<br/><br/>____________________________________________________________<br/><br/>____________________________________________________________")]
]
s += [box(notes,[W*.5,W*.5])]
s += [Spacer(1,2*mm),p("Значения перенесены из ранее предоставленной карточки. Инициатива +4, пассивные значения 12/12/9, скорость 35 футов, КД 12 и магические способности требуют сверки с актуальным листом и мастером. Общий запас денег — ровно 200 зм.","TinyX")]
doc.build(s,onFirstPage=footer,onLaterPages=footer)
print(f"Created {OUT} ({OUT.stat().st_size} bytes)")
