#!/usr/bin/env python3
"""Check that every asset the game refers to exists and will load.

Read-only: files are only ever opened for reading. Needs Python 3.8+, no packages.

    python3 tools/validate_assets.py              # report
    python3 tools/validate_assets.py --strict     # warnings also fail
    python3 tools/validate_assets.py --json       # machine-readable

ERROR    the game would crash or lose an animation. Exit code 1.
WARNING  something is silently absent, e.g. a sound that never plays.

Which sheets are in memory together is read from LoadLayer.cpp, and the roster
from UnitDefines.h, HeroEnum.h, Provider.hpp and basic.lua, so new characters
are picked up without editing this script.
"""
import argparse
import json
import os
import plistlib
import re
import struct
import sys
import zlib
import xml.etree.ElementTree as ET

# Hero.hpp, Element.cpp and Bullet.hpp read actions by position, not by name.
BASE_ACTIONS = ["Idle", "Walk", "Hurt", "AirHurt", "KnockDown", "Float", "Dead", "nAttack"]
HERO_ACTION_COUNT = 13  # Hero::setID reads indexes 0-12 unconditionally

# Sheets loaded by the menus, which stay loaded during battle.
MENU_SHEETS = ["Menu", "Result", "NamePlate", "Record", "Record2", "Select",
               "UI", "Report", "Ougis", "Ougis2", "Map", "Gears", "SelectUI", "SkillIcons", "MenuUI", "MenuWindow"]
BATTLE_SHEETS = ["Effects/SkillEffect", "Effects/DamageEffect", "Effects/Shadows",
                 "UI/hpBar/hpBar", "UI/hpBar/flogBar"]

# Images built from a character's name in lua/ui/*.lua, HudLayer.cpp, GameOver.cpp.
BATTLE_IMAGES = ["half", "small", "rp", "rpf", "CutIn"]
SKILL_IMAGES = ["avator"] + ["skill%d" % i for i in range(1, 6)]
SELECT_IMAGES = ["select", "font", "tile"]
RECORD_IMAGES = ["full"] + ["label%d" % i for i in range(1, 6)]

# Named only in StartMenu's old hard-core menu. No button opens it, so the images are not needed.
UNREACHABLE = {"hardcore_text.png", "hardcore_title.png", "menu05_text.png"}


class Validator:
    def __init__(self, game):
        self.res = os.path.join(game, "Resources")
        self.src = os.path.join(game, "Classes")
        self.lua = os.path.join(game, "lua")
        self.issues = []
        self.stats = {}
        # Exact names from the directory listing, because Windows and most Macs
        # hide capitalisation mistakes that iPhones do not.
        self.files = set()
        for root, _, names in os.walk(self.res):
            for n in names:
                self.files.add(os.path.relpath(os.path.join(root, n), self.res).replace(os.sep, "/"))
        self.lower = {f.lower(): f for f in self.files}
        self.sheets = {}  # path without .plist -> set of frame names
        self.units = {}   # xml path -> parsed unit

    # -- reporting ---------------------------------------------------------
    def add(self, level, check, where, message):
        issue = (level, check, where, message)
        if issue not in self.issues:
            self.issues.append(issue)

    def need_file(self, path, level, check, where):
        if path in self.files:
            return True
        real = self.lower.get(path.lower())
        if real:
            self.add("ERROR" if level == "ERROR" else "WARNING", "case", where,
                     "asks for '%s' but the file is '%s'" % (path, real))
        else:
            self.add(level, check, where, "missing file '%s'" % path)
        return False

    def read(self, path):
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()

    def code(self, *parts):
        """C++ source without comments."""
        text = self.read(os.path.join(self.src, *parts))
        return re.sub(r"/\*.*?\*/", "", re.sub(r"(?m)(^|\s)//.*$", "", text), flags=re.S)

    def resource(self, path):
        with open(os.path.join(self.res, path), "rb") as f:
            return f.read()

    # -- sprite sheets -----------------------------------------------------
    def texture_size(self, path):
        data = self.resource(path)
        if path.endswith(".ccz"):
            if data[:4] != b"CCZ!":
                raise ValueError("not a CCZ file")
            compression, length = struct.unpack(">H", data[4:6])[0], struct.unpack(">I", data[12:16])[0]
            if compression != 0:
                raise ValueError("unsupported CCZ compression %d" % compression)
            data = zlib.decompress(data[16:])
            if len(data) != length:
                raise ValueError("CCZ is truncated")
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:4] == b"PVR\x03":
            height, width = struct.unpack("<II", data[24:32])
            return width, height
        if data[44:48] == b"PVR!":
            height, width = struct.unpack("<II", data[4:12])
            return width, height
        raise ValueError("unknown image format")

    def check_sheets(self):
        for plist in sorted(f for f in self.files if f.endswith(".plist")):
            try:
                # Some sheets start with a blank line, which the game accepts.
                doc = plistlib.loads(self.resource(plist).lstrip())
            except Exception as e:
                self.add("ERROR", "sheet", plist, "cannot be read: %s" % e)
                continue
            if "frames" not in doc:
                continue
            frames = doc["frames"]
            self.sheets[plist[:-6]] = set(frames)
            meta = doc.get("metadata", {})
            texture = meta.get("textureFileName") or os.path.basename(plist)[:-6] + ".png"
            path = os.path.join(os.path.dirname(plist), texture).replace(os.sep, "/")
            if not self.need_file(path, "ERROR", "sheet", plist):
                continue
            try:
                width, height = self.texture_size(path)
            except Exception as e:
                self.add("ERROR", "sheet", path, "cannot be read: %s" % e)
                continue
            for name, frame in sorted(frames.items()):
                rect = frame.get("textureRect") or frame.get("frame")
                if not rect:
                    continue
                x, y, w, h = [float(n) for n in re.findall(r"-?[\d.]+", rect)]
                if frame.get("textureRotated") or frame.get("rotated"):
                    w, h = h, w
                if x < 0 or y < 0 or x + w > width or y + h > height:
                    self.add("ERROR", "sheet", plist, "frame '%s' lies outside its %dx%d image" % (name, width, height))
        self.stats["sheets"] = len(self.sheets)

    def frames(self, sheets):
        out = set()
        for s in sheets:
            out |= self.sheets.get(s, set())
        return out

    # -- unit XML ----------------------------------------------------------
    def load_units(self):
        for path in sorted(f for f in self.files if f.startswith("Unit/") and f.endswith(".xml")):
            try:
                root = ET.fromstring(self.resource(path))
            except ET.ParseError as e:
                self.add("ERROR", "xml", path, "cannot be parsed: %s" % e)
                continue
            unit = {"frames": [], "sounds": [], "spawns": [], "effects": set()}
            names = [a.get("name") for a in root]
            for action in root:
                for node in action.iter():
                    text = (node.text or "").strip()
                    kind = node.get("type")
                    if node.tag == "f":
                        unit["frames"].append((action.get("name"), text))
                    elif kind in ("setSound", "setDSound"):
                        unit["sounds"].append((action.get("name"), text))
                    elif kind in ("setSkillEffect", "attackType"):
                        unit["effects"].add(text)
                    elif kind in ("setMon", "setBullet", "setTrap"):
                        unit["spawns"].append((kind, text))
            self.units[path] = unit
            if not path.startswith("Unit/Tower/"):
                wanted = BASE_ACTIONS[:len(names)] if len(names) >= 7 else BASE_ACTIONS
                if names[:len(wanted)] != wanted:
                    self.add("ERROR", "xml", path, "actions must start %s, found %s" % (BASE_ACTIONS, names[:8]))
            if path.startswith(("Unit/Ninja/", "Unit/Kuchiyose/", "Unit/Kugutsu/", "Unit/Guardian/")) \
                    and len(names) < HERO_ACTION_COUNT:
                self.add("ERROR", "xml", path, "has %d actions, the game reads %d" % (len(names), HERO_ACTION_COUNT))
        self.stats["animation files"] = len(self.units)

    def load_groups(self):
        """Character -> sheets that LoadLayer::perloadCharIMG loads with it."""
        text = self.code("LoadLayer.cpp")
        start = text.index("void LoadLayer::perloadCharIMG")
        body = text[start:text.index("void LoadLayer::unloadCharIMG", start)]
        folder = {"ninja": "Ninja", "kugutsu": "Kugutsu", "kuchiyose": "Kuchiyose"}
        extra = {}
        for block in re.split(r"if \(name == HeroEnum::", body)[1:]:
            hero = re.match(r"\w+", block).group()
            extra[hero] = ["Unit/%s/%s/%s" % (folder[k], n, n)
                           for k, n in re.findall(r'addSprites\(mk_(\w+)_plist\("(\w+)"\)\)', block)]
        if not extra:
            raise SystemExit("validate_assets: could not read the load rules in LoadLayer.cpp")
        return extra

    def load_effects(self):
        """Effect name -> frames, from Effect.cpp. Buff effects live in the hero's own sheet."""
        self.effects = {}
        for name, prefix, total in re.findall(r'\{"(\w+)", \[&\]\(\) \{ runAnim\("(\w+)", (\d+)', self.code("Effect.cpp")):
            self.effects[name] = ["%s%02d" % (prefix, i) for i in range(1, int(total) + 1)]
        if not self.effects:
            raise SystemExit("validate_assets: could not read the effects in Effect.cpp")
        self.stats["effects"] = len(self.effects)

    def load_traps(self):
        """Trap name -> folder. A few heroes spawn their trap as a Monster, not a Bullet."""
        self.trap_folders = {}
        for hero_file in sorted(os.listdir(os.path.join(self.src, "Core", "Shinobi"))):
            if not hero_file.endswith(".hpp"):
                continue
            m = re.search(r"void onSetTrap\(.*?(?=\n\t\w|\Z)", self.code("Core", "Shinobi", hero_file), re.S)
            unit = self.units.get("Unit/Ninja/%s/%s.xml" % (hero_file[:-4], hero_file[:-4]))
            if m and unit:
                folder = "Mon" if "Monster::create" in m.group() else "Projectile"
                for kind, name in unit["spawns"]:
                    if kind == "setTrap":
                        self.trap_folders[name] = [folder]

    def check_unit(self, path, available, owner, seen):
        if path in seen or path not in self.units:
            return
        seen.add(path)
        who = path if owner in path else "%s (used by %s)" % (path, owner)
        for action, frame in self.units[path]["frames"]:
            if frame not in available:
                self.add("ERROR", "frame", who, "%s needs frame '%s', which is not in any loaded sheet" % (action, frame))
        for effect in sorted(self.units[path]["effects"] & set(self.effects)):
            missing = [f for f in self.effects[effect] if f not in available]
            if missing:
                self.add("ERROR", "effect", who, "effect '%s' needs %s" % (effect, ", ".join(missing)))
        for kind, name in self.units[path]["spawns"]:
            folders = {"setMon": ["Mon"], "setBullet": ["Projectile"]}.get(kind, self.trap_folders.get(name, ["Projectile"]))
            target = "Unit/%s/%s.xml" % (folders[0], name)
            if self.need_file(target, "ERROR", "reference", who):
                self.check_unit(target, available, owner, seen)

    def check_animations(self, roster):
        shared = self.frames(MENU_SHEETS + BATTLE_SHEETS)
        extra = self.load_groups()
        checked = set()
        for hero in roster:
            base = "Unit/Ninja/%s/%s" % (hero, hero)
            group = [base] + extra.get(hero, [])
            for path in group:
                self.need_file(path + ".plist", "ERROR", "reference", hero)
                self.need_file(path + ".xml", "ERROR", "reference", hero)
            available = shared | self.frames(group + [base + "_Skill"])
            seen = set()
            for path in group:
                self.check_unit(path + ".xml", available, hero, seen)
            checked |= seen
            # LoadLayer::setLoadingAnimation
            for i in range(1, 2 if hero == "Konan" else 7):
                frame = "%s_Walk_%02d" % (hero, i)
                if frame not in available:
                    self.add("ERROR", "frame", hero, "loading screen needs frame '%s'" % frame)
        # Units that C++ spawns directly: at least one sheet must hold each frame.
        towers = [s for s in self.sheets if re.fullmatch(r"Unit/Tower/Tower\d+", s)]
        everything = self.frames(self.sheets)
        for path in sorted(set(self.units) - checked):
            if path.startswith("Unit/Tower/"):
                for t in towers:
                    self.check_unit(path, shared | self.frames([t]), t, set())
            elif path[:-4] in self.sheets:
                self.check_unit(path, shared | self.frames([path[:-4]]), path, set())
            else:
                self.check_unit(path, everything, path, set())
        self.stats["frame references"] = sum(len(u["frames"]) for u in self.units.values())

    # -- characters --------------------------------------------------------
    def check_roster(self):
        roster = re.findall(r"HeroEnum::(\w+)", self.code("Data", "UnitDefines.h"))
        enum = set(re.findall(r"mk_const\((\w+)\)", self.code("Enums", "HeroEnum.h")))
        provider = set(re.findall(r'"(\w+)"', " ".join(re.findall(r"is(?:_or)?\([^)]*\)", self.code("Core", "Provider.hpp")))))
        basic = re.sub(r"--\[\[.*?\]\]|--.*", "", self.read(os.path.join(self.lua, "class", "basic.lua")))
        layout = re.findall(r"'(\w+)'", basic[basic.index("CharactersLayout"):])
        if not roster or not layout:
            raise SystemExit("validate_assets: could not read the character lists")
        heroes = sorted(set(roster) | set(layout) - {"None"})
        for hero in heroes:
            for known, where in ((roster, "kHeroList in UnitDefines.h"), (enum, "HeroEnum.h"),
                                 (provider, "Provider.hpp"), (layout, "CharactersLayout in basic.lua")):
                if hero not in known:
                    # Leaving a hero out of a list can be deliberate while testing.
                    level = "ERROR" if "Provider" in where else "WARNING"
                    self.add(level, "roster", hero, "is not in %s" % where)
        for name in sorted({n for n in roster if roster.count(n) > 1} | {n for n in layout if layout.count(n) > 1}):
            self.add("WARNING", "roster", name, "is listed twice")

        menu = self.frames(MENU_SHEETS)
        lua = self.read(os.path.join(self.lua, "ui", "SkillLayer.lua"))
        table = lua[lua.index("transformList"):]
        shown = set(re.findall(r"= '(\w+)'", table[:table.index("}")]))  # forms with their own skill page
        cpp = self.code("CharacterBase.cpp")
        forms = set(re.findall(r"setID\(HeroEnum::(\w+)", cpp)) - set(heroes)
        for name in heroes + sorted(forms | shown):
            kinds = list(BATTLE_IMAGES)
            if name in heroes:
                kinds += SELECT_IMAGES
            if name in heroes or name in shown:
                kinds += SKILL_IMAGES + RECORD_IMAGES
            for kind in kinds:
                frame = "%s_%s.png" % (name, kind)
                if frame not in menu:
                    self.add("ERROR", "portrait/icon", name, "missing image '%s'" % frame)
            if name in heroes:
                self.need_file("Audio/Intro/%s.ogg" % name, "WARNING", "sound", name)
            self.need_file("Audio/Ougis/%s_ougis.ogg" % name, "WARNING", "sound", name)
        self.stats["characters"] = len(heroes)
        self.stats["transformed forms"] = len(forms | shown)
        return heroes

    # -- sounds and files named in code -------------------------------------
    def check_sounds(self):
        count = 0
        for path, unit in sorted(self.units.items()):
            for action, sound in unit["sounds"]:
                count += 1
                self.need_file(sound, "WARNING", "sound", "%s %s" % (path, action))
        for node in ET.fromstring(self.resource("Audio/list.xml")):
            count += 1
            text = (node.text or "").strip()
            self.need_file(text.replace("\\", "/"), "WARNING", "sound", "Audio/list.xml")
        self.stats["sound references"] = count

    def check_code_literals(self):
        frames = self.frames(self.sheets)
        count = 0
        for base, exts in ((self.src, (".cpp", ".h", ".hpp")), (self.lua, (".lua",))):
            for root, dirs, names in os.walk(base):
                dirs[:] = [d for d in dirs if d != "framework"]
                for n in sorted(names):
                    if not n.endswith(exts):
                        continue
                    text = self.read(os.path.join(root, n))
                    # Drop comments, but not the // inside a URL.
                    text = re.sub(r"--\[\[.*?\]\]", "", text, flags=re.S) if n.endswith(".lua") \
                        else re.sub(r"/\*.*?\*/", "", text, flags=re.S)
                    text = re.sub(r"(?m)--.*$" if n.endswith(".lua") else r"(?m)(^|\s)//.*$", "", text)
                    # Music and menu sounds are written as a folder prefix plus a name.
                    text = re.sub(r"""_?soundPerfix (?:\.\. )?["']""", '"Audio/Menu/', text)
                    text = re.sub(r"""_?musicPerfix (?:\.\. )?["']""", '"Audio/Music/', text)
                    text = text.replace("Audio/Menu/Audio/Menu/", "Audio/Menu/")
                    for m in re.finditer(r"""["'](#?[\w/]+\.(?:png|plist|ogg|fnt|tmx|xml))["']""", text):
                        # Skip pieces joined to other text, such as name .. '_half.png'
                        before, after = text[:m.start()].rstrip(), text[m.end():].lstrip()
                        if before.endswith(("..", "+")) or after.startswith(".."):
                            continue
                        name = m.group(1)
                        count += 1
                        if name.lstrip("#") in frames or name in self.files or name in UNREACHABLE:
                            continue
                        level = "WARNING" if name.endswith(".ogg") else "ERROR"
                        self.need_file(name.lstrip("#"), level, "code", n)
        self.stats["names in code"] = count

    def check_fonts_and_maps(self):
        for fnt in sorted(f for f in self.files if f.endswith(".fnt")):
            for page in re.findall(r'(?m)^page .*file="([^"]+)"', self.resource(fnt).decode("utf-8", "replace")):
                self.need_file("%s/%s" % (os.path.dirname(fnt), page), "ERROR", "font", fnt)
        maps = sorted(f for f in self.files if f.endswith(".tmx"))
        for i, tmx in enumerate(maps, 1):
            for image in ET.fromstring(self.resource(tmx)).iter("image"):
                self.need_file("%s/%s" % (os.path.dirname(tmx), image.get("source")), "ERROR", "map", tmx)
            for need in ("Maps/%d.tmx" % i, "Maps/map_bg%d.png" % i, "Unit/Tower/Tower%d.plist" % i):
                self.need_file(need, "ERROR", "map", tmx)
        self.stats["maps"] = len(maps)

    def check_credits(self):
        """Config/credits.txt, shown by CreditsLayer.cpp."""
        path = "Config/credits.txt"
        if not self.need_file(path, "ERROR", "credits", "CreditsLayer.cpp"):
            return
        section, names = None, 0
        try:
            text = self.resource(path).decode("utf-8-sig")
        except UnicodeDecodeError:
            self.add("ERROR", "credits", path, "must be saved as UTF-8")
            return
        for number, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            where = "%s line %d" % (path, number)
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].strip()
                if not section:
                    self.add("ERROR", "credits", where, "the section has no name")
                continue
            if section is None:
                self.add("ERROR", "credits", where, "comes before the first [Section], so it is not shown")
            fields = line.split("|")
            if not any(f.strip() for f in fields):
                self.add("ERROR", "credits", where, "is empty, so it is not shown")
            elif len(fields) > 3:
                self.add("ERROR", "credits", where, "has more than name | work | link")
            elif fields[0].strip():
                names += 1
        self.stats["credited names"] = names

    def run(self):
        self.check_sheets()
        self.load_units()
        self.load_effects()
        self.load_traps()
        heroes = self.check_roster()
        self.check_animations(heroes)
        self.check_sounds()
        self.check_code_literals()
        self.check_fonts_and_maps()
        self.check_credits()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description="Check the game's assets without changing them.")
    ap.add_argument("--game", default=os.path.join(here, "..", "projects", "NarutoSenki"), help="game folder")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    args = ap.parse_args()

    v = Validator(args.game)
    v.run()
    issues = sorted(v.issues)
    errors = sum(i[0] == "ERROR" for i in issues)
    warnings = len(issues) - errors
    if args.json:
        print(json.dumps({"stats": v.stats, "errors": errors, "warnings": warnings,
                          "issues": [dict(zip(("level", "check", "where", "message"), i)) for i in issues]}, indent=2))
    else:
        print("Checked " + ", ".join("%d %s" % (n, k) for k, n in v.stats.items()))
        for level, check, where, message in issues:
            print("%-7s [%s] %s: %s" % (level, check, where, message))
        print("%d errors, %d warnings" % (errors, warnings))
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
