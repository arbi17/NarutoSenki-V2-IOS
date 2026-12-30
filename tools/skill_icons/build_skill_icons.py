#!/usr/bin/env python3
"""Builds SkillIcons: the battle buttons of UI.png at three times the size, for the menus.

The menus draw a 44 pixel button at about 160 pixels on an iPhone, and that
enlargement looks blurry. Skill pictures (build_skill_pictures.py) keep their
square pixels and get the ring that the battle screen draws around them. The
other buttons are enlarged with a filter that follows edges. UI.png is only
read. A button without an entry here still shows its UI.png picture.

Needs numpy, Pillow, opencv-python-headless and imageio-ffmpeg.
Usage: python3 tools/skill_icons/build_skill_icons.py
Run it again when a button picture in UI.png changes.
"""
import pathlib
import plistlib
import re
import subprocess
import sys

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent.parent / "projects/NarutoSenki/Resources"
sys.path.insert(0, str(HERE.parent / "localization"))
from build_labels import pack, plist_frames  # noqa: E402

SCALE = 3  # sheet pixels per screen unit
WORK = 4  # the edge filter works at this size, then the result is reduced
PREFIX = "HD_"
NAMES = re.compile(r"[A-Za-z]+_skill\d(_\d)?\.png|n_attack\.png|item\d\.png")


def edge_scale(rgb):
    h, w = rgb.shape[:2]
    out = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
         "-i", "-", "-vf", f"format=bgra,xbr=n={WORK},format=rgb24", "-f", "rawvideo", "-"],
        input=rgb.tobytes(), stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(out, np.uint8).reshape(h * WORK, w * WORK, 3).astype(np.float32)


def tighten(img, steps=4, amount=0.3):
    """Shock filter: moves each soft edge towards a clean step."""
    kernel = np.ones((3, 3), np.uint8)
    for _ in range(steps):
        y = cv2.GaussianBlur(img, (0, 0), 1.4).mean(-1)
        gx, gy = cv2.Sobel(y, 5, 1, 0), cv2.Sobel(y, 5, 0, 1)
        v = gx * gx * cv2.Sobel(y, 5, 2, 0) + 2 * gx * gy * cv2.Sobel(y, 5, 1, 1) + gy * gy * cv2.Sobel(y, 5, 0, 2)
        s = np.tanh(v / 2e4)[..., None]
        img = img + amount * np.where(s > 0, (cv2.erode(img, kernel) - img) * s, (cv2.dilate(img, kernel) - img) * -s)
    return img


def sharpen(img):
    a = np.array(img)
    h, w = a.shape[:2]
    rgb = a[..., :3].copy()
    rgb[a[..., 3] == 0] = 0
    size = (w * WORK, h * WORK)
    smooth = cv2.resize(rgb.astype(np.float32), size, interpolation=cv2.INTER_CUBIC)
    p = tighten(0.65 * edge_scale(rgb) + 0.35 * smooth)
    p += 0.5 * (p - cv2.GaussianBlur(p, (0, 0), 2.2))
    # The round rim is a plain gradient, so it stays smooth.
    yy, xx = np.mgrid[0:h * WORK, 0:w * WORK]
    r = np.hypot((xx + 0.5) / WORK - w / 2, (yy + 0.5) / WORK - h / 2)
    rim = np.clip(r - (w / 2 - 4.5), 0, 1)[..., None]
    p = p * (1 - rim) + smooth * rim
    alpha = cv2.resize(a[..., 3].astype(np.float32), size, interpolation=cv2.INTER_CUBIC)
    out = cv2.resize(np.dstack([p, alpha]).clip(0, 255), (w * SCALE, h * SCALE), interpolation=cv2.INTER_AREA)
    return Image.fromarray(out.round().astype(np.uint8))


def framed(icon, ring):
    out = icon.copy()
    out.alpha_composite(ring)
    return out.resize((icon.width * SCALE, icon.height * SCALE), Image.Resampling.NEAREST)


def battle_ring():
    frame = plistlib.loads((RES / "BattleUI.plist").read_bytes())["frames"]["battle_ring.png"]
    x, y, w, h = (int(float(v)) for v in re.findall(r"-?[\d.]+", frame.get("frame") or frame["textureRect"]))
    ring = Image.open(RES / "BattleUI.png").convert("RGBA").crop((x, y, x + w, y + h))
    return ring.resize((44, 44), Image.Resampling.NEAREST)


def read_icons():
    sheet = Image.open(RES / "UI.png").convert("RGBA")
    frames = plistlib.loads((RES / "UI.plist").read_bytes())["frames"]
    for name in sorted(filter(NAMES.fullmatch, frames)):
        f = frames[name]
        x, y, w, h = (int(float(v)) for v in re.findall(r"-?[\d.]+", f.get("frame") or f["textureRect"]))
        rotated = f.get("rotated", f.get("textureRotated", False))
        icon = sheet.crop((x, y, x + (h if rotated else w), y + (w if rotated else h)))
        yield name, icon.rotate(90, expand=True) if rotated else icon


def main():
    unique, first, ring = {}, {}, battle_ring()
    for name, icon in read_icons():
        # Some fighters share a picture; it is stored once.
        first[name] = unique.setdefault((icon.size, icon.tobytes()), name)
        if first[name] == name:
            unique[name] = framed(icon, ring) if "_skill" in name else sharpen(icon)
    images = {k: v for k, v in unique.items() if isinstance(k, str)}
    sheet, places = pack(images, 2048)
    assert sheet.height <= 2048
    sheet.save(RES / "SkillIcons.png", optimize=True)
    places = {PREFIX + name: places[source] for name, source in first.items()}
    (RES / "SkillIcons.plist").write_text(plist_frames(places, sheet.size, "SkillIcons"), encoding="utf-8")
    print(f"{len(first)} buttons, {len(images)} pictures, sheet {sheet.size[0]}x{sheet.size[1]}")


if __name__ == "__main__":
    main()
