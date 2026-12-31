"""Pictures for the pause screen, the equipment shop, kill streaks and the bars over fighters.

Original art in the paper, ink, lacquer and brass of the battle panels, with one pixel per game
unit. Buttons, item cells and bars have the size of the pictures they replace, so touch areas
stay the same. Used by build_battle_ui.py.
"""
from PIL import Image

from battle_hud_art import BRASS_LIGHT, NAVY, PLAIN, SHADED, disc, lacquer
from build_battle_ui import (BRASS, BRASS_DARK, CORD, INK, PAPER, PAPER_EDGE, SEAL, SHURIKEN, WOOD,
                             WOOD_DARK, WOOD_LIGHT, Art, rod, stroke)
from build_select_ui import RES, S, pack, plist_frames

NIGHT, GRAIN = (24, 16, 22), (74, 27, 24)
GLYPHS = dict(L="#../#../#../#../###", V="#.#/#.#/#.#/#.#/.#.")
GLYPHS.update({"1": ".#./##./.#./.#./###", "2": "##./..#/.#./#../###", "3": "##./..#/.#./..#/##.",
               "4": "#.#/#.#/###/..#/..#", "5": "###/#../##./..#/##.", "6": ".##/#../###/#.#/###"})


def small(image):
    """Back to one pixel per game unit."""
    return image.resize((image.width // S, image.height // S), Image.NEAREST)


def paper(art, x, y, w, h, brocade=8):
    """The body of a hanging scroll: navy cloth at the sides, paper in the middle."""
    art.box(x, y, w, h, INK)
    art.box(x + 1, y, w - 2, h, NAVY)
    for j in range(y + 10, y + h - 6, 12) if brocade > 6 else ():
        for i in (x + brocade // 2 - 1, x + w - brocade // 2 - 2):
            art.box(i + 1, j, 1, 3, BRASS)
            art.box(i, j + 1, 3, 1, BRASS)
    art.box(x + brocade, y, w - 2 * brocade, h, BRASS_DARK)
    art.box(x + brocade + 1, y, w - 2 * brocade - 2, h, PAPER)
    art.fibres(x + brocade + 1, y, w - 2 * brocade - 6, h, 0.03)


def rods(art, w, h):
    rod(art, 0, 0, w, False)
    rod(art, 0, h - 7, w, False)


def brush(art, cx, y, w, colour):
    """A brush stroke, thick in the middle and dry at the right end."""
    mark = small(stroke(w, 4, 18))
    ink = Image.new("RGBA", mark.size, (*colour, 255))
    art.im.paste(ink, (int(cx - w / 2), y), mark.getchannel("A"))


def pause(w=244, h=234):
    art = Art(w, h)
    paper(art, 6, 4, w - 12, h - 8, 10)
    disc(art, w / 2, 28, 0, 18, (222, 150, 108))
    brush(art, w / 2, 41, 110, SEAL)
    for x in range(34, w - 34, 6):  # between the buttons and the settings
        art.box(x, 160, 3, 1, SHADED)
    rods(art, w, h)
    return art.im


def confirm(w=206, h=142):
    art = Art(w, h)
    paper(art, 6, 4, w - 12, h - 8)
    brush(art, w / 2, 44, 120, SEAL)
    rods(art, w, h)
    return art.im


def tray(art, x, y, w, h):
    art.box(x, y, w, h, INK)
    art.box(x + 1, y + 1, w - 2, h - 2, BRASS_DARK)
    art.box(x + 2, y + 2, w - 4, h - 4, NIGHT)


def shop(w=262, h=227):
    """The places of the trays follow GearLayer.cpp."""
    art = Art(w, h)
    paper(art, 0, 4, w, h - 8, 2)
    brush(art, 84, 34, 128, SEAL)
    tray(art, 3, 43, 163, 136)
    art.box(151, 48, 10, 125, (44, 32, 38))
    art.box(155, 50, 2, 121, (74, 56, 58))
    art.box(170, 47, 80, 1, SHADED)
    art.box(170, 180, 80, 1, SHADED)
    for x in (21, 55, 89):  # equipment the player owns
        tray(art, x - 15, 182, 30, 31)
    art.box(109, 187, 56, 21, INK)  # coins
    art.box(110, 188, 54, 19, BRASS_DARK)
    art.box(111, 189, 52, 17, NAVY)
    disc(art, 121, 197.5, 0, 7, INK)
    disc(art, 121, 197.5, 0, 6, (BRASS_LIGHT, BRASS))
    disc(art, 121, 197.5, 0, 4, BRASS_DARK)
    art.box(120, 195, 2, 5, BRASS_LIGHT)
    rods(art, w, h)
    return art.im


def result(w=300, h=238):
    """The places follow GameOver.cpp: the list at the left, the fighter's window at the right."""
    art = Art(w, h)
    paper(art, 0, 4, w, h - 8, 2)
    for shade, tall, peak, wide in (((214, 192, 148), 70, 60, 70), ((200, 176, 130), 48, 140, 60)):  # far hills
        for x in range(4, 184):
            top = int(tall * max(0, 1 - abs(x - peak) / wide) ** 1.25)
            art.box(x, h - 8 - top, 1, top, shade)
    brush(art, 84, 33, 128, SEAL)
    art.box(186, 9, 109, 220, INK)
    art.box(187, 10, 107, 218, BRASS)
    art.box(188, 11, 105, 216, NAVY)
    disc(art, 240, 84, 0, 46, (190, 48, 38))
    for y in range(42, 128):  # dry brush across the sun
        if art.random.random() < 0.3:
            art.box(240 + art.random.randint(-44, 14), y, art.random.randint(4, 14), 1, (206, 74, 56))
    rods(art, w, h)
    return art.im


def slip(w, h, coin=False):
    """A dark strip for numbers over the fighter."""
    art = Art(w, h)
    art.box(0, 0, w, h, INK)
    art.box(1, 1, w - 2, h - 2, BRASS_DARK)
    art.box(2, 2, w - 4, h - 4, NAVY)
    if coin:
        disc(art, 13, 12, 0, 7, INK)
        disc(art, 13, 12, 0, 6, (BRASS_LIGHT, BRASS))
        disc(art, 13, 12, 0, 4, BRASS_DARK)
        art.box(12, 10, 2, 5, BRASS_LIGHT)
    return art.im


def grade(size=38):
    """The round seal for a grade with one letter."""
    art = Art(size, size)
    c = size / 2
    disc(art, c, c, 0, c - 0.5, INK)
    disc(art, c, c, 0, c - 1.5, (BRASS_LIGHT, BRASS_DARK))
    lacquer(art, c, c, c - 3.5, (150, 46, 34), (132, 38, 30))
    return art.im


def board(w, h, face, light, edge, grain):
    """A lacquered board for a button."""
    art = Art(w, h)
    art.box(1, 0, w - 2, h, INK)
    art.box(0, 1, w, h - 2, INK)
    art.box(1, 1, w - 2, h - 2, edge)
    art.box(2, 2, w - 4, h - 4, face)
    art.box(2, 2, w - 4, 1, light)
    for y in range(6, h - 3, 5):
        x = art.random.randint(3, w // 3)
        art.box(x, y, art.random.randint(w // 3, w - x - 4), 1, grain)
    for x in (2, w - 4):
        for y in (2, h - 4):
            art.box(x, y, 2, 2, BRASS_LIGHT if edge == BRASS else edge)
    return art.im


def red(w, h):
    return board(w, h, (150, 46, 34), (196, 84, 58), BRASS, (132, 38, 30))


def wood(w, h):
    return board(w, h, WOOD_DARK, WOOD, BRASS_DARK, GRAIN)


def off(w, h):
    return board(w, h, (74, 62, 60), (96, 82, 76), (112, 94, 78), (64, 53, 52))


def close(w=36, h=35):
    art = Art(w, h)
    cx, cy = w / 2, h / 2
    disc(art, cx, cy, 0, 17.4, INK)
    disc(art, cx, cy, 0, 16.4, (BRASS, BRASS_DARK))
    disc(art, cx, cy, 0, 14.4, INK)
    lacquer(art, cx, cy, 13.4, (150, 46, 34), (132, 38, 30))
    for shade, down in ((INK, 1), ((244, 234, 212), 0)):  # two crossed brush strokes
        for i in range(-6, 7):
            thick = 4 if abs(i) < 5 else 3
            art.box(int(cx) + i - thick // 2, int(cy) + i + down, thick, 1, shade)
            art.box(int(cx) - i - thick // 2, int(cy) + i + down, thick, 1, shade)
    return art.im


def cell(chosen, w=41, h=51):
    """An item in the shop: a frame for the 34 unit picture and a price tag."""
    art = Art(w, h)
    art.box(0, 0, w, h, INK)
    art.box(1, 1, w - 2, h - 2, BRASS_LIGHT if chosen else BRASS_DARK)
    if chosen:
        art.box(2, 2, w - 4, h - 4, BRASS)
    art.box(3 if chosen else 2, 3 if chosen else 2, w - (6 if chosen else 4), h - (6 if chosen else 4), WOOD_DARK)
    art.box(3, 38, w - 6, h - 41, PAPER)
    art.box(3, 38, w - 6, 1, PAPER_EDGE)
    return art.im


def sold(w=41, h=19):
    """A red seal over an item that was bought."""
    art = Art(w, h)
    art.box(1, 0, w - 2, h, INK)
    art.box(0, 1, w, h - 2, INK)
    art.box(1, 1, w - 2, h - 2, SEAL)
    art.box(3, 3, w - 6, h - 6, (232, 140, 116))
    art.box(4, 4, w - 8, h - 8, SEAL)
    return art.im


def slider(w=7, h=85):
    art = Art(w, h)
    rod(art, 0, 0, h, True)
    return art.im


def streak(colour, dark, w=176, h=30):
    """A broad brush stroke with a throwing star at the left."""
    art = Art(w, h)
    mark = small(stroke(w - 12, 20, 26))
    for shade, down in ((INK, 7), (colour, 5)):
        art.im.paste(Image.new("RGBA", mark.size, (*shade, 255)), (12, down), mark.getchannel("A"))
    art.box(22, 7, w - 60, 1, tuple(min(255, c + 46) for c in colour))
    for _ in range(9):  # drops of ink
        x = art.random.randint(w - 44, w - 6)
        art.box(x, art.random.choice((2, 3, 26, 27)), art.random.randint(1, 3), 1, dark)
    disc(art, 15, 15, 0, 14.5, INK)
    disc(art, 15, 15, 0, 13.5, (BRASS, BRASS_DARK))
    disc(art, 15, 15, 0, 11.5, PAPER)
    disc(art, 15, 15, 0, 9.5, dark)
    art.dots(11, 11, SHURIKEN, {"#": PAPER})
    return art.im


def window_images():
    images = dict(
        pause=pause(), confirm=confirm(), shop=shop(), resume=red(95, 36), leave=wood(126, 27),
        yes=wood(64, 32), no=red(64, 32), buy=red(50, 20), close=close(), cell=cell(False), cell_chosen=cell(True),
        sold=sold(), slider=slider(), result=result(), time=slip(84, 18), coins=slip(97, 36, True),
        grade=grade(), grade_wide=red(82, 34), defeat=off(88, 28), streak_1=streak((44, 86, 158), (28, 54, 108)),
        streak_2=streak((178, 48, 34), (120, 28, 24)), streak_3=streak((116, 44, 128), (74, 26, 86)))
    for name, w, h in (("music", 40, 21), ("voice", 59, 21), ("preload", 57, 18)):
        images[f"{name}_on"], images[f"{name}_off"] = red(w, h), off(w, h)
    return {f"window_{name}.png": image for name, image in images.items()}


# Bars over fighters, minions and towers
BARS = dict(own=((96, 200, 66), (172, 240, 112), (54, 140, 44)), ally=((58, 124, 226), (132, 190, 255), (34, 80, 164)),
            enemy=((218, 52, 40), (255, 128, 98), (150, 28, 28)))


def bar(kind, w):
    art = Art(w, 5)
    face, light, dark = BARS[kind]
    art.box(0, 0, w, 5, face)
    art.box(0, 0, w, 1, light)
    art.box(0, 1, w, 1, light)
    art.box(0, 4, w, 1, dark)
    return art.im


def groove(art, x, w):
    art.box(x, 0, w, 7, INK)
    art.box(x + 1, 1, w - 2, 5, (66, 48, 50))
    art.box(x + 1, 1, w - 2, 1, (44, 30, 34))


def fighter_back(level):
    if not level:
        art = Art(44, 7)
        groove(art, 0, 44)
        return art.im
    art = Art(58, 7)
    groove(art, 14, 44)
    art.box(0, 0, 15, 7, INK)
    art.box(1, 1, 13, 5, WOOD_DARK)
    x = 2
    for c in "LV" + str(level):
        art.dots(x, 1, GLYPHS[c].replace("/", "\n"), {"#": (255, 244, 214)})
        x += 4
    return art.im


def minion_back():
    art = Art(22, 7)
    groove(art, 0, 22)
    return art.im


def save(images, width, path):
    sheet, places = pack(images, width, gap=2)
    sheet.save(RES / f"{path}.png", optimize=True)
    (RES / f"{path}.plist").write_text(plist_frames(places, sheet.size, path.split("/")[-1]), encoding="utf-8")
    print(path, sheet.size)


def build():
    save(window_images(), 512, "BattleWindow")
    fighters = {"hp_bar.png": bar("own", 42), "hp_bar_b.png": bar("ally", 42), "hp_bar_r.png": bar("enemy", 42),
                "hp_bottom.png": fighter_back(0)}
    fighters.update({f"hp_bottom{i}.png": fighter_back(i) for i in range(1, 7)})
    save(fighters, 64, "UI/hpBar/hpBar")
    save({"flog_bar.png": bar("own", 20), "flog_bar_r.png": bar("enemy", 20), "flog_bar_buttom.png": minion_back()},
         32, "UI/hpBar/flogBar")
