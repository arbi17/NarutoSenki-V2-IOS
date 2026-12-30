#!/usr/bin/env python3
"""Builds the character select sheet (SelectUI) and its pixel font.

Portraits are cut from the larger art already in the game's Select and Record
sheets, all at the same pixel size, so they look alike. Those sheets are only
read. Needs Pillow. Usage: python3 tools/select_ui/build_select_ui.py

To add a fighter, add a line to portrait_crops.json:
  "Name": ["half" or "full", left, top, 1 to mirror]
"""
import json
import pathlib
import plistlib
import re
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent.parent / "projects/NarutoSenki/Resources"
sys.path.insert(0, str(HERE.parent / "localization"))
from build_labels import pack, plist_frames  # noqa: E402

FONT = HERE.parent / "localization/fonts/Jersey10-Regular.ttf"
S = 3  # sheet pixels per screen unit for panels, buttons and icons
TILE_W, TILE_H, SLANT = 70, 130, 12
DARK, EDGE, FILL, CREAM = (10, 8, 12, 255), (196, 150, 70, 255), (22, 20, 26, 228), (244, 234, 212, 255)
COLORS = {
    "Frontliner": (92, 158, 222), "Bruiser": (232, 130, 62), "Assassin": (222, 74, 84),
    "Ranged": (236, 190, 66), "Summoner": (160, 124, 224), "Controller": (64, 190, 170),
    "Support": (112, 200, 84),
}
SHORT = {"Frontliner": "Front", "Summoner": "Summon", "Controller": "Control"}
ICONS = dict(
Frontliner="""...........
.#########.
.####.####.
.####.####.
.##.....##.
.####.####.
.####.####.
..###.###..
..#######..
...#####...
.....#.....""",
Bruiser="""...........
..##.##.##.
.###.##.###
.###.##.###
.##########
.##########
.##########
..########.
...######..
...######..
...........""",
Assassin="""..........#
........###
.......###.
......###..
.....###...
....###....
.#.###.....
.####......
..###......
.##.##.....
##.........""",
Ranged="""....###....
..##...##..
.#...#...#.
.#...#...#.
#....#....#
#.#######.#
#....#....#
.#...#...#.
.#...#...#.
..##...##..
....###....""",
Summoner="""....###....
...#####...
...#####...
...#####...
....###....
.###...###.
#####.#####
#####.#####
#####.#####
.###...###.
...........""",
Controller=""".####.####.
##.......##
#.........#
#...###...#
...#####...
...#####...
...#####...
#...###...#
#.........#
##.......##
.####.####.""",
Support="""....###....
....###....
....###....
....###....
###########
###########
###########
....###....
....###....
....###....
....###....""")


def numbers(text):
    return list(map(int, re.findall(r"-?\d+", text)))


def frame(sheet, key):
    d = plistlib.loads((RES / f"{sheet}.plist").read_bytes())["frames"][key]
    x, y, w, h = numbers(d.get("textureRect") or d["frame"])
    im = Image.open(RES / f"{sheet}.png").convert("RGBA")
    if d.get("textureRotated") or d.get("rotated"):
        return im.crop((x, y, x + h, y + w)).rotate(90, expand=True)
    return im.crop((x, y, x + w, y + h))


def slanted(inset):
    m = Image.new("L", (TILE_W, TILE_H), 0)
    w, h, k = TILE_W - 1, TILE_H - 1, inset * 1.1
    ImageDraw.Draw(m).polygon([(SLANT + k, inset), (w - inset, inset), (w - SLANT - k, h - inset), (inset, h - inset)], fill=255)
    return m


def tile(name, src, x, y, mirror):
    art = frame("Select" if src == "half" else "Record", f"{name}_{src}.png")
    if mirror:
        art = art.transpose(Image.FLIP_LEFT_RIGHT)
    face = Image.new("RGBA", (TILE_W, TILE_H))
    for j in range(TILE_H):
        t = j / TILE_H
        face.paste((round(74 - 34 * t), round(84 - 38 * t), round(112 - 50 * t), 255), (0, j, TILE_W, j + 1))
    face = Image.alpha_composite(face, art.crop((x, y, x + TILE_W, y + TILE_H)))
    out = Image.new("RGBA", (TILE_W, TILE_H))
    for colour, inset in (((12, 10, 14, 255), 0), ((236, 222, 164, 255), 2), ((12, 10, 14, 255), 4)):
        out.paste(colour, (0, 0), slanted(inset))
    out.paste(face, (0, 0), slanted(5))
    return out


def icon(role, colour, back=None):
    pad = 2 if back else 0
    im = Image.new("RGBA", ((11 + 2 * pad) * S,) * 2, back or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for j, row in enumerate(ICONS[role].split("\n")):
        for i, ch in enumerate(row):
            if ch == "#":
                x, y = (i + pad) * S, (j + pad) * S
                d.rectangle((x, y, x + S - 1, y + S - 1), fill=colour)
    return im


def panel(w, h, fill=FILL, edge=EDGE):
    im = Image.new("RGBA", (w * S, h * S))
    d = ImageDraw.Draw(im)
    for colour, o in ((DARK, 0), (edge, 1), (fill, 2)):
        for a, b in ((2, 0), (0, 2), (1, 1)):
            d.rectangle(((o + a) * S, (o + b) * S, (w - o - a) * S - 1, (h - o - b) * S - 1), fill=colour)
    return im


def text(im, cx, y, string, size, colour, shadow=True):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONT), size * S)
    if shadow:
        d.text((cx * S + 2, y * S + 2), string, font=f, fill=DARK, anchor="ma")
    d.text((cx * S, y * S), string, font=f, fill=colour, anchor="ma")


def filter_button(role, on):
    colour = COLORS.get(role, (236, 220, 180)) + (255,)
    im = panel(46, 35, colour if on else FILL)
    ink = (20, 16, 18, 255) if on else CREAM
    if role == "All":
        text(im, 23, 10, "All", 15, ink, not on)
    else:
        im.alpha_composite(icon(role, ink if on else colour), (53, 4 * S))
        text(im, 23, 18, SHORT.get(role, role), 12, ink, not on)
    return im


def slot():
    im = Image.new("RGBA", (32 * S, 26 * S), (120, 100, 70, 255))
    im.paste((44, 38, 44, 255), (S, S, 31 * S, 25 * S))
    text(im, 16, 5, "+", 15, (170, 150, 110, 255))
    return im


def dice(size):
    """A die showing five, for a random pick."""
    im = Image.new("RGBA", (13 * size,) * 2, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def box(x0, y0, x1, y1, colour):
        d.rectangle((x0 * size, y0 * size, x1 * size - 1, y1 * size - 1), fill=colour)
    for o, colour in ((0, DARK), (1, CREAM)):
        box(o + 1, o, 12 - o, 13 - o, colour)
        box(o, o + 1, 13 - o, 12 - o, colour)
    for x, y in ((3, 3), (8, 3), (3, 8), (8, 8)):
        box(x, y, x + 2, y + 2, (178, 58, 52, 255))
    box(6, 6, 7, 7, (178, 58, 52, 255))
    return im


def random_tile():
    out = Image.new("RGBA", (TILE_W, TILE_H))
    for colour, inset in (((12, 10, 14, 255), 0), ((236, 222, 164, 255), 2), ((12, 10, 14, 255), 4), ((64, 50, 66, 255), 5)):
        out.paste(colour, (0, 0), slanted(inset))
    out.alpha_composite(dice(3), (16, 36))
    label = Image.new("RGBA", (TILE_W, TILE_H))
    d = ImageDraw.Draw(label)
    f = ImageFont.truetype(str(FONT), 16)
    d.text((33, 85), "Random", font=f, fill=DARK, anchor="ma")
    d.text((32, 84), "Random", font=f, fill=CREAM, anchor="ma")
    return Image.alpha_composite(out, label)


def random_slot():
    im = Image.new("RGBA", (32 * S, 26 * S), (120, 100, 70, 255))
    im.paste((64, 50, 66, 255), (S, S, 31 * S, 25 * S))
    im.alpha_composite(dice(4), (22, 13))
    return im


def slot_frame():
    im = Image.new("RGBA", (36 * S, 30 * S), (255, 206, 74, 255))
    im.paste((0, 0, 0, 0), (2 * S, 2 * S, 34 * S, 28 * S))
    return im


def picked():
    im = Image.new("RGBA", (44 * S, 15 * S), (0, 0, 0, 0))
    text(im, 22, 0, "PICKED", 13, (255, 206, 74, 255))
    return im


def small_button(label):
    im = panel(34, 18)
    text(im, 17, 3, label, 12, CREAM)
    return im


def build_font(size=36):
    f = ImageFont.truetype(str(FONT), size)
    asc, desc = f.getmetrics()
    x = y = 1
    row = asc + desc + 3
    sheet = Image.new("RGBA", (512, 256), (255, 255, 255, 0))
    chars = []
    for code in range(32, 127):
        ch = chr(code)
        adv = round(f.getlength(ch))
        w = adv + 4
        if x + w + 1 > sheet.width:
            x, y = 1, y + row + 1
        glyph = Image.new("L", (w, row))
        d = ImageDraw.Draw(glyph)
        # White face on a dark shadow; the game tints the whole glyph.
        shade = Image.new("L", (w, row))
        ImageDraw.Draw(shade).text((3, 3), ch, font=f, fill=200)
        d.text((1, 1), ch, font=f, fill=255)
        rgb = Image.new("RGBA", (w, row), (0, 0, 0, 0))
        rgb.paste((0, 0, 0, 255), (0, 0), shade)
        rgb.paste((255, 255, 255, 255), (0, 0), glyph)
        sheet.paste(rgb, (x, y))
        chars.append(f"char id={code} x={x} y={y} width={w} height={row} xoffset=-1 yoffset=0 xadvance={adv} page=0 chnl=15")
        x += w + 1
    assert y + row <= sheet.height
    sheet.save(RES / "Fonts/pixel.png", optimize=True)
    head = [
        f'info face="Jersey 10" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1',
        f"common lineHeight={row} base={asc} scaleW={sheet.width} scaleH={sheet.height} pages=1 packed=0",
        'page id=0 file="pixel.png"', f"chars count={len(chars)}"]
    (RES / "Fonts/pixel.fnt").write_text("\n".join(head + chars) + "\n", encoding="utf-8")


def main():
    images = {}
    for name, crop in json.loads((HERE / "portrait_crops.json").read_text()).items():
        images[f"{name}_tile.png"] = tile(name, *crop)
    for role, colour in COLORS.items():
        images[f"role_{role}.png"] = icon(role, colour + (255,))
        images[f"role_{role}_off.png"] = icon(role, (84, 76, 80, 255))
        images[f"badge_{role}.png"] = icon(role, colour + (255,), (20, 16, 20, 255))
    for role in ["All", *COLORS]:
        for on in (False, True):
            images[f"filter_{role}_{'on' if on else 'off'}.png"] = filter_button(role, on)
    images["ui_panel.png"] = panel(16, 16)
    images["ui_dot.png"] = Image.new("RGBA", (12, 12), (255, 255, 255, 255))
    images["ui_slot.png"] = slot()
    images["ui_slot_random.png"] = random_slot()
    images["ui_slot_frame.png"] = slot_frame()
    images["ui_random.png"] = random_tile()
    images["ui_picked.png"] = picked()
    images["ui_hide.png"] = small_button("Hide")
    images["ui_show.png"] = small_button("Tips")
    sheet, places = pack(images, 1024, gap=2)
    assert sheet.height <= 1024
    sheet.save(RES / "SelectUI.png", optimize=True)
    (RES / "SelectUI.plist").write_text(plist_frames(places, sheet.size, "SelectUI"), encoding="utf-8")
    build_font()


if __name__ == "__main__":
    main()
