"""Frames for the game's own battle controls: player panel, minimap, buttons, joystick.

Original art in the same paper, ink, lacquer and brass as the rest of the battle sheet, drawn at
one pixel per game unit. Every picture has the size of the one it replaces, so nothing moves.
Used by build_battle_ui.py.
"""
import math

from build_battle_ui import (BRASS, BRASS_DARK, CORD, INK, PAPER, PAPER_EDGE, SEAL, WOOD, WOOD_DARK,
                             WOOD_LIGHT, Art, rod)

BRASS_LIGHT, NAVY, SLATE = (250, 222, 140), (38, 52, 84), (34, 28, 34)
HEALTH, HEALTH_LIGHT = (92, 160, 58), (142, 200, 84)
EXP, EXP_LIGHT = (52, 104, 176), (96, 152, 214)
PLAIN, SHADED = (206, 180, 132), (184, 154, 106)


def disc(art, cx, cy, inner, outer, colour, alpha=255, where=None):
    """A ring of whole pixels. A pair of colours gives light from the top left."""
    for y in range(max(0, int(cy - outer)), min(art.im.height, int(cy + outer) + 1)):
        for x in range(max(0, int(cx - outer)), min(art.im.width, int(cx + outer) + 1)):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            if not inner <= math.hypot(dx, dy) < outer or (where and not where(dx, dy)):
                continue
            c = colour if isinstance(colour[0], int) else colour[0 if dx + dy < 0 else 1]
            art.im.putpixel((x, y), (*c, alpha))


def lacquer(art, cx, cy, radius, colour=WOOD_DARK, grain=(74, 27, 24), alpha=255):
    disc(art, cx, cy, 0, radius, colour, alpha)
    for y in range(int(cy - radius) + 3, int(cy + radius) - 2, 5):
        half = int(math.sqrt(max(0, radius ** 2 - (y - cy) ** 2))) - 3
        start = art.random.randint(-half, 0) if half > 0 else 0
        art.box(int(cx) + start, y, min(half - start, art.random.randint(half // 2 + 1, half + 2)), 1, grain, alpha)


def rim(art, cx, cy, radius, alpha=255, where=None):
    """Brass edge, lacquer, ink: 5 units wide."""
    disc(art, cx, cy, radius - 5, radius - 4, INK, alpha, where)
    disc(art, cx, cy, radius - 4, radius - 2, (WOOD_LIGHT, WOOD), alpha, where)
    disc(art, cx, cy, radius - 2, radius - 1, (BRASS, BRASS_DARK), alpha, where)
    disc(art, cx, cy, radius - 1, radius, INK, alpha, where)


def ring():
    art = Art(44, 44)
    rim(art, 22, 22, 22)
    return art.done()


# The two special skills. 54 units wide, so the bar and the crest reach past the 44 unit button.
SPECIAL, MID = 54, 27
CHARGE, CHARGE_LIGHT = (44, 190, 255), (190, 244, 255)
TRACK = (66, 56, 72)
READY, READY_LIGHT = (255, 176, 32), (255, 240, 150)


def crescent(art, grow, inner, colour, shift=4, light=None):
    """The curved bar: thin at the ends, thick in the middle, on the right side."""
    for y in range(SPECIAL):
        for x in range(SPECIAL):
            dx, dy = x + 0.5 - MID, y + 0.5 - MID
            if dx * shift > 0 and math.hypot(dx, dy) >= inner and math.hypot(dx - shift, dy) < 22.5 + grow:
                near = light and math.hypot(dx, dy) < inner + 1.5
                art.im.putpixel((x, y), (*(light if near else colour), 255))


def special_frame():
    art = Art(SPECIAL, SPECIAL)
    crescent(art, 0, 17, INK, -1.5)  # gold crest on the left
    crescent(art, -1, 18, BRASS, -1.5, BRASS_LIGHT)
    crescent(art, 0.5, 17, INK)  # empty bar
    crescent(art, -0.5, 18, BRASS)
    crescent(art, -2, 18, TRACK)
    for y in (4, 45):  # clasps
        art.box(MID - 3, y, 6, 6, INK)
        art.box(MID - 2, y + 1, 4, 4, BRASS)
        art.box(MID - 1, y + 2, 2, 2, SEAL)
    art.box(2, MID - 3, 6, 6, INK)  # jewel
    art.box(3, MID - 2, 4, 4, SEAL)
    art.box(3, MID - 2, 2, 2, (244, 128, 100))
    return art.done()


def special_bar(colour, light):
    art = Art(SPECIAL, SPECIAL)
    crescent(art, -1, 17, colour)  # runs under the frame, which special_marks draws on top
    crescent(art, -2, 18, colour, light=light)
    return art.done()


def special_marks(uses):
    """The frame without the empty bar, and dark lines between the parts, two pixels wide without gaps."""
    art, bar = Art(SPECIAL, SPECIAL), Art(SPECIAL, SPECIAL)
    art.im = special_frame().resize((SPECIAL, SPECIAL), 0)
    crescent(bar, -2, 18, TRACK)
    for y in range(SPECIAL):
        for x in range(SPECIAL):
            if art.im.getpixel((x, y))[:3] == TRACK:
                art.im.putpixel((x, y), (*TRACK, 0))
    for i in range(1, uses):
        angle = math.pi * i / uses
        for y in range(SPECIAL):
            for x in range(SPECIAL):
                dx, dy = x + 0.5 - MID, y + 0.5 - MID
                if bar.im.getpixel((x, y))[3] and abs(dx * math.cos(angle) - dy * math.sin(angle)) <= 1:
                    art.im.putpixel((x, y), (*INK, 255))
    return art.done()


def special_glow():
    """The frame itself in solid gold, for the blink. It uses the frame's own pixels, so nothing dark
    shows between the two. Only the outer outline and the bar stay as they are."""
    art, frame = Art(SPECIAL, SPECIAL), Art(SPECIAL, SPECIAL)
    frame.im = special_frame().resize((SPECIAL, SPECIAL), 0)
    solid = lambda x, y: 0 <= x < SPECIAL and 0 <= y < SPECIAL and frame.im.getpixel((x, y))[3] > 0
    for y in range(SPECIAL):
        for x in range(SPECIAL):
            radius = math.hypot(x + 0.5 - MID, y + 0.5 - MID)
            if not solid(x, y) or frame.im.getpixel((x, y))[:3] == TRACK:
                continue
            is_outline = radius > 19 and not all(solid(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not is_outline:
                art.box(x, y, 1, 1, READY_LIGHT if radius < 19.5 else READY)
    return art.done()


def plate():
    art = Art(44, 44)
    disc(art, 22, 22, 0, 18, PAPER)
    disc(art, 22, 22, 16, 18, (SHADED, PLAIN))
    return art.done()


def blade(art):
    """A short sword from the lower left to the upper right."""
    parts = {}

    def bar(start, end, low, high, colour):  # runs along the diagonal, low..high is its width across
        for y in range(55):
            for x in range(55):
                along, across = x + (54 - y) - 54, x - (54 - y)
                if start <= along <= end and low <= across <= high:
                    parts[x, y] = colour
    bar(-10, 24, -2, 0, (250, 246, 232))
    bar(-10, 22, 1, 2, (176, 182, 190))
    for i in range(5):  # handle, wrapped in cord
        bar(-24 + 3 * i, -22 + 3 * i, -2, 2, CORD if i % 2 else (120, 28, 26))
    bar(-13, -10, -8, 8, BRASS)
    bar(-27, -25, -3, 3, BRASS)
    for x, y in parts:
        art.box(x - 1, y - 1, 3, 3, INK)
    for (x, y), colour in parts.items():
        art.box(x, y, 1, 1, colour)


def attack():
    art = Art(55, 55)
    lacquer(art, 27.5, 27.5, 24)
    disc(art, 27.5, 27.5, 18, 19, (BRASS_DARK, WOOD))
    rim(art, 27.5, 27.5, 27.5)
    blade(art)
    return art.done()


def stick_base():
    art = Art(80, 80)
    disc(art, 40, 40, 0, 35, INK, 96)
    disc(art, 40, 40, 23, 24, PAPER, 90)
    rim(art, 40, 40, 40, 215)
    for i in range(5):  # one arrow for each direction
        for x, y, w, h in ((40 - i - 1, 8 + i, 2 * i + 2, 1), (40 - i - 1, 71 - i, 2 * i + 2, 1),
                           (8 + i, 40 - i - 1, 1, 2 * i + 2), (71 - i, 40 - i - 1, 1, 2 * i + 2)):
            art.box(x, y, w, h, PAPER, 220)
    return art.done()


def stick():
    art = Art(50, 50)
    lacquer(art, 25, 25, 17, (124, 40, 32), WOOD, 235)
    disc(art, 25, 25, 9, 10, (BRASS_DARK, BRASS))
    disc(art, 25, 25, 0, 9, PAPER)
    disc(art, 25, 25, 0, 4, SEAL)
    rim(art, 25, 25, 21)
    return art.done()


def gear(add):
    if add:
        art = Art(14, 14)
        for grow, colour in ((1, INK), (0, BRASS)):
            art.box(5 - grow, 1 - grow, 4 + 2 * grow, 12 + 2 * grow, colour)
            art.box(1 - grow, 5 - grow, 12 + 2 * grow, 4 + 2 * grow, colour)
        art.box(5, 1, 4, 1, BRASS_LIGHT)
        art.box(1, 5, 4, 1, BRASS_LIGHT)
        return art.done()
    art = Art(36, 36)
    lacquer(art, 18, 18, 16)
    disc(art, 18, 18, 15, 16, INK)
    disc(art, 18, 18, 16, 17, (BRASS, BRASS_DARK))
    disc(art, 18, 18, 17, 18, INK)
    return art.done()


CENTRE = 54  # of the portrait and the two bars around it


def hills(art, x0, x1, base):
    """Ink-wash mountains with a red sun, painted on the paper."""
    disc(art, 137, 15, 0, 6, SEAL)
    for shade, height, peak, width in (((196, 176, 138), 24, 124, 26), ((164, 144, 112), 17, 142, 20), ((112, 94, 76), 11, 112, 22)):
        for x in range(x0, x1):
            h = int(height * max(0, 1 - abs(x - peak) / width) ** 1.3)
            art.box(x, base - h, 1, h, shade)
    for y in (base - 5, base - 9):  # mist
        art.box(x0 + 8, y, 18, 1, PAPER)
        art.box(x0 + 30, y + 2, 12, 1, PAPER)


def panel_back():
    """The hand scroll beside the portrait, with room for the coins."""
    art = Art(159, 106)
    art.box(CENTRE, 3, 99, 61, INK)
    art.box(CENTRE, 4, 99, 59, PAPER_EDGE)
    art.box(CENTRE, 5, 99, 57, PAPER)
    art.fibres(CENTRE, 6, 98, 54)
    hills(art, 100, 151, 42)
    art.box(CENTRE, 42, 98, 1, INK)
    art.box(CENTRE, 43, 98, 19, NAVY)
    for x in range(106, 150, 8):  # brocade
        art.box(x, 44, 2, 1, BRASS)
        art.box(x, 60, 2, 1, BRASS)
    rod(art, 152, 0, 67, True)
    disc(art, 113, 52.5, 0, 7, INK)  # coin with a square hole
    disc(art, 113, 52.5, 0, 6, (BRASS_LIGHT, BRASS))
    disc(art, 113, 52.5, 4, 5, BRASS_DARK)
    art.box(111, 51, 4, 4, INK)
    # what is seen of the two bars where they are empty
    disc(art, CENTRE, CENTRE, 0, 51, SLATE)
    return art.done()


def panel_front():
    """Covers everything but the groove for the two bars."""
    art = Art(108, 108)
    c = CENTRE
    lacquer(art, c, c, 38, (46, 34, 38), (56, 42, 44))
    disc(art, c, c, 35, 36, INK)
    disc(art, c, c, 36, 38, (WOOD_LIGHT, WOOD))
    disc(art, c, c, 38, 39, INK)
    disc(art, c, c, 47, 48, INK)
    disc(art, c, c, 48, 50, (BRASS, BRASS_DARK))
    disc(art, c, c, 50, 51, INK)
    for y in (3, 97):  # health on the left, experience on the right
        art.box(c - 3, y, 6, 8, INK)
        art.box(c - 2, y + 1, 4, 6, BRASS)
    return art.done()


def half(kind):
    """Half a ring, 98 units wide. The game turns the health one around its centre."""
    art = Art(98, 98)
    if kind == "track":
        disc(art, 49, 49, 36, 48.5, SLATE, where=lambda x, y: x > 0)
        return art.done()
    side = (lambda x, y: x < 0) if kind == "health" else (lambda x, y: x > 0)
    main, light = (HEALTH, HEALTH_LIGHT) if kind == "health" else (EXP, EXP_LIGHT)
    disc(art, 49, 49, 36, 48.5, main, where=side)
    disc(art, 49, 49, 43, 45.5, light, where=side)
    return art.done()


def minimap():
    art = Art(121, 65)
    x, w = 3, 112
    # the slip under the map, for the score
    art.box(x + 3, 42, w - 6, 23, INK)
    art.box(x + 4, 42, w - 8, 22, PAPER_EDGE)
    art.box(x + 5, 42, w - 10, 21, PAPER)
    art.fibres(x + 6, 47, w - 13, 15)
    art.box(x + 62, 48, 1, 13, SHADED)
    # the map
    art.box(x, 0, w, 45, INK)
    art.box(x + 1, 0, w - 2, 44, WOOD)
    art.box(x + 1, 0, w - 2, 1, WOOD_LIGHT)
    art.box(x + 1, 42, w - 2, 2, WOOD_DARK)
    art.box(x + 4, 3, w - 8, 38, BRASS_DARK)
    art.box(x + 5, 4, w - 10, 36, INK)
    art.box(x + 6, 5, w - 12, 34, PLAIN)
    for px, py, pw in ((14, 11, 20), (22, 13, 9), (70, 9, 24), (82, 11, 14), (40, 33, 26), (50, 35, 10), (88, 31, 12), (12, 34, 14)):
        art.box(x + px, py, pw, 1, SHADED)
    for cx in (x, x + w - 9):
        for cy in (0, 36):
            art.box(cx, cy, 9, 9, INK)
            art.box(cx + 1, cy + (cy > 0), 7, 7, BRASS)
            art.box(cx + 1, cy + (cy > 0), 7, 1, BRASS_LIGHT)
            art.box(cx + 3, cy + 3, 3, 3, BRASS_DARK)
    return art.done()


TOWER_DOT = """
..###..
.#ooo#.
#ooooo#
.#o+o#.
.#ooo#.
#ooooo#
#oo+oo#
#oo+oo#
#oo+oo#
#######"""
FIGHTER_DOT = """
..###..
.#ooo#.
#ooooo#
#ooooo#
#ooooo#
.#ooo#.
..###.."""
DOTS = dict(tower1=(TOWER_DOT, (62, 116, 206), (34, 78, 158)), tower2=(TOWER_DOT, (214, 58, 46), (130, 24, 20)),
            tower3=(TOWER_DOT, (136, 122, 106), (96, 84, 72)), player=(FIGHTER_DOT, (122, 214, 72), INK),
            com=(FIGHTER_DOT, (62, 116, 206), INK), enemy=(FIGHTER_DOT, (214, 58, 46), INK),
            guardian=(FIGHTER_DOT, (244, 176, 52), INK))


SCORE_ICONS = dict(kills=("""
oo.......oo
#oo.....oo#
.#oo...oo#.
..#oo.oo#..
...#ooo#...
...oo#oo...
.+oo#.#oo+.
.++#...#++.
.+++...+++.
++.......++
+.........+""", (120, 112, 108), CORD), deaths=("""
..#####..
.#######.
#########
#..###..#
#..###..#
####.####
.#######.
..#.#.#..
..#.#.#..""", INK, INK))


def score_icon(name):
    pattern, light, shade = SCORE_ICONS[name]
    art = Art(11, 11)
    art.dots(0 if name == "kills" else 1, 0 if name == "kills" else 1, pattern, {"#": INK, "o": light, "+": shade})
    return art.done()


def map_dot(name):
    pattern, light, shade = DOTS[name]
    art = Art(7, len(pattern.strip().split("\n")))
    art.dots(0, 0, pattern, {"#": INK, "o": light, "+": shade})
    return art.done()


def notice_end():
    art = Art(7, 26)
    rod(art, 0, 0, 26, True)
    return art.done()


def hud_images():
    images = dict(ring=ring(), special=special_frame(), special_charge=special_bar(CHARGE, CHARGE_LIGHT),
                  special_ready=special_bar(READY, READY_LIGHT), special_marks2=special_marks(2),
                  special_marks3=special_marks(3), special_glow=special_glow(), plate=plate(), attack=attack(), stick_base=stick_base(),
                  stick=stick(), gear=gear(False), gear_add=gear(True), panel_back=panel_back(),
                  panel_front=panel_front(), panel_health=half("health"), panel_exp=half("exp"),
                  panel_track=half("track"), minimap=minimap(), notice_end=notice_end())
    images.update({f"mini_{name}": map_dot(name) for name in DOTS})
    images.update({f"score_{name}": score_icon(name) for name in SCORE_ICONS})
    return {f"battle_{name}.png": image for name, image in images.items()}
