#!/usr/bin/env python3
"""Synchronize raw building-name fallbacks with the pt-BR language tables."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LANG_DIR = ROOT / "overlay" / "Server" / "Languages" / "pt-BR"
BUILDINGS_DIR = ROOT / "overlay" / "Server" / "Aetherhaven" / "Buildings"
DISPLAY_NAME_RE = re.compile(r'("displayName"\s*:\s*)"(?:[^"\\]|\\.)*"')


def load_translations() -> dict[str, str]:
    translations: dict[str, str] = {}
    for path in sorted(LANG_DIR.glob("*.lang")):
        prefix = path.stem
        for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            translations[f"{prefix}.{key.strip()}"] = value.strip()
    return translations


def main() -> None:
    translations = load_translations()
    changed = 0
    missing: list[tuple[Path, str]] = []

    for path in sorted(BUILDINGS_DIR.rglob("*.json")):
        raw = path.read_text(encoding="utf-8-sig")
        document = json.loads(raw)
        lang_key = document.get("displayNameLangKey")
        current = document.get("displayName")
        if not isinstance(lang_key, str) or not isinstance(current, str):
            continue
        translated = translations.get(lang_key)
        if translated is None:
            missing.append((path, lang_key))
            continue
        if current == translated:
            continue

        replacement = json.dumps(translated, ensure_ascii=False)
        updated, count = DISPLAY_NAME_RE.subn(r"\1" + replacement, raw, count=1)
        if count != 1:
            raise RuntimeError(f"Could not update displayName in {path}")
        path.write_text(updated, encoding="utf-8")
        changed += 1
        print(f"{path.relative_to(ROOT)}: {current} -> {translated}")

    print(f"Updated building fallbacks: {changed}")
    if missing:
        print(f"Missing translations: {len(missing)}")
        for path, lang_key in missing:
            print(f"{path.relative_to(ROOT)}: {lang_key}")


if __name__ == "__main__":
    main()
