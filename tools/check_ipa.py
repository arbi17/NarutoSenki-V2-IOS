#!/usr/bin/env python3
"""Checks that a built IPA holds exactly the files of this checkout. Changes nothing.

Usage: check_ipa.py <ipa> <commit>
"""
import hashlib
import os
import plistlib
import re
import sys
import zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "NarutoSenki")
APP = "Payload/NarutoSenki.app/"


def files(folder):
    for base, _, names in os.walk(os.path.join(ROOT, folder)):
        for name in names:
            path = os.path.join(base, name)
            yield os.path.relpath(path, os.path.join(ROOT, folder)).replace(os.sep, "/"), path


def main(ipa_path, commit):
    errors = []
    with zipfile.ZipFile(ipa_path) as ipa:
        names = set(ipa.namelist())
        info = plistlib.loads(ipa.read(APP + "Info.plist"))
        if info.get("SourceCommit") != commit:
            errors.append(f"built from {info.get('SourceCommit')}, expected {commit}")

        expected = set()
        for folder, target in (("Resources", "res/"), ("lua", "lua/")):
            for rel, path in files(folder):
                if folder == "Resources" and rel.endswith(".ogg"):
                    # The build converts sounds, so only check that the result is there.
                    stem = APP + target + rel[: -len(".ogg")]
                    found = {stem + ".caf", stem + ".m4a"} & names
                    expected |= found
                    if not found:
                        errors.append(f"sound not converted: {rel}")
                    continue
                inside = APP + target + rel
                expected.add(inside)
                if inside not in names:
                    errors.append(f"missing: {rel}")
                    continue
                with open(path, "rb") as f:
                    if f.read() != ipa.read(inside):
                        errors.append(f"different: {rel}")
        extra = {n for n in names if n.startswith((APP + "res/", APP + "lua/")) and not n.endswith("/")} - expected
        errors += [f"not in the repository: {n}" for n in sorted(extra)]

        with open(os.path.join(ROOT, "Classes", "Data", "Version.h"), encoding="utf-8") as f:
            code = re.search(r'VERSION_CODE "v ?([^"]+)"', f.read()).group(1)
        if f"v {code}".encode() not in ipa.read(APP + "NarutoSenki"):
            errors.append(f"version {code} is not in the program")

    if errors:
        print("\n".join(errors[:50]))
        print(f"::error::IPA does not match the code: {len(errors)} problems")
        return 1

    with open(ipa_path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print(f"::notice title=IPA matches the code::version {code}, commit {commit}, {len(expected)} game files, sha256 {digest}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"name={code}-{commit[:7]}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
