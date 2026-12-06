#!/usr/bin/env python3
"""Build entry.png: Sunday 6 December 2026 as a one-page front page.

Build-time only (1024x1024); main.py validates and ships the PNG.
All copy was verified on Sunday morning against Reuters, AP,
CCTV/Xinhua, CENTCOM and Chess.com reporting. Events from Saturday
are written as Saturday news; only Bitcoin's Sunday dip and chess
Game 10 are Sunday developments. Page furniture, top to bottom:
masthead, lead story with stat chips beside the second story, six
news panels in two rows, a two-item strip, and the sources line.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
BG = (250, 247, 240)
BLACK = (24, 24, 28)
GREY = (96, 96, 104)
BODY_GREY = (52, 52, 58)
RED = (168, 32, 32)
CARD = (255, 255, 255)
CARD_LINE = (210, 205, 195)

F_SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

MARGIN = 40
RIGHT = PAGE - MARGIN


def face(path, px):
    return ImageFont.truetype(path, px)


def lines_for(canvas, text, fnt, width):
    """Greedy word wrap: pack words until the next would overflow."""
    out, current = [], ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if canvas.textlength(candidate, font=fnt) <= width:
            current = candidate
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def put_text(canvas, x, y, text, fnt, width, step, colour=BLACK, cap=None):
    """Draw wrapped text downward; return the y below the block."""
    rows = lines_for(canvas, text, fnt, width)
    if cap is not None:
        rows = rows[:cap]
    for row in rows:
        canvas.text((x, y), row, font=fnt, fill=colour)
        y += step
    return y


def section_label(canvas, x, y, label):
    canvas.text((x, y), label.upper(), font=face(F_SANS_B, 15), fill=RED)
    return y + 22


def chip(canvas, x, y, headline, caption):
    """Dark rounded chip carrying one number and its caption."""
    canvas.rounded_rectangle([x, y, x + 172, y + 58], radius=8, fill=BLACK)
    canvas.text((x + 12, y + 5), headline, font=face(F_SERIF_B, 24), fill=(255, 255, 255))
    canvas.text((x + 12, y + 36), caption, font=face(F_SANS, 12.5), fill=(215, 212, 205))
    return x + 182


def news_card(canvas, box, label, headline, body):
    """One grid panel: label, headline, then body capped to the box."""
    left, top, right, bottom = box
    canvas.rounded_rectangle(box, radius=10, fill=CARD, outline=CARD_LINE, width=2)
    inner = left + 15
    width = right - left - 30
    y = section_label(canvas, inner, top + 15, label)
    y = put_text(canvas, inner, y, headline, face(F_SERIF_B, 20), width, 24)
    y += 3
    step = 19.5
    room = int((bottom - 15 - y) // step)
    put_text(canvas, inner, y, body, face(F_SANS, 14), width, step, BODY_GREY, max(1, room))


def draw_page():
    page = Image.new("RGB", (PAGE, PAGE), BG)
    c = ImageDraw.Draw(page)

    c.text((MARGIN, 26), "THE WORLD TODAY", font=face(F_SERIF_B, 54), fill=BLACK)
    c.text((MARGIN + 2, 92), "Sunday, 6 December 2026  ·  World news in one page",
           font=face(F_SANS, 19), fill=GREY)
    c.rectangle([MARGIN, 126, RIGHT, 130], fill=BLACK)

    # Lead story, left of the top band.
    y = section_label(c, MARGIN, 146, "Fort Hood · United States")
    y = put_text(c, MARGIN, y, "First US military execution in 65 years",
                 face(F_SERIF_B, 39), 560, 45)
    put_text(
        c, MARGIN, y + 2,
        "A firing squad executed former Army Maj. Nidal Hasan on Saturday at Fort Hood, Texas — the base where he shot dead 13 soldiers in 2009. Hasan, 56, was pronounced dead at 1:17 p.m. CST after the Supreme Court refused a last stay on Friday. It was the Army's first firing-squad execution since World War II.",
        face(F_SANS, 16), 560, 23, (40, 40, 46),
    )
    cx = MARGIN
    cx = chip(c, cx, 376, "65 years", "since the last one")
    cx = chip(c, cx, 376, "13 killed", "Fort Hood, 2009")
    chip(c, cx, 376, "1:17 p.m.", "pronounced dead, CST")

    # Second story, right column.
    rx = 628
    y2 = section_label(c, rx, 146, "Balochistan · Pakistan")
    y2 = put_text(c, rx, y2, "Mine siege ends: eight hostages killed",
                  face(F_SERIF_B, 27), 356, 33)
    put_text(
        c, rx, y2 + 2,
        "Security forces ended the siege at Barrick's Reko Diq copper-gold camp on Saturday night, killing all seven gunmen. Eight hostages died — an Australian, two South Africans and five Pakistanis — and a soldier was killed. More than 1,000 employees were evacuated. The Balochistan Liberation Front claimed the attack; Barrick halted work at the project.",
        face(F_SANS, 16), 356, 22.5, (40, 40, 46),
    )
    c.rectangle([612, 146, 614, 430], fill=CARD_LINE)
    c.rectangle([MARGIN, 446, RIGHT, 449], fill=BLACK)

    # Six panels. Bodies stay near 230 characters so each card holds
    # complete sentences with nothing spilling past its border.
    cards = [
        ("Hormuz · Iran crisis", "F-16 pilot saved by drone boat; cause disputed",
         "A US F-16 went down Friday near Hormuz. The pilot ejected off Oman, was rescued by an uncrewed Navy boat and is stable. CENTCOM is investigating; a first US review points to friendly fire."),
        ("Fujian · China", "Tunnel truck fire kills 26",
         "A semi-trailer caught fire late Friday in the Jikeng tunnel near Ningde, trapping a bus in smoke. State media confirmed 26 dead on Saturday — the deadliest road tunnel fire in years. Beijing ordered a probe."),
        ("Doha · Ukraine war", "MI6 chief: 600,000 Russian troops killed",
         "MI6 chief Blaise Metreweli told the Doha Forum on Saturday Russia has lost over 600,000 troops killed in Ukraine, 50,000 a month, while taking just 0.3% of its territory this year."),
        ("Riyadh · Yemen war", "Missile toward Riyadh intercepted",
         "The Saudi-led coalition destroyed a missile fired toward Riyadh early Saturday and launched a 'decisive response' in Yemen. Houthis threatened the Al Faisaliah Tower and Aramco HQ."),
        ("Santa Clara · Tech", "Nvidia misses filing deadline amid probe",
         "Nvidia told the SEC Friday it cannot file its 10-Q on time, disclosing 'material weaknesses' in controls amid the board probe into CEO Jensen Huang. The filing is now due by 9 December."),
        ("Markets · Crypto", "Bitcoin dips below $42,000 on Sunday",
         "Bitcoin traded near $43,300 on Sunday after dipping below $42,000 for the first time in three years, down 24% in five sessions. Trump Media paid $25 million to meet a Bitcoin loan margin call."),
    ]
    card_w, card_h, gap = 301, 202, 12
    for idx, (label, headline, body) in enumerate(cards):
        col, row = idx % 3, idx // 3
        x0 = MARGIN + col * (card_w + gap)
        y0 = 462 + row * (card_h + gap)
        news_card(c, (x0, y0, x0 + card_w, y0 + card_h), label, headline, body)

    strip_y = 462 + 2 * card_h + gap + 14
    c.rectangle([MARGIN, strip_y, RIGHT, strip_y + 3], fill=BLACK)
    strip_y += 12
    c.text((MARGIN, strip_y), "GENEVA · CHESS — TODAY", font=face(F_SANS_B, 14), fill=RED)
    put_text(c, MARGIN, strip_y + 20,
             "Game 10 starts at 15:00 CET: Sindarov leads Gukesh 5½–3½ and needs two points from five games. Gukesh, with White, must chase wins.",
             face(F_SANS, 15), 460, 20, (40, 40, 46))
    c.text((524, strip_y), "THE WEEK AHEAD", font=face(F_SANS_B, 14), fill=RED)
    put_text(c, 524, strip_y + 20,
             "Wednesday: the Fed's final rate decision of the year and Nvidia's filing deadline. Chess Games 11–12 follow Monday and Tuesday.",
             face(F_SANS, 15), 460, 20, (40, 40, 46))

    c.text((MARGIN, 982),
           "Sources: Reuters · AP · CCTV/Xinhua · CENTCOM · Chess.com — checked Sunday morning, 6 Dec 2026",
           font=face(F_SANS, 13), fill=GREY)
    return page


if __name__ == "__main__":
    draw_page().save("entry.png", optimize=True)
    print("wrote entry.png")
