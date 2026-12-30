#!/usr/bin/env python3
"""Builds the battle sheet (BattleUI): tower icons, scoreboard button and panels.

Everything here is drawn from the patterns below, in the select screen's style.
Needs Pillow. Usage: python3 tools/select_ui/build_battle_ui.py
"""
from PIL import Image, ImageDraw

from build_select_ui import CREAM, DARK, RES, S, pack, panel, plist_frames

# "#" light, "+" shade, "." empty. The game tints these per team.
SHAPES = dict(tower="""
##.##.##
########
.######.
.##..##.
.##..##.
.######.
.######.
.######.
.######.
########
########""", base="""
.....#.......
.....###.....
.....###.....
.....#.......
##.#####.##..
##.#####.##..
###########..
###########..
####+++####..
####+++####..
####+++####..""", ruin="""
........
........
........
........
......#.
.#......
.##..#..
.###.##.
.######.
########
########""")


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


def score_button():
    im = panel(34, 26)
    d = ImageDraw.Draw(im)
    for row in range(3):
        y = 7 + row * 5
        d.rectangle((7 * S, y * S, 9 * S - 1, (y + 2) * S - 1), fill=(236, 190, 66, 255))
        d.rectangle((11 * S, y * S, (27 - row * 3) * S - 1, (y + 2) * S - 1), fill=CREAM)
    return im


def main():
    images = {f"battle_{n}.png": shape(n) for n in SHAPES}
    images["battle_dot.png"] = Image.new("RGBA", (12, 12), (255, 255, 255, 255))
    images["battle_panel.png"] = panel(16, 16)
    images["battle_score.png"] = score_button()
    sheet, places = pack(images, 256, gap=2)
    sheet.save(RES / "BattleUI.png", optimize=True)
    (RES / "BattleUI.plist").write_text(plist_frames(places, sheet.size, "BattleUI"), encoding="utf-8")


if __name__ == "__main__":
    main()
