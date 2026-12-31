#!/usr/bin/env python3
"""Builds the battle sheet (BattleUI): tower icons, effect icons, scoreboard button and panels.

Everything here is original and drawn from the patterns below: paper scrolls, brush strokes,
lacquered wood, brass and seal stamps.
Needs Pillow. Usage: python3 tools/select_ui/build_battle_ui.py
"""
import random

from PIL import Image, ImageChops, ImageDraw

from build_select_ui import DARK, RES, S, pack, plist_frames

# "#" light, "+" shade, "." empty. The game tints these per team.
SHAPES = dict(tower="""
.....#.....
...#####...
.#########.
#..+++++..#
...##+##...
...#####...
.#########.
#..+++++..#
..###+###..
..##+++##..
..##+++##..""", base="""
..#.......#..
...#######...
.###########.
#..+++++++..#
...##+#+##...
..#########..
.###########.
#..+++++++..#
..##+###+##..
.#####+#####.
.####+++####.
#####+++#####""", ruin="""
...........
...........
...........
......#....
.#....##...
.##..#+....
..##..#..#.
..#+#...##.
.##+##.#+#.
###########""")

GREEN, GOLD, BLUE, CYAN, VIOLET, RED = (
    (98, 214, 108), (255, 196, 64), (92, 158, 255), (104, 224, 232), (184, 140, 255), (255, 92, 84))

# Effects on the player's fighter: ink color, then the symbol
BUFFS = dict(
    heal=(GREEN, """
...###...
...###...
...###...
#########
#########
#########
...###...
...###...
...###..."""), chakra=(CYAN, """
....#....
...###...
..##.##..
.##...##.
##..#..##
.##...##.
..##.##..
...###...
....#...."""), power=(GOLD, """
....#....
...###...
..#####..
.#######.
#########
...###...
...###...
...###...
...###..."""), form=(VIOLET, """
....#....
....#....
...###...
#########
.#######.
..#####..
..#####..
.###.###.
.#.....#."""), armor=(BLUE, """
#########
##.....##
##.###.##
##.###.##
##.###.##
.##.#.##.
.##...##.
..##.##..
...###..."""), hidden=(CYAN, """
........#
..####.#.
.#...##..
#...##..#
#..###..#
#..##...#
..##...#.
.#.####..
#........"""), speed=(GOLD, """
##..##...
.##..##..
..##..##.
...##..##
....##..#
...##..##
..##..##.
.##..##..
##..##..."""), bleed=(RED, """
....#....
....#....
...###...
..#####..
.#######.
.#.#####.
.#.#####.
.##.###..
..#####.."""), slow=(RED, """
...###...
...###...
...###...
...###...
#########
.#######.
..#####..
...###...
....#...."""))


PAPER, PAPER_EDGE, INK = (228, 207, 164), (150, 112, 68), (44, 30, 28)
WOOD, WOOD_DARK, WOOD_LIGHT = (104, 38, 30), (58, 20, 20), (150, 62, 44)
BRASS, BRASS_DARK, SEAL, CORD = (222, 176, 84), (140, 96, 40), (178, 40, 34), (196, 52, 42)
INK_COLORS = {GREEN: (34, 108, 52), GOLD: (150, 88, 8), BLUE: (34, 72, 150),
              CYAN: (14, 100, 118), VIOLET: (98, 52, 150), RED: (172, 34, 30)}


class Art:
    """A picture drawn one game unit at a time, then enlarged for the sheet."""

    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w, h))
        self.d = ImageDraw.Draw(self.im)
        self.random = random.Random(w * 1000 + h)

    def box(self, x, y, w, h, colour, alpha=255):
        if w > 0 and h > 0:
            self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=(*colour, alpha))

    def dots(self, x, y, pattern, colours):
        for j, row in enumerate(pattern.strip().split("\n")):
            for i, c in enumerate(row):
                if c in colours:
                    self.box(x + i, y + j, 1, 1, colours[c])

    def fibres(self, x, y, w, h, amount=0.05):
        """Short, faint strands that make a flat fill look like handmade paper."""
        for _ in range(int(w * h * amount)):
            i, j = x + self.random.randrange(w), y + self.random.randrange(h)
            shade = self.random.choice([(214, 190, 144), (240, 222, 184)])
            self.box(i, j, min(self.random.randint(1, 4), x + w - i), 1, shade)

    def done(self):
        return self.im.resize((self.im.width * S, self.im.height * S), Image.NEAREST)


SHURIKEN = """
....#....
....#....
...###...
..##.##..
###...###
..##.##..
...###...
....#....
....#...."""


def rod(art, x, y, length, vertical):
    """A lacquered scroll rod with brass caps, 7 units thick."""
    for i, colour in enumerate([WOOD_DARK, WOOD, WOOD_LIGHT, WOOD, WOOD, WOOD_DARK, INK]):
        art.box(*((x + i, y, 1, length) if vertical else (x, y + i, length, 1)), colour)
    for end in (0, length - 4):
        for i, colour in enumerate([BRASS_DARK, BRASS, (250, 222, 140), BRASS, BRASS, BRASS_DARK, INK]):
            art.box(*((x + i, y + end, 1, 4) if vertical else (x + end, y + i, 4, 1)), colour)


def tower_scroll(w=267, h=32):
    """A hand scroll, unrolled sideways between two rods."""
    art = Art(w, h)
    art.box(5, 2, w - 10, h - 4, PAPER_EDGE)
    art.box(5, 3, w - 10, h - 6, PAPER)
    art.fibres(8, 4, w - 16, h - 8)
    for x in range(5, w - 5):
        if art.random.random() < 0.12:  # worn edges
            art.box(x, 2 if x % 2 else h - 3, 1, 1, (120, 86, 52))
    art.box(7, 3, 2, h - 6, (196, 170, 124))
    art.box(w - 9, 3, 2, h - 6, (196, 170, 124))
    rod(art, 0, 0, h, True)
    rod(art, w - 7, 0, h, True)
    middle = w // 2
    art.d.ellipse((middle - 7, h // 2 - 7, middle + 7, h // 2 + 7), fill=(*SEAL, 255))
    art.dots(middle - 4, h // 2 - 4, SHURIKEN, {"#": PAPER})
    return art.done()


def board_edge(top, w=184):
    """Left half of a hanging scroll's top or bottom; the game mirrors it for the right half."""
    art = Art(w, 18 if top else 14)
    y = 7 if top else 3
    if top:  # the cord it hangs from
        for i in range(60):
            art.box(w - 1 - i, i // 9, 1, 2, CORD if i % 4 < 2 else (132, 28, 26))
    art.box(5, y + 4 if top else 0, w - 5, 7 if top else 6, (38, 52, 84))
    for x in range(8, w, 8):  # brocade band
        art.box(x, y + 8 if top else 1, 2, 1, BRASS)
        art.box(x + 4, y + 9 if top else 2, 2, 1, (92, 112, 156))
    rod(art, 0, y, w + 4, False)
    return art.done()


def board_body(w=184):
    """One line of the scroll, stretched to the height of the list."""
    art = Art(w, 2)
    art.box(5, 0, w - 5, 2, (38, 52, 84))
    art.box(9, 0, 1, 2, BRASS_DARK)
    art.box(10, 0, w - 10, 2, PAPER)
    art.box(10, 0, 2, 2, (206, 182, 136))
    return art.done()


def stroke(w, h, taper):
    """A white brush stroke with a dry, ragged end. The game tints it."""
    art = Art(w, h)
    for j in range(h):
        start = art.random.randint(0, 1) if j in (0, h - 1) else 0
        end = w - (art.random.randint(0, taper) if j % 2 else art.random.randint(0, taper // 2))
        art.box(start, j, end - start, 1, (255, 255, 255) if j < h - 1 else (214, 214, 214))
        if taper and j % 3 == 1:  # a dry gap where the bristles split
            art.box(end - taper, j, art.random.randint(4, taper - 3), 1, (0, 0, 0), 0)
    return art.done()


def score_button():
    """A rolled scroll tied with a cord, on a lacquered plaque."""
    art = Art(34, 26)
    art.box(1, 0, 32, 26, INK)
    art.box(0, 1, 34, 24, INK)
    art.box(1, 1, 32, 24, BRASS_DARK)
    art.box(2, 2, 30, 22, WOOD_DARK)
    art.box(2, 2, 30, 1, WOOD)
    for y in (6, 13, 19):
        art.box(3, y, 28, 1, (74, 27, 24))
    art.box(5, 8, 24, 11, INK)
    art.box(7, 9, 20, 9, PAPER)
    art.box(7, 9, 20, 2, (244, 230, 196))
    art.box(7, 15, 20, 3, (192, 164, 116))
    for x in (5, 27):
        art.box(x, 7, 2, 13, BRASS)
        art.box(x, 17, 2, 3, BRASS_DARK)
    art.box(15, 8, 4, 11, CORD)
    art.box(16, 8, 1, 11, (232, 104, 84))
    art.box(13, 19, 3, 3, CORD)
    art.box(18, 19, 3, 3, CORD)
    return art.done()


def upgrade_tag(ready):
    """A wooden prayer tag with a brush arrow: lit when the upgrade can be bought."""
    art = Art(32, 32)
    wood, dark, light = ((206, 134, 52), (136, 78, 28), (240, 180, 92)) if ready else ((92, 78, 70), (60, 50, 46), (116, 100, 90))
    ink = (150, 24, 22) if ready else (48, 40, 38)
    for j in range(32):  # five-sided tag with a peaked top
        half = min(15, 5 + j * 2)
        art.box(16 - half - 1, j, half * 2 + 2, 1, INK)
    for j in range(1, 31):
        half = min(14, 3 + j * 2)
        art.box(16 - half, j, half * 2, 1, wood if j < 28 else dark)
    for x, y, w in ((4, 11, 9), (19, 9, 8), (3, 18, 5), (24, 20, 5), (8, 26, 13)):
        art.box(x, y, w, 1, dark)
    art.box(3, 7, 26, 1, light)
    art.box(14, 3, 4, 3, INK)
    art.box(15, 0, 2, 4, CORD if ready else (110, 60, 54))
    art.dots(8, 9, """
.......##.......
......####......
.....######.....
....########....
...####..####...
..####....####..
.####......####.
.###...##...###.
......####......
.....######.....
....########....
...####..####...
..####....####..
.####......####.
.###........###.""", {"#": ink})
    return art.done()


def buff(name):
    """A paper charm with the effect's symbol in ink."""
    colour, symbol = BUFFS[name]
    ink = INK_COLORS[colour]
    art = Art(17, 17)
    art.box(1, 0, 15, 17, INK)
    art.box(0, 1, 17, 15, INK)
    art.box(1, 1, 15, 15, PAPER)
    art.box(1, 1, 15, 2, ink)
    art.box(1, 14, 15, 2, ink)
    art.box(1, 3, 15, 1, (244, 230, 196))
    art.dots(4, 4, symbol, {"#": ink})
    return art.done()


def shape(name):
    rows = [r for r in SHAPES[name].strip().split("\n")]
    width = max(len(r.rstrip(".")) for r in rows)
    im = Image.new("RGBA", ((width + 2) * S, (len(rows) + 2) * S))
    d = ImageDraw.Draw(im)
    cells = [(i, j, c) for j, r in enumerate(rows) for i, c in enumerate(r) if c != "."]
    for i, j, _ in cells:
        d.rectangle((i * S, j * S, (i + 3) * S - 1, (j + 3) * S - 1), fill=DARK)
    for i, j, c in cells:
        x, y = (i + 1) * S, (j + 1) * S
        d.rectangle((x, y, x + S - 1, y + S - 1), fill=(255, 255, 255, 255) if c == "#" else (110, 110, 110, 255))
    return im


def ink_font():
    """The pixel font without its shadow, for dark text on paper."""
    sheet = Image.open(RES / "Fonts/pixel.png").convert("RGBA")
    # The face is white and the shadow is black, so brightness separates them.
    face = Image.new("RGBA", sheet.size, (255, 255, 255, 0))
    face.putalpha(ImageChops.multiply(sheet.convert("RGB").convert("L"), sheet.getchannel("A")))
    face.save(RES / "Fonts/ink.png", optimize=True)
    text = (RES / "Fonts/pixel.fnt").read_text(encoding="utf-8")
    (RES / "Fonts/ink.fnt").write_text(text.replace("pixel.png", "ink.png"), encoding="utf-8")


def main():
    images = {f"battle_{n}.png": shape(n) for n in SHAPES}
    images.update({f"battle_buff_{n}.png": buff(n) for n in BUFFS})
    images["battle_dot.png"] = Image.new("RGBA", (12, 12), (255, 255, 255, 255))
    images["battle_score.png"] = score_button()
    images["battle_tower_scroll.png"] = tower_scroll()
    images["battle_board_top.png"] = board_edge(True)
    images["battle_board_bottom.png"] = board_edge(False)
    images["battle_board_body.png"] = board_body()
    images["battle_health.png"] = stroke(36, 6, 0)
    images["battle_banner.png"] = stroke(100, 16, 16)
    images["battle_upgrade_ready.png"] = upgrade_tag(True)
    images["battle_upgrade_wait.png"] = upgrade_tag(False)
    from battle_hud_art import hud_images
    images.update(hud_images())
    sheet, places = pack(images, 1024, gap=2)
    sheet.save(RES / "BattleUI.png", optimize=True)
    (RES / "BattleUI.plist").write_text(plist_frames(places, sheet.size, "BattleUI"), encoding="utf-8")
    ink_font()
    from battle_window_art import build
    build()


if __name__ == "__main__":
    main()
