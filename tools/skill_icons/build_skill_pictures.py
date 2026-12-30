#!/usr/bin/env python3
"""Builds the 44x44 battle button pictures in UI.png from the fighters' own sprite frames.

Every picture is a crop of frames that are already in the game, on a plain
ground whose colour and pattern show what kind of skill it is. The small square
at the lower right shows the same kind as a mark. Nothing in a sprite is redrawn.
skill_pictures.json lists the crops. The first UI sheet is kept in original/.

Needs numpy and Pillow.
Usage: python3 tools/skill_icons/build_skill_pictures.py
Then run build_skill_icons.py, which makes the larger copies for the menus.
"""
import json
import math
import pathlib
import plistlib
import re
import struct
import zlib

import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent.parent / "projects/NarutoSenki/Resources"
N = 44
RADIUS = 17.8  # the ring of the button covers the rest
INK, PAPER = (26, 20, 24), (232, 212, 168)

yy, xx = np.mgrid[0:N, 0:N] + 0.5
X, Y = xx - N / 2, yy - N / 2
R = np.hypot(X, Y)
RAYS = np.floor((np.arctan2(Y, X) + math.pi) / (2 * math.pi) * 16) % 2 == 0

# kind: dark, middle and light colour, ground pattern, 5x5 mark
KINDS = {
    "strike": ((92, 34, 20), (150, 62, 30), (196, 100, 48), (X - Y) % 12 < 4, "...## ..##. #.#.. .#... #.#.."),
    "dash": ((22, 48, 88), (38, 82, 136), (78, 130, 180), (np.abs(Y) + X) % 12 < 4, "#.#.. .#.#. ..#.# .#.#. #.#.."),
    "area": ((98, 22, 30), (152, 38, 40), (206, 78, 56), RAYS, "#.#.# .###. ##### .###. #.#.#"),
    "shot": ((16, 66, 66), (30, 106, 100), (78, 158, 142), yy % 8 < 2, "..#.. ...#. ##### ...#. ..#.."),
    "trap": ((58, 30, 88), (90, 52, 128), (134, 92, 170), R % 8 < 2, "##.## #...# ..#.. #...# ##.##"),
    "summon": ((84, 56, 24), (134, 94, 40), (184, 142, 72), (yy + 2 * np.sin(xx / 4)) % 9 < 3,
               ".#... ###.. .#.#. ..### ...#."),
    "power": ((104, 68, 8), (168, 116, 18), (224, 174, 54), xx % 8 < 3, "..#.. .###. ##### ..#.. ..#.."),
    "heal": ((22, 74, 38), (42, 118, 60), (98, 170, 92), (R > 9) & (R < 12), "..#.. ..#.. ##### ..#.. ..#.."),
}


def numbers(text):
    return [int(float(v)) for v in re.findall(r"-?[\d.]+", text)]


def load_plist(path):
    data = path.read_bytes().lstrip()
    if not data.startswith((b"<?xml", b"\xef\xbb\xbf", b"bplist")):  # two sheets have no XML header
        data = b'<?xml version="1.0" encoding="UTF-8"?>\n' + data
    return plistlib.loads(data)["frames"]


def place(frame):
    """x, y, width, height, rotated. Both plist formats of the game are read."""
    return *numbers(frame.get("frame") or frame["textureRect"]), frame.get("rotated", frame.get("textureRotated", False))


def load_texture(base):
    ccz = base.with_name(base.name + ".pvr.ccz")
    if not ccz.exists():
        return np.array(Image.open(base.with_name(base.name + ".png")).convert("RGBA"))
    data = zlib.decompress(ccz.read_bytes()[16:])
    if data[:4] == b"PVR\x03":
        pixels, height, width, meta = *struct.unpack_from("<Q", data, 8), *struct.unpack_from("<II", data, 24), \
            struct.unpack_from("<I", data, 48)[0]
        start = 52 + meta
        kind = {0x0808080861626772: "8888", 0x0404040461626772: "4444", 0x0808080861726762: "bgra"}[pixels]
    else:
        start, height, width, _, flags = struct.unpack_from("<5I", data)
        kind = {0x10: "4444", 0x11: "5551", 0x12: "8888", 0x1A: "bgra"}[flags & 0xFF]
    if kind in ("8888", "bgra"):
        a = np.frombuffer(data, np.uint8, width * height * 4, start).reshape(height, width, 4)
        return a[..., [2, 1, 0, 3]] if kind == "bgra" else a
    v = np.frombuffer(data, "<u2", width * height, start).reshape(height, width)
    if kind == "4444":
        parts = [(v >> s & 15) * 17 for s in (12, 8, 4, 0)]
    else:
        parts = [(v >> s & 31) * 255 // 31 for s in (11, 6, 1)] + [(v & 1) * 255]
    return np.stack(parts, -1).astype(np.uint8)


class Frames:
    def __init__(self):
        self.folders = {}

    def get(self, folder, name):
        """A frame from any sheet in a folder below Resources/Unit."""
        if folder not in self.folders:
            self.folders[folder] = found = {}
            for plist in sorted((RES / "Unit" / folder).glob("*.plist")):
                texture = load_texture(plist.with_suffix(""))
                for key, frame in load_plist(plist).items():
                    x, y, w, h, rotated = place(frame)
                    a = texture[y:y + w, x:x + h] if rotated else texture[y:y + h, x:x + w]
                    found[key] = np.rot90(a) if rotated else a
        return Image.fromarray(np.ascontiguousarray(self.folders[folder][name]))


def ground(kind):
    dark, middle, light, pattern, _ = KINDS[kind.strip("*")]
    if kind.endswith("*"):  # a lighter ground for dark pictures
        dark, middle, light = middle, light, [min(255, int(v * 1.25) + 14) for v in light]
    a = np.full((N, N, 4), 255, np.uint8)
    inner = R + (xx.astype(int) + yy.astype(int)) % 2 * 1.6 < 13.5
    for where, colour in ((~inner, dark), (inner, middle), (~inner & pattern, middle), (inner & pattern, light)):
        a[where, :3] = colour
    return Image.fromarray(a)


def stamp(picture, kind):
    colour, art = KINDS[kind.strip("*")][0], KINDS[kind.strip("*")][4].split()
    d = ImageDraw.Draw(picture)
    d.rectangle((25, 25, 33, 33), fill=INK)
    d.rectangle((26, 26, 32, 32), fill=PAPER)
    d.point([(27 + x, 27 + y) for y in range(5) for x in range(5) if art[y][x] == "#"], fill=colour)


def picture(frames, folder, kind, layers):
    """layers: frame, then the pixel of it that sits at the centre, then options.

    box: only this part of the frame. flip: mirrored. half: half size, for
    subjects far larger than a button."""
    out = ground(kind)
    for name, cx, cy, *options in layers:
        options = options[0] if options else {}
        where, _, name = name.rpartition(":")
        im = frames.get(where or folder, name)
        if "box" in options:
            part = Image.new("RGBA", im.size)
            part.paste(im.crop(options["box"]), options["box"][:2])
            im = part
        if options.get("half"):
            im = im.convert("RGBa").resize((im.width // 2, im.height // 2), Image.Resampling.BOX).convert("RGBA")
            im.putalpha(im.getchannel("A").point(lambda v: 255 if v >= 120 else 0))
            cx, cy = cx // 2, cy // 2
        im = im.crop((cx - 22, cy - 22, cx + 22, cy + 22))
        if options.get("flip"):
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        out.alpha_composite(im)
    stamp(out, kind)
    a = np.array(out)
    a[R > RADIUS] = 0
    return Image.fromarray(a)


def move(text, name, x, y):
    """Points a frame of UI.plist at another place on the sheet."""
    pattern = re.compile(r"(<key>" + re.escape(name) + r"</key>.*?<key>textureRect</key>\s*<string>)[^<]*", re.S)
    text, count = pattern.subn(rf"\g<1>{{{{{x},{y}}},{{{N},{N}}}}}", text, count=1)
    assert count == 1, name
    return text


def main():
    original = HERE / "original"
    sheet = Image.open(original / "UI.png").convert("RGBA")
    text = (original / "UI.plist").read_bytes().decode("utf-8")
    places = {name: place(frame) for name, frame in plistlib.loads(text.encode())["frames"].items()}
    used = np.zeros((sheet.height, sheet.width), bool)
    for x, y, w, h, rotated in places.values():
        used[y:y + (w if rotated else h), x:x + (h if rotated else w)] = True

    frames, taken, count = Frames(), set(), 0
    for hero, pictures in json.loads((HERE / "skill_pictures.json").read_text(encoding="utf-8")).items():
        for slot, (kind, *layers) in pictures.items():
            name = f"{hero}_skill{slot}.png"
            x, y, w, h, rotated = places[name]
            assert (w, h, rotated) == (N, N, False), name
            if (x, y) in taken:  # two fighters shared one picture, now each has its own
                x, y = next((x, y) for y in range(1, sheet.height - N) for x in range(1, sheet.width - N)
                            if not used[y - 1:y + N + 1, x - 1:x + N + 1].any())
                used[y:y + N, x:x + N] = True
                text = move(text, name, x, y)
            taken.add((x, y))
            sheet.paste(picture(frames, f"Ninja/{hero}", kind, layers), (x, y))
            count += 1
    sheet.save(RES / "UI.png", optimize=True)
    (RES / "UI.plist").write_bytes(text.encode("utf-8"))
    print(f"{count} pictures")


if __name__ == "__main__":
    main()
