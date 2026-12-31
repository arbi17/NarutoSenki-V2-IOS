#!/usr/bin/env python3
"""Make battle maps longer by repeating the middle of their floor.

usage: widen_maps.py WIDTH map.tmx [map.tmx ...]

WIDTH is in tiles (the original maps have 96). Bases and spawn points keep their
distance to the map edge, the other towers move so their spacing stays even.
Maps that aren't 96 tiles wide are left alone, so it is safe to run twice.
"""
import base64
import gzip
import re
import struct
import sys

OLD = 96
ROWS = 10
TILE = 32
BASE = 208  # center of the left base


def widen(text, width):
    extra = width - OLD

    def layer(m):
        cells = struct.unpack(f"<{OLD * ROWS}I", gzip.decompress(base64.b64decode(m[2].strip())))
        out = []
        for y in range(ROWS):
            row = cells[y * OLD:(y + 1) * OLD]
            out += row[:64] + tuple(row[32 + k % 32] for k in range(extra)) + row[64:]
        packed = gzip.compress(struct.pack(f"<{width * ROWS}I", *out), mtime=0)
        return f"{m[1]}\n   {base64.b64encode(packed).decode()}\n  </data>"

    def place(m):
        name, x = m[1], int(m[2])
        half, new_half = OLD * TILE // 2, width * TILE // 2
        if "Tower" in name:
            center = x + 48
            left = center if center < half else 2 * half - center
            left = round(BASE + (left - BASE) * (new_half - BASE) / (half - BASE))
            x = (left if center < half else 2 * new_half - left) - 48
        elif x > half:
            x += extra * TILE
        return f'name="{name}" x="{x}"'

    text = re.sub(r'(<data encoding="base64" compression="gzip">)(.*?)</data>', layer, text, flags=re.S)
    text = re.sub(r'(<(?:map|layer) [^>]*\bwidth=)"96"', rf'\1"{width}"', text)
    return re.sub(r'name="((?:SpawnPoint|Konoha|Akatsuki)\w+)" x="(\d+)"', place, text)


def main():
    width = int(sys.argv[1])
    for path in sys.argv[2:]:
        with open(path, encoding="utf8", newline="") as f:
            text = f.read()
        if not re.search(r'<map [^>]*\bwidth="96"', text):
            print("skipped", path)
            continue
        with open(path, "w", encoding="utf8", newline="") as f:
            f.write(widen(text, width))
        print("widened", path)


main()
