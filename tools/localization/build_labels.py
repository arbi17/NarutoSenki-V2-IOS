#!/usr/bin/env python3
"""Draws the English interface labels into the game's image sheets.

Frame names stay the same, so no game code depends on this script.
Needs Pillow. Usage: python3 tools/localization/build_labels.py
Edit skill_labels_en.txt or the texts below, then run it again.
"""
import math
import pathlib
import plistlib
import re

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent.parent / "projects/NarutoSenki/Resources"
PIXEL, BOLD, BRUSH = "Jersey10-Regular", "Anton-Regular", "PermanentMarker-Regular"
WHITE, BLACK = (255, 255, 255), (0, 0, 0)


def font(name, size):
    return ImageFont.truetype(str(HERE / f"fonts/{name}.ttf"), size)


def mask(text, fnt, crisp):
    """Text shape, trimmed left and right but keeping the full line height."""
    w = int(fnt.getlength(text)) + 8
    asc, desc = fnt.getmetrics()
    m = Image.new("1" if crisp else "L", (w, asc + desc + 4), 0)
    ImageDraw.Draw(m).text((4, 2), text, font=fnt, fill=1 if crisp else 255)
    m = m.convert("L")
    box = m.getbbox()
    return m.crop((box[0], 0, box[2], m.height))


def label(text, fnt, fill=WHITE, outline=BLACK, crisp=True, gradient=None):
    """One line of text with a 1 pixel outline, trimmed to its pixels."""
    m = mask(text, fnt, crisp)
    pad = Image.new("L", (m.width + 2, m.height + 2), 0)
    pad.paste(m, (1, 1))
    edge = pad
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            edge = ImageChops.lighter(edge, ImageChops.offset(pad, dx, dy))
    out = Image.new("RGBA", pad.size, outline + (0,))
    out.putalpha(edge)
    face = Image.new("RGBA", pad.size, fill + (255,))
    if gradient:
        x0, y0, x1, y1 = pad.getbbox()
        for y in range(pad.height):
            t = min(max((y - y0) / max(1, y1 - 1 - y0), 0), 1)
            t = abs(2 * t - 1) if len(gradient) == 3 else t
            a, b = gradient[0], gradient[1]
            row = tuple(round(p + (q - p) * (1 - t if len(gradient) == 3 else t)) for p, q in zip(a, b))
            face.paste(row + (255,), (0, y, pad.width, y + 1))
    base = Image.new("RGBA", pad.size, outline + (255,))
    colour = Image.composite(face, base, pad)
    colour.putalpha(edge)
    return colour


def fixed_height(img, height, top):
    """Puts a line on a canvas of a fixed height so all baselines agree."""
    c = Image.new("RGBA", (img.width, height), (0, 0, 0, 0))
    c.alpha_composite(img.crop((0, top, img.width, min(img.height, top + height))))
    return c


def on_canvas(img, size, align="center"):
    # Ignore nearly invisible edge pixels, which would waste a row.
    img = img.crop(img.getchannel("A").point(lambda v: 255 if v > 90 else 0).getbbox())
    assert img.width <= size[0] and img.height <= size[1], (img.size, size)
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    c.alpha_composite(img, (0 if align == "left" else (size[0] - img.width) // 2, (size[1] - img.height) // 2))
    return c


def wrap(text, fnt, width):
    lines = [""]
    for word in text.split():
        t = (lines[-1] + " " + word).strip()
        if fnt.getlength(t) + 2 <= width or not lines[-1]:
            lines[-1] = t
        else:
            lines.append(word)
    return lines


def block(lines, pitch, align="center", **kw):
    """Several (text, font, colour) lines stacked with a fixed line pitch."""
    imgs = [label(t, f, fill=c, **kw) for t, f, c in lines]
    w = max(i.width for i in imgs)
    out = Image.new("RGBA", (w, pitch * len(imgs) + 8), (0, 0, 0, 0))
    for n, i in enumerate(imgs):
        out.alpha_composite(i, (0 if align == "left" else (w - i.width) // 2, n * pitch))
    return out.crop(out.getbbox())


class Sheet:
    def __init__(self, name):
        self.png, self.plist = RES / f"{name}.png", RES / f"{name}.plist"
        self.img = Image.open(self.png).convert("RGBA")
        self.text = self.plist.read_text(encoding="utf-8")

    def rect(self, key):
        f = plistlib.loads(self.text.encode())["frames"][key]
        x, y, w, h = (int(float(v)) for v in re.findall(r"-?[\d.]+", f.get("frame") or f["textureRect"]))
        return x, y, w, h, bool(f.get("rotated", f.get("textureRotated", False)))

    def get(self, key):
        x, y, w, h, rot = self.rect(key)
        if rot:
            return self.img.crop((x, y, x + h, y + w)).transpose(Image.ROTATE_90)
        return self.img.crop((x, y, x + w, y + h))

    def put(self, key, img):
        """Overwrites a frame in place; the picture must have the same size."""
        x, y, w, h, rot = self.rect(key)
        assert img.size == (w, h), (key, img.size, (w, h))
        self.img.paste(img.transpose(Image.ROTATE_270) if rot else img, (x, y))

    def save(self):
        self.img.save(self.png, optimize=True)
        self.plist.write_text(self.text, encoding="utf-8")


def plist_frames(sizes, sheet_size, name):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!DOCTYPE plist PUBLIC "-//Apple Computer//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
           '<plist version="1.0">', "    <dict>", "        <key>frames</key>", "        <dict>"]
    for key, (x, y, w, h) in sorted(sizes.items()):
        out += [f"            <key>{key}</key>", "            <dict>",
                "                <key>frame</key>", f"                <string>{{{{{x},{y}}},{{{w},{h}}}}}</string>",
                "                <key>offset</key>", "                <string>{0,0}</string>",
                "                <key>rotated</key>", "                <false/>",
                "                <key>sourceColorRect</key>", f"                <string>{{{{0,0}},{{{w},{h}}}}}</string>",
                "                <key>sourceSize</key>", f"                <string>{{{w},{h}}}</string>",
                "            </dict>"]
    out += ["        </dict>", "        <key>metadata</key>", "        <dict>",
            "            <key>format</key>", "            <integer>2</integer>",
            "            <key>realTextureFileName</key>", f"            <string>{name}.png</string>",
            "            <key>size</key>", f"            <string>{{{sheet_size[0]},{sheet_size[1]}}}</string>",
            "            <key>textureFileName</key>", f"            <string>{name}.png</string>",
            "        </dict>", "    </dict>", "</plist>", ""]
    return "\n".join(out)


def pack(images, width, gap=1):
    """Simple shelf packing. Returns the sheet and each picture's place."""
    x = y = shelf = 0
    places = {}
    for key, im in sorted(images.items(), key=lambda kv: (-kv[1].height, -kv[1].width, kv[0])):
        if x + im.width > width:
            x, y, shelf = 0, y + shelf + gap, 0
        places[key] = (x, y, im.width, im.height)
        x, shelf = x + im.width + gap, max(shelf, im.height)
    sheet = Image.new("RGBA", (width, y + shelf), (0, 0, 0, 0))
    for key, im in images.items():
        sheet.paste(im, places[key][:2])
    return sheet, places


def skill_line(text):
    # Jersey 10 only lands on whole pixels at some sizes; 18 is one of them.
    return fixed_height(label(text, font(PIXEL, 18)), 17, 4)


def build_skills():
    images = {"clipperMask.png": Sheet("Record2").get("clipperMask.png")}
    for line in (HERE / "skill_labels_en.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            who, text = line.split(" | ", 1)
            hero, slot = who.split()
            images[f"{hero}_label{slot}.png"] = skill_line(text)
    images["fenglabel.png"] = skill_line("Unlocking Ultimate 1 costs 6000 gold.")
    images["fenglabel2.png"] = skill_line("Unlocking Ultimate 2 costs 12000 gold. Unlock Ultimate 1 first.")
    sheet, places = pack(images, 2048)
    assert sheet.height <= 2048
    sheet.save(RES / "Record2.png", optimize=True)
    (RES / "Record2.plist").write_text(plist_frames(places, sheet.size, "Record2"), encoding="utf-8")


GEARS = [
    ("Swift Shoes", "Briefly move faster and turn invisible for 3s."),
    ("Chakra Bracer", "Gain 25% extra chakra."),
    ("Chakra Shuriken", "Each enemy you hit gives 15% bonus chakra. Works on Guardians."),
    ("Ninja Trap", "Sets a kunai trap that knocks down and damages enemies."),
    ("Food Pill", "Normal attacks break guard and deal more damage."),
    ("Jutsu Scroll", "Shorter skill cooldowns. Higher critical chance and damage on all attacks."),
    ("Substitution", "Recover from a hit at once and turn invisible for 1.5s."),
    ("Special Rice Ball", "Ramen restores more HP."),
    ("Chain Armor", "Adds 6000 max HP. Take 25% less damage."),
]


def build_gears():
    s = Sheet("Gears")
    images = {k: s.get(k) for k in plistlib.loads(s.text.encode())["frames"]}
    f = font(BOLD, 11)
    for n, (title, text) in enumerate(GEARS):
        lines = [(t, f, (238, 232, 150)) for t in wrap(title, f, 74)]
        lines += [(t, f, WHITE) for t in wrap(text, f, 74)]
        images[f"gearDetail_{n:02d}.png"] = block(lines, 14, crisp=False)
    sheet, places = pack(images, 512)
    assert sheet.height <= 512
    full = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    full.paste(sheet, (0, 0))
    full.save(RES / "Gears.png", optimize=True)
    (RES / "Gears.plist").write_text(plist_frames(places, full.size, "Gears"), encoding="utf-8")


def build_menu():
    s = Sheet("Menu")
    small = font(BOLD, 11)
    s.put("menu01_text.png", on_canvas(label("Network mode: register on the official forums to join the rankings", small, crisp=False), (325, 14), "left"))
    s.put("menu02_text.png", on_canvas(label("Training", small, crisp=False), (47, 13), "left"))
    s.put("menu03_text.png", on_canvas(label("Quit game", small, crisp=False), (47, 13), "left"))
    s.put("menu04_text.png", on_canvas(label("Credits", small, crisp=False), (46, 13), "left"))
    s.put("quit_title.png", on_canvas(label("Leave the group?", font(PIXEL, 18)), (136, 16)))
    s.put("createGroup_tip.png", on_canvas(label("Up to 16 characters", small, fill=(170, 60, 50), crisp=False), (145, 14)))
    f = font(PIXEL, 18)
    text = ("This game was made for non-commercial use. The images, audio and other material in it "
            "belong to Namco Bandai and the original online creators. "
            "Problems or suggestions? Please contact us.")
    s.put("credits01.png", on_canvas(block([(t, f, WHITE) for t in wrap(text, f, 366)], 17), (368, 78)))
    confirm = font(BOLD, 11)
    s.put("btm_text.png", on_canvas(label("Quit and return to the main menu.", confirm, crisp=False), (164, 30)))
    s.put("surrender_text.png", on_canvas(label("Are you sure you want to surrender?", confirm, crisp=False), (170, 30)))
    s.save()


def build_select():
    s = Sheet("Select")
    f = font(PIXEL, 18)
    gold = ((250, 236, 130), (232, 120, 50))
    for key, text in {
        "tip1.png": "Illegal copying and tampering can kill a fan-made game!",
        "tip2.png": "This free indie game lives on ads. Please don't block them.",
        "tip3.png": "For more game news, visit our site: www.zakume.net",
    }.items():
        _, _, w, h, _ = s.rect(key)
        s.put(key, on_canvas(label(text, f, gradient=gold), (w, h)))
    # "Picked" stamp: repaint the black band, keep the original badge and border.
    s.put("Black_select.png", stamp(s.get("Black_select.png"), "PICKED"))
    s.save()


def stamp(img, text):
    angle = 30.0
    big = 8
    w, h = img.width * big, img.height * big
    a = math.radians(angle)
    cx, cy = w / 2 - 2, h / 2 + 2
    band = Image.new("L", (w, h), 0)
    half_w, half_h = 19.5 * big, 5.2 * big
    pts = [(cx + x * math.cos(a) + y * math.sin(a), cy - x * math.sin(a) + y * math.cos(a))
           for x, y in ((-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h))]
    ImageDraw.Draw(band).polygon(pts, fill=255)
    out = img.copy()
    out.paste((0, 0, 0, 255), (0, 0), band.resize(img.size, Image.BOX).point(lambda v: 255 if v > 127 else 0))
    word = Image.new("L", (w, h), 0)
    ImageDraw.Draw(word).text((cx, cy), text, font=font(BOLD, 10 * big), fill=255, anchor="mm")
    word = word.rotate(angle, Image.BICUBIC, center=(cx, cy)).resize(img.size, Image.BOX)
    out.paste((250, 190, 30, 255), (0, 0), word)
    return out


def build_record():
    s = Sheet("Record")
    blue = ((70, 90, 190), (90, 215, 245), "mirror")
    for key, text in {"change_btn.png": "AWAKEN", "change_btn2.png": "AWAKEN 2"}.items():
        _, _, w, h, _ = s.rect(key)
        s.put(key, on_canvas(label(text, font(BOLD, 14), crisp=False, gradient=blue), (w, h)))
    s.save()


def build_result():
    s = Sheet("Result")
    _, _, w, h, _ = s.rect("surrender_tips.png")
    s.put("surrender_tips.png", on_canvas(label("Surrender after 15 minutes to still be scored", font(BOLD, 11), crisp=False), (w, h)))
    s.save()


def build_start():
    """The battle intro ends on frame 4, which only shows the word for 'start'."""
    s = Sheet("Ougis")
    img = s.get("gameStart_004.png")
    img.paste((0, 0, 0, 0), (0, 0, 120, img.height))
    word = label("START!", font(BRUSH, 30), fill=(12, 8, 10), outline=WHITE, crisp=False)
    word = word.crop(word.getbbox()).rotate(14, Image.BICUBIC, expand=True)
    word = word.crop(word.getbbox())
    img.alpha_composite(word, (0, 38))
    s.put("gameStart_004.png", img)
    s.save()


if __name__ == "__main__":
    build_skills()
    build_gears()
    build_menu()
    build_select()
    build_record()
    build_result()
    build_start()
