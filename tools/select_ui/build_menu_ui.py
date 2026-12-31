#!/usr/bin/env python3
"""Builds the menu sheet (MenuUI) and the pictures behind the menus (MenuBG, MenuSun).

For the main menu and the game mode screen. Original art in the paper, ink, lacquer and brass
of the battle panels, drawn at one pixel per game unit.
Needs Pillow. Usage: python3 tools/select_ui/build_menu_ui.py
"""
import math
import random

from PIL import Image

from battle_hud_art import BRASS_LIGHT, NAVY, PLAIN, SHADED, disc
from build_battle_ui import (BRASS, BRASS_DARK, CORD, INK, PAPER, PAPER_EDGE, SEAL, SHURIKEN, WOOD,
                             WOOD_DARK, WOOD_LIGHT, Art, rod)
from build_select_ui import RES, S, pack, plist_frames

BLUE, RED = (34, 78, 158), (186, 36, 30)
CARD_W, CARD_H = 112, 84
BG_W, BG_H = 760, 320  # wider than the widest phone; the sides are cut off

FIGHTER = """
..###..
.#####.
.#####.
..###..
.#####.
#######
#######
#######"""
ICONS = dict(
    skull=("""
...#########...
..###########..
.#############.
.#############.
.##...###...##.
.##...###...##.
.##...###...##.
.######.######.
..####...####..
...#########...
...#.##.##.#...
...#.##.##.#...
....#######....""", INK),
    mask=("""
#.............#
##...........##
##..#######..##
.#############.
.#############.
.###.#####.###.
.##....#....##.
.###...#...###.
.######.######.
..###.....###..
..##.#...#.##..
...##.....##...
....#######....""", RED),
    swords=("""
##...........##
###.........###
.###.......###.
..###.....###..
...###...###...
....###.###....
.....#####.....
......###......
.##..#####..##.
..#####.#####..
...###...###...
..#####.#####..
.##..#...#..##.""", INK),
    dice=("""
.#############.
#.............#
#..##.....##..#
#..##.....##..#
#.............#
#.....###.....#
#.....###.....#
#.....###.....#
#.............#
#..##.....##..#
#..##.....##..#
#.............#
.#############.""", INK),
    battle=("""
.........###
........####
.......####.
......####..
.....####...
.#..####....
.######.....
..####......
.######.....
###.##......
##..........""", PAPER),
    credits=("""
........###.
.......####.
......####..
.....####...
....####....
...####.....
..####......
..###.......
.##.........
.#..........
............""", INK),
    network=("""
...#####....
.##.....##..
#..#####..#.
..#.....#...
....###.....
...#...#....
.....#......
....###.....
.....#......
............
............""", INK),
    exit=("""
#######.....
#.....#.....
#.....#..#..
#........##.
#....######.
#....#######
#....######.
#........##.
#.....#..#..
#.....#.....
#######.....""", INK),
    skill=("""
.#########.
###########
.#########.
..#.....#..
..#.###.#..
..#.....#..
..#.###.#..
..#.....#..
.#########.
###########
.#########.""", PAPER),
    time=("""
...#####...
..#.....#..
.#...#...#.
#....#....#
#....#....#
#....###..#
#.........#
#.........#
.#.......#.
..#.....#..
...#####...""", INK),
    bond=("""
..##...##..
.####.####.
###########
###########
###########
.#########.
..#######..
...#####...
....###....
.....#.....""", SEAL),
    back=("""
.....##....
....###....
...###.....
..#########
.##########
..#########
...###.....
....###....
.....##....""", PAPER),
    news=("""
###########.
#.........#.
#.#######.#.
#.........#.
#.###.###.#.
#.###.....#.
#.###.###.#.
#.........#.
#.#######.#.
#.........#.
###########.""", PAPER),
    login=("""
....####....
...######...
...######...
...######...
....####....
............
..########..
.##########.
############
############
############""", PAPER))


def pattern_size(pattern):
    rows = pattern.strip().split("\n")
    return len(rows[0]), len(rows)


def icon(name):
    pattern, colour = ICONS[name]
    art = Art(*pattern_size(pattern))
    art.dots(0, 0, pattern, {"#": colour})
    return art.done()


def teams(left, right):
    """Small figures facing off: ours in blue, theirs in red."""
    step = 8 if left > 1 else 0
    width = 7 + step * (left - 1)
    other = 7 + step * (right - 1)
    art = Art(width + other + 14, 8)
    for i in range(left):
        art.dots(i * step, 0, FIGHTER, {"#": BLUE})
    for i in range(right):
        art.dots(width + 14 + i * step, 0, FIGHTER, {"#": RED})
    for i in range(6):  # a slash between the teams
        art.box(width + 9 - i, 1 + i, 1, 1, INK)
        art.box(width + 8 - i, 1 + i, 1, 1, INK)
    return art.done()


def copies():
    """The same figure three times, the outer two faint."""
    art = Art(27, 13)
    for x, y, colour in ((0, 4, (124, 146, 184)), (20, 4, (124, 146, 184)), (10, 2, BLUE)):
        art.dots(x, y, FIGHTER, {"#": colour})
    return art.done()


def card(selected):
    """A small hanging scroll. The chosen one has a gold frame and brighter paper."""
    art = Art(CARD_W, CARD_H)
    w, h = CARD_W, CARD_H
    body = (240, 222, 184) if selected else PAPER
    art.box(5, 3, w - 10, h - 6, INK)
    art.box(6, 3, w - 12, h - 7, BRASS if selected else (38, 52, 84))
    art.box(8, 5, w - 16, h - 11, BRASS_DARK)
    art.box(9, 5, w - 18, h - 12, body)
    for _ in range(150):
        x, y = art.random.randrange(10, w - 14), art.random.randrange(9, h - 10)
        change = art.random.choice((-12, 10))
        art.box(x, y, art.random.randint(1, 4), 1, tuple(min(255, c + change) for c in body))
    art.box(9, 7, w - 18, 1, SHADED)
    for x in range(12, w - 12, 8):  # brocade along the foot
        art.box(x, h - 9, 2, 1, BRASS_LIGHT if selected else BRASS_DARK)
    rod(art, 0, 0, w, False)
    rod(art, 0, h - 7, w, False)
    return art.done()


def chain():
    """Two crossed iron chains for a mode that isn't ready."""
    art = Art(CARD_W, CARD_H)
    w, h = CARD_W - 12, CARD_H - 18
    for flip in (False, True):
        steps = 15
        for i in range(steps):
            x = 6 + (w - 8) * i / (steps - 1)
            y = 8 + (h - 6) * i / (steps - 1)
            if flip:
                x = CARD_W - 8 - x
            x, y = int(x), int(y)
            if i % 2:
                art.box(x, y, 9, 5, INK)
                art.box(x + 1, y + 1, 7, 3, (142, 138, 136))
                art.box(x + 1, y + 1, 7, 1, (196, 192, 186))
                art.box(x + 3, y + 2, 3, 1, INK)
            else:
                art.box(x + 1, y - 1, 7, 7, INK)
                art.box(x + 2, y, 5, 5, (110, 106, 106))
                art.box(x + 2, y, 5, 1, (164, 160, 156))
                art.box(x + 4, y + 2, 1, 1, INK)
    return art.done()


def sign(w, h, main):
    """A main menu button: a hand scroll between two rods, with a seal at the left for the symbol."""
    art = Art(w, h)
    body = (240, 222, 184) if main else PAPER
    art.box(4, 2, w - 8, h - 4, INK)
    art.box(4, 3, w - 8, h - 6, BRASS_DARK if main else PAPER_EDGE)
    art.box(5, 4, w - 10, h - 8, body)
    art.fibres(8, 5, w - 16, h - 10)
    if main:  # a red brush stroke under the word
        for j in range(5):
            end = w - 20 - art.random.randint(0, 22)
            art.box(h + 6 + art.random.randint(0, 3), h - 12 + j, end - h - 6, 1, (208, 72, 54))
    art.box(7, 4, h - 6, h - 8, SEAL if main else PLAIN)
    art.box(7, 4, h - 6, 1, (222, 92, 76) if main else (222, 200, 156))
    art.box(h + 1, 4, 1, h - 8, SHADED)
    rod(art, 0, 0, h, True)
    rod(art, w - 7, 0, h, True)
    return art.done()


def plaque(w, h, lit=False):
    """A lacquered board for titles and small buttons."""
    art = Art(w, h)
    art.box(1, 0, w - 2, h, INK)
    art.box(0, 1, w, h - 2, INK)
    art.box(1, 1, w - 2, h - 2, BRASS if lit else BRASS_DARK)
    art.box(2, 2, w - 4, h - 4, (150, 46, 34) if lit else WOOD_DARK)
    art.box(2, 2, w - 4, 1, (196, 84, 58) if lit else WOOD)
    for y in range(6, h - 3, 5):
        x = art.random.randint(3, w // 3)
        art.box(x, y, art.random.randint(w // 3, w - x - 4), 1, (132, 38, 30) if lit else (74, 27, 24))
    for x in (3, w - 5):
        for y in (3, h - 5):
            art.box(x, y, 2, 2, BRASS_LIGHT if lit else BRASS)
    return art.done()


def picture_scroll(w=210, h=262):
    """The hanging scroll behind the fighter: a red sun over ink mountains."""
    art = Art(w, h)
    for i in range(26):  # cord
        for x in (w // 2 - i * 2, w // 2 + i * 2):
            art.box(x, i // 3, 2, 2, CORD if i % 4 < 2 else (132, 28, 26))
    art.box(8, 12, w - 16, h - 18, INK)
    art.box(9, 12, w - 18, h - 19, NAVY)
    for y in range(20, h - 12, 12):  # brocade on both sides
        for x in (13, w - 16):
            art.box(x + 1, y, 1, 3, BRASS)
            art.box(x, y + 1, 3, 1, BRASS)
    art.box(20, 24, w - 40, h - 46, BRASS_DARK)
    art.box(21, 25, w - 42, h - 48, PAPER)
    art.fibres(21, 25, w - 46, h - 48, 0.03)
    disc(art, w / 2, 96, 0, 58, (190, 48, 38))
    for y in range(44, 154):  # dry brush across the sun
        if art.random.random() < 0.3:
            art.box(w // 2 + art.random.randint(-56, 20), y, art.random.randint(4, 16), 1, (206, 74, 56))
    for shade, tall, peak, wide in (((196, 172, 130), 78, 62, 74), ((168, 144, 108), 56, 150, 66), ((120, 98, 78), 34, 40, 60)):
        for x in range(21, w - 21):
            top = int(tall * max(0, 1 - abs(x - peak) / wide) ** 1.25)
            art.box(x, h - 23 - top, 1, top, shade)
    rod(art, 0, 8, w, False)
    rod(art, 0, h - 8, w, False)
    return art.done()


def panel():
    """Dark board with a gold edge, stretched by the game (8 units stay fixed at each side)."""
    art = Art(20, 20)
    art.box(1, 0, 18, 20, INK)
    art.box(0, 1, 20, 18, INK)
    art.box(1, 1, 18, 18, BRASS_DARK)
    art.box(2, 2, 16, 16, (24, 16, 22))
    for x in (2, 16):
        for y in (2, 16):
            art.box(x, y, 2, 2, BRASS)
    return art.done()


def board():
    """Paper between two rods for long lists, stretched by the game (12 units stay fixed at each side)."""
    art = Art(40, 40)
    art.box(5, 3, 30, 34, INK)
    art.box(6, 3, 28, 33, NAVY)
    art.box(9, 5, 22, 29, BRASS_DARK)
    art.box(10, 5, 20, 28, PAPER)
    art.box(10, 8, 20, 1, SHADED)
    rod(art, 0, 0, 40, False)
    rod(art, 0, 33, 40, False)
    return art.done()


def window(w=234, h=252):
    """Plain paper behind the fighter on the skills screen."""
    art = Art(w, h)
    art.box(0, 0, w, h, PAPER)
    art.fibres(0, 0, w - 4, h, 0.03)
    for shade, tall, peak, wide in (((206, 182, 138), 74, 52, 80), ((184, 160, 120), 56, 186, 84)):
        for x in range(w):
            top = int(tall * max(0, 1 - abs(x - peak) / wide) ** 1.25) + 26
            art.box(x, h - top, 1, top, shade)
    return art.done()


def big_disc(size=150):
    """A white sun with dry brush gaps. The game tints it."""
    art = Art(size, size)
    disc(art, size / 2, size / 2, 0, size / 2, (255, 255, 255))
    for y in range(14, size - 14):
        if art.random.random() < 0.3:
            half = int(math.sqrt((size / 2) ** 2 - (y - size / 2) ** 2)) - 14
            art.box(size // 2 + art.random.randint(-half, half - 8), y, art.random.randint(5, 14), 1, (222, 214, 206))
    return art.done()


def window_frame(w=246, h=260):
    """Rods and lacquered boards around the window: rank above, skill text below."""
    art = Art(w, h)
    art.box(4, 3, w - 8, h - 6, INK)
    art.box(5, 3, w - 10, h - 6, WOOD)
    art.box(5, 3, 1, h - 6, WOOD_LIGHT)
    art.box(7, 3, w - 14, h - 6, BRASS_DARK)
    for y in (6, h - 29):
        art.box(8, y, w - 16, 23, WOOD_DARK)
        for line in range(y + 5, y + 21, 5):
            x = art.random.randint(12, w // 3)
            art.box(x, line, art.random.randint(w // 3, w - x - 12), 1, (74, 27, 24))
    art.d.rectangle((8, 30, w - 9, h - 31), fill=(0, 0, 0, 0))
    rod(art, 0, 0, w, False)
    rod(art, 0, h - 7, w, False)
    return art.done()


def coin(lit):
    art = Art(15, 15)
    light, main, dark = (BRASS_LIGHT, BRASS, BRASS_DARK) if lit else ((214, 206, 196), (158, 150, 144), (104, 98, 96))
    disc(art, 7.5, 7.5, 0, 7.5, INK)
    disc(art, 7.5, 7.5, 0, 6.5, (light, main))
    disc(art, 7.5, 7.5, 4.5, 5.5, dark)
    art.box(6, 6, 3, 3, INK)
    return art.done()


def slip(w=102, h=22):
    """A paper slip for a number."""
    art = Art(w, h)
    art.box(1, 0, w - 2, h, INK)
    art.box(0, 1, w, h - 2, INK)
    art.box(1, 1, w - 2, h - 2, PAPER_EDGE)
    art.box(2, 2, w - 4, h - 4, (240, 222, 184))
    art.fibres(3, 3, w - 9, h - 6)
    art.box(24, 3, 1, h - 6, SHADED)
    return art.done()


def ribbon(w=124, h=20):
    """A small paper strip between two rods, for the line under the title."""
    art = Art(w, h)
    art.box(4, 2, w - 8, h - 4, INK)
    art.box(4, 3, w - 8, h - 6, PAPER_EDGE)
    art.box(5, 4, w - 10, h - 8, (240, 222, 184))
    rod(art, 0, 0, h, True)
    rod(art, w - 7, 0, h, True)
    return art.done()


def lantern():
    """A paper lantern on a cord, for both sides of the title."""
    art = Art(38, 84)
    for y in range(26):
        art.box(18, y, 2, 1, CORD if y % 4 < 2 else (132, 28, 26))
    for y in range(40):
        half = int(9 + 8 * math.sin(math.pi * (y + 4) / 47))
        shade = y % 6 == 5  # the ribs
        art.box(19 - half - 1, 28 + y, half * 2 + 2, 1, INK)
        art.box(19 - half, 28 + y, half * 2, 1, (176, 58, 34) if shade else (226, 92, 44))
        art.box(19 - half // 2, 28 + y, half, 1, (226, 112, 54) if shade else (255, 176, 84))
    for y in (25, 66):
        art.box(10, y, 18, 5, INK)
        art.box(11, y + 1, 16, 3, WOOD)
        art.box(11, y + 1, 16, 1, WOOD_LIGHT)
        art.box(17, y + 1, 4, 3, BRASS)
    for x in (15, 18, 21):  # tassel
        art.box(x, 71, 2, 10 + (x == 18) * 3, CORD if x == 18 else (150, 34, 28))
    return art.done()


def sun(size=250):
    """The low sun behind the title, inside one dry brush stroke."""
    rng = random.Random(5)
    art = Art(size, size)
    middle = size / 2
    for y in range(size):
        for x in range(size):
            dx, dy = x + 0.5 - middle, y + 0.5 - middle
            r = math.hypot(dx, dy)
            if r < 92:
                art.im.putpixel((x, y), (*((226, 78, 48) if dy < -34 else (212, 62, 42) if dy < 26 else (190, 46, 38)), 255))
            turn = (math.degrees(math.atan2(dy, dx)) + 420) % 360 / 360  # the stroke starts thick and dries out
            width = 12 - 8 * turn
            if turn < 0.93 and abs(r - 108 - 4 * turn) < width / 2 and (turn < 0.5 or int(r) % 3 or rng.random() > turn):
                art.im.putpixel((x, y), (*PAPER, 255))
    for y, x, w in ((150, 30, 90), (154, 52, 120), (172, 96, 110), (176, 74, 84), (194, 70, 96)):  # mist
        for i in range(x, x + w):
            if art.im.getpixel((i, y))[:3] != PAPER and art.im.getpixel((i, y))[3]:
                art.box(i, y, 1, 2, (232, 124, 82))
    return art.im


def stars(count):
    """One to three throwing stars for the difficulty."""
    art = Art(count * 11 - 2, 9)
    for i in range(count):
        art.dots(i * 11, 0, SHURIKEN, {"#": (255, 255, 255)})
    return art.done()


def background():
    """Dusk over a mountain village, in the reds of the character select screen."""
    rng = random.Random(7)
    im = Image.new("RGB", (BG_W, BG_H))
    px = im.load()
    sky = [(0, (52, 20, 34)), (90, (104, 34, 42)), (170, (164, 66, 50)), (215, (206, 112, 66)), (320, (206, 112, 66))]
    order = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))

    def shade(y):
        for (a, c), (b, d) in zip(sky, sky[1:]):
            if a <= y <= b:
                return [c[i] + (d[i] - c[i]) * (y - a) / (b - a) for i in range(3)]
        return sky[-1][1]

    for y in range(BG_H):  # few colours, blended with a dot pattern
        c = shade(y)
        for x in range(BG_W):
            t = (order[y % 4][x % 4] / 16 - 0.5) * 9
            px[x, y] = tuple(max(0, min(255, int((v + t) // 9 * 9))) for v in c)
    for _ in range(70):
        x, y = rng.randrange(BG_W), rng.randrange(110)
        px[x, y] = rng.choice(((236, 190, 150), (176, 104, 96)))

    def fill(x, top, colour, bottom=BG_H):
        for y in range(max(0, int(top)), min(BG_H, bottom)):
            if 0 <= x < BG_W:
                px[x, y] = colour

    def box(x, y, w, h, colour):
        for i in range(x, x + w):
            fill(i, y, colour, y + h)

    def ridge(base, tall, colour, seed, rough):
        r = random.Random(seed)
        waves = [(r.uniform(0.004, 0.012) * (k + 1), r.uniform(0, 6.3), 1 / (k + 1)) for k in range(4)]
        for x in range(BG_W):
            v = sum(math.sin(x * f + p) * a for f, p, a in waves)
            fill(x, base - tall * (0.5 + v / 4) - (x * 7919 % 5) * rough, colour)

    ridge(214, 96, (140, 58, 52), 3, 0.3)
    for y, x, w in ((176, 30, 150), (184, 90, 210), (190, 420, 200), (182, 500, 130), (196, 610, 140)):  # mist
        for j in range(3):
            box(x + j * 9, y + j * 2, w - j * 24, 1, (206, 122, 82))
    ridge(236, 74, (100, 40, 46), 11, 0.4)
    ridge(258, 48, (68, 28, 38), 23, 0.6)

    def roof(cx, y, half, colour):
        """A curved, tiled roof with raised corners."""
        for i in range(-half, half + 1):
            t = abs(i) / half
            top = y + int(9 * t ** 0.6) - (3 if t > 0.93 else 1 if t > 0.82 else 0)
            fill(cx + i, top, colour, y + 12)

    dark, wall, lamp, glow = (34, 16, 26), (46, 22, 30), (255, 196, 96), (232, 132, 62)
    for cx, floors, half, ground in ((90, 3, 30, 262), (664, 4, 32, 258), (566, 1, 34, 268), (200, 1, 38, 270),
                                     (290, 2, 26, 272), (462, 2, 28, 272), (380, 1, 40, 268), (12, 1, 36, 270), (740, 1, 34, 270)):
        y = ground
        for floor in range(floors):
            size = half - floor * 5
            y -= 16
            box(cx - size + 8, y, size * 2 - 16, 18, wall)
            for w in range(cx - size + 12, cx + size - 14, 9):
                if rng.random() < 0.7:
                    box(w, y + 5, 4, 5, lamp)
                    box(w, y + 9, 4, 1, glow)
            y -= 10
            roof(cx, y, size, dark)
        if floors > 2:
            box(cx, y - 14, 1, 15, dark)
            box(cx - 1, y - 9, 3, 1, dark)
    for x in range(BG_W):
        fill(x, 266 + 3 * math.sin(x / 31) + x * 31 % 3, (26, 14, 22))
    for x0, height, lean in ((26, 190, 10), (44, 240, 16), (8, 150, 4), (738, 230, -14), (752, 170, -6), (718, 140, -9)):  # bamboo
        for i in range(height):
            x = int(x0 + lean * (i / height) ** 2)
            box(x, BG_H - i, 4, 1, (22, 12, 20) if i % 26 else (70, 32, 38))
            if i > 60 and i % 26 == 3:
                for k in range(rng.randint(3, 5)):  # a tuft of narrow, hanging leaves
                    side, length, drop = rng.choice((-1, 1)), rng.randint(9, 20), rng.uniform(0.3, 1.3)
                    for n in range(length):
                        width = 2 if 2 < n < length - 4 else 1
                        box(int(x + 2 + side * n), int(BG_H - i + n * drop * n / length), 1, width, (22, 12, 20))
    return im


def main():
    images = {f"menu_icon_{n}.png": icon(n) for n in ICONS}
    images.update({
        "menu_mode_1.png": teams(1, 1), "menu_mode_3.png": teams(3, 3), "menu_mode_4.png": teams(4, 4),
        "menu_mode_copies.png": copies(), "menu_card.png": card(False), "menu_card_on.png": card(True),
        "menu_chain.png": chain(), "menu_sign.png": sign(150, 32, False), "menu_sign_main.png": sign(178, 46, True),
        "menu_title.png": plaque(136, 24), "menu_button.png": plaque(70, 24), "menu_level.png": plaque(76, 28),
        "menu_level_on.png": plaque(76, 28, True), "menu_start.png": plaque(92, 36, True),
        "menu_picture.png": picture_scroll(), "menu_panel.png": panel(),
        "menu_board.png": board(), "menu_coin.png": coin(True), "menu_coin_off.png": coin(False),
        "menu_slip.png": slip(), "menu_purse.png": plaque(68, 22), "menu_awaken.png": plaque(76, 22, True),
        "menu_go.png": plaque(72, 46, True), "menu_skill.png": plaque(44, 46),
        "menu_lantern.png": lantern(), "menu_ribbon.png": ribbon(), "menu_tap.png": plaque(150, 34, True),
        "menu_dot.png": Image.new("RGBA", (12, 12), (255, 255, 255, 255))})
    images.update({f"menu_stars_{n}.png": stars(n) for n in (1, 2, 3)})
    sheet, places = pack(images, 1024, gap=2)
    sheet.save(RES / "MenuUI.png", optimize=True)
    (RES / "MenuUI.plist").write_text(plist_frames(places, sheet.size, "MenuUI"), encoding="utf-8")
    # The skills window is large, so its sheet has one pixel per game unit
    images = {"menu_window.png": window(), "menu_disc.png": big_disc(), "menu_frame.png": window_frame()}
    images = {name: im.resize((im.width // S, im.height // S), Image.NEAREST) for name, im in images.items()}
    window_sheet, places = pack(images, 512, gap=2)
    window_sheet.save(RES / "MenuWindow.png", optimize=True)
    (RES / "MenuWindow.plist").write_text(plist_frames(places, window_sheet.size, "MenuWindow"), encoding="utf-8")
    background().quantize(128, dither=Image.NONE).convert("RGB").save(RES / "MenuBG.png", optimize=True)
    sun().save(RES / "MenuSun.png", optimize=True)
    print("MenuUI", sheet.size)


if __name__ == "__main__":
    main()
