#!/usr/bin/env python3
"""Checks every add-on and, with --write, puts them together in index.json.

The rules are the same as in Islet's Sources/IsletCore/AddOnPackage.swift.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYS = {"api", "name", "summary", "author", "version", "icon", "refreshMinutes", "hosts", "settings"}
KINDS = {"text": str, "address": str, "number": (int, float), "toggle": bool}
LOCAL = (".local", ".lan", ".internal", ".localhost")


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def problems(folder, data, script):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", folder.name):
        yield "the folder name may only have a-z, 0-9 and -, 2 to 40 characters"
    extra = [p.name for p in folder.iterdir() if p.name not in ("addon.json", "main.js", "README.md")]
    if extra:
        yield f"only addon.json, main.js and README.md belong here, not {', '.join(sorted(extra))}"
    if not isinstance(data, dict) or set(data) != KEYS:
        yield f"addon.json needs exactly these keys: {', '.join(sorted(KEYS))}"
        return
    if data["api"] != 1 or isinstance(data["api"], bool):
        yield "api has to be 1"
    for key, longest in (("name", 40), ("summary", 160), ("author", 40), ("icon", 60)):
        if not isinstance(data[key], str) or not 1 <= len(data[key]) <= longest:
            yield f"{key} has to be a text of 1 to {longest} characters"
    if type(data["version"]) is not int or data["version"] < 1:
        yield "version has to be a whole number from 1"
    if not is_number(data["refreshMinutes"]) or not 1 <= data["refreshMinutes"] <= 1440:
        yield "refreshMinutes has to be between 1 and 1440"
    if not isinstance(data["hosts"], list):
        yield "hosts has to be a list"
    else:
        for host in data["hosts"]:
            if not isinstance(host, str) or not re.fullmatch(r"([a-z0-9-]+\.)+[a-z]{2,}", host) or host.endswith(LOCAL):
                yield f"host {host!r} has to be a full public name such as api.example.com"
    if not isinstance(data["settings"], list):
        yield "settings has to be a list"
    else:
        keys = []
        for setting in data["settings"]:
            if not isinstance(setting, dict) or set(setting) != {"key", "title", "type", "default"}:
                yield "every setting needs exactly key, title, type and default"
                continue
            keys.append(setting["key"])
            if not isinstance(setting["key"], str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9]{0,29}", setting["key"]):
                yield f"setting key {setting['key']!r} may only have letters and digits"
            if not isinstance(setting["title"], str) or not setting["title"]:
                yield f"setting {setting['key']} needs a title"
            kind, value = setting["type"], setting["default"]
            fits = kind in KINDS and isinstance(value, KINDS[kind]) and (kind == "toggle" or not isinstance(value, bool))
            if not fits:
                yield f"setting {setting['key']}: type is one of {', '.join(KINDS)} and default has to match it"
        if len({str(key) for key in keys}) != len(keys):
            yield "two settings have the same key"
    if not script or len(script.encode()) > 64_000:
        yield "main.js has to have between 1 and 64000 bytes"
    if "refresh" not in script:
        yield "main.js needs a function named refresh"


def main():
    addons, failed = [], False
    for folder in sorted((ROOT / "addons").iterdir()):
        if folder.name == ".DS_Store":
            continue
        try:
            if any(path.is_symlink() for path in [folder, *folder.iterdir()]):
                raise ValueError("links are not allowed")
            data = json.loads((folder / "addon.json").read_text(encoding="utf-8"))
            script = (folder / "main.js").read_text(encoding="utf-8")
            found = list(problems(folder, data, script))
        except (OSError, ValueError) as error:
            found = [str(error)]
        for text in found:
            failed = True
            print(f"addons/{folder.name}: {text}")
        if not found:
            addons.append({"id": folder.name, **data, "script": script})
    if failed:
        sys.exit(1)
    print(f"{len(addons)} add-ons are fine")
    if "--write" in sys.argv:
        text = json.dumps({"addons": addons}, ensure_ascii=False, indent=1) + "\n"
        (ROOT / "index.json").write_text(text, encoding="utf-8")


main()
