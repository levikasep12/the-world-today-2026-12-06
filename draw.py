#!/usr/bin/env python3
"""Render entry.png: a one-page world-news front page for Sunday,
6 December 2026 (1024x1024, build-time only; main.py ships the PNG).

Every story below was checked on Sunday morning against wire and
major-outlet reporting (Reuters, AP, CCTV/Xinhua, CENTCOM, Chess.com).
Saturday developments are framed as Saturday news, never as Sunday
events; the two Sunday developments (Bitcoin's intraday dip and
chess Game 10) are dated Sunday. Layout: masthead, a two-story top
band (Fort Hood lead, Reko Diq), a six-panel grid, and a bottom
strip. Simple stat chips under the lead carry the numbers a reader
needs at thumbnail size.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 247, 240)
INK = (24, 24, 28)
MUTED = (96, 96, 104)
RULE = (24, 24, 28)
ACCENT = (168, 32, 32)
PANEL_BG = (255, 255, 255)
PANEL_EDGE = (210, 205, 195)
CHIP_BG = (24, 24, 28)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, leading, color=INK, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def kicker(draw, x, y, text):
    draw.text((x, y), text.upper(), font=font(SANS_B, 15), fill=ACCENT)
    return y + 22


def stat_chip(draw, x, y, big, small):
    """A dark stat chip: one big number over a small caption."""
    w = 172
    draw.rounded_rectangle([x, y, x + w, y + 58], radius=8, fill=CHIP_BG)
    draw.text((x + 12, y + 5), big, font=font(SERIF, 24), fill=(255, 255, 255))
    draw.text((x + 12, y + 36), small, font=font(SANS, 12.5), fill=(215, 212, 205))
    return x + w + 10


def panel(draw, box, kick, head, body, head_size=20, body_size=14.5):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=PANEL_BG, outline=PANEL_EDGE, width=2)
    pad = 15
    y = kicker(draw, x0 + pad, y0 + pad, kick)
    y = text_block(draw, x0 + pad, y, head, font(SERIF, head_size), x1 - x0 - 2 * pad, head_size + 4)
    y += 3
    # Never let body text cross the panel's bottom edge: cap the line
    # count at what fits, so a long body truncates inside the box
    # instead of spilling over the strip below.
    leading = body_size + 5
    max_lines = max(1, int((y1 - pad - y) // leading))
    text_block(draw, x0 + pad, y, body, font(SANS, int(body_size)), x1 - x0 - 2 * pad, leading,
               color=(52, 52, 58), max_lines=max_lines)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.text((40, 26), "THE WORLD TODAY", font=font(SERIF, 54), fill=INK)
    d.text((42, 92), "Sunday, 6 December 2026  ·  World news in one page", font=font(SANS, 19), fill=MUTED)
    d.rectangle([40, 126, 984, 130], fill=RULE)

    # Lead: Fort Hood execution (Saturday)
    y = kicker(d, 40, 146, "Fort Hood · United States")
    y = text_block(d, 40, y, "First US military execution in 65 years", font(SERIF, 39), 560, 45)
    y += 2
    y = text_block(
        d, 40, y,
        "A firing squad executed former Army Maj. Nidal Hasan on Saturday at Fort Hood, Texas — the base where he shot dead 13 soldiers in 2009. Hasan, 56, was pronounced dead at 1:17 p.m. CST after the Supreme Court refused a last stay on Friday. It was the Army's first firing-squad execution since World War II.",
        font(SANS, 16.5), 560, 23, color=(40, 40, 46),
    )
    # Chips sit in the fixed band between the lead text and the rule
    # at y=446, clear of the panel grid below.
    x = 40
    x = stat_chip(d, x, 376, "65 years", "since the last one")
    x = stat_chip(d, x, 376, "13 killed", "Fort Hood, 2009")
    x = stat_chip(d, x, 376, "1:17 p.m.", "pronounced dead, CST")

    # Second story: Reko Diq siege (right column of top band)
    x = 628
    y2 = kicker(d, x, 146, "Balochistan · Pakistan")
    y2 = text_block(d, x, y2, "Mine siege ends: eight hostages killed", font(SERIF, 27), 356, 33)
    y2 += 2
    text_block(
        d, x, y2,
        "Security forces ended the siege at Barrick's Reko Diq copper-gold camp on Saturday night, killing all seven gunmen. Eight hostages died — an Australian, two South Africans and five Pakistanis — and a soldier was killed. More than 1,000 employees were evacuated. The Balochistan Liberation Front claimed the attack; Barrick halted work at the project.",
        font(SANS, 16), 356, 22.5, color=(40, 40, 46),
    )
    d.rectangle([612, 146, 614, 430], fill=PANEL_EDGE)

    d.rectangle([40, 446, 984, 449], fill=RULE)

    # Panel grid: 3 columns x 2 rows
    gx, gy, gw, gh, gap = 40, 462, 301, 202, 12
    # Panel bodies are kept to about 230 characters so every panel
    # shows complete sentences inside its box at thumbnail size.
    panels = [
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
    for i, (kick, head, body) in enumerate(panels):
        col, row = i % 3, i // 3
        x0 = gx + col * (gw + gap)
        y0 = gy + row * (gh + gap)
        panel(d, (x0, y0, x0 + gw, y0 + gh), kick, head, body)

    # Bottom strip: chess today + the week ahead
    sy = gy + 2 * gh + gap + 14
    d.rectangle([40, sy, 984, sy + 3], fill=RULE)
    sy += 12
    d.text((40, sy), "GENEVA · CHESS — TODAY", font=font(SANS_B, 14), fill=ACCENT)
    text_block(d, 40, sy + 20,
               "Game 10 starts at 15:00 CET: Sindarov leads Gukesh 5½–3½ and needs two points from five games. Gukesh, with White, must chase wins.",
               font(SANS, 15), 460, 20, color=(40, 40, 46))
    d.text((524, sy), "THE WEEK AHEAD", font=font(SANS_B, 14), fill=ACCENT)
    text_block(d, 524, sy + 20,
               "Wednesday: the Fed's final rate decision of the year and Nvidia's filing deadline. Chess Games 11–12 follow Monday and Tuesday.",
               font(SANS, 15), 460, 20, color=(40, 40, 46))

    d.text((40, 982), "Sources: Reuters · AP · CCTV/Xinhua · CENTCOM · Chess.com — checked Sunday morning, 6 Dec 2026",
           font=font(SANS, 13), fill=MUTED)

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
