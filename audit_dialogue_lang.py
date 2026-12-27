#!/usr/bin/env python3
from __future__ import annotations

import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).parent
JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
OVERLAY = ROOT / "overlay" / "Server" / "Languages" / "pt-BR"
LINE = re.compile(r"^\s*([^#!\s][^=]*?)\s*=\s*(.*)$")


def parse(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for raw in text.splitlines():
        match = LINE.match(raw)
        if match:
            result[match.group(1).strip()] = match.group(2).strip()
    return result


def likely_user_facing_english(key: str, value: str) -> bool:
    if key.endswith(".speaker") or key.startswith("npcRoles."):
        return False
    if re.fullmatch(r"[A-Z0-9_./:#@-]+", value) and " " not in value:
        return False
    return bool(re.search(r"\b(the|this|that|your|you|is|are|to|for|with|from|build|town|museum|guild|hello|good|take|view|leave|work|house|ready|birthday)\b", value, re.I))


with zipfile.ZipFile(JAR) as jar:
    names = set(jar.namelist())
    dialogue_prefixes: set[str] = set()
    for name in names:
        if not name.startswith("Server/Aetherhaven/Dialogue/") or not name.endswith(".json"):
            continue
        text = jar.read(name).decode("utf-8-sig")
        dialogue_prefixes.update(
            match.group(1)
            for match in re.finditer(r'"([a-z0-9_]+)\.[a-zA-Z0-9_.]+"', text)
        )
    en_names = sorted(
        name for name in names
        if name.startswith("Server/Languages/en-US/") and name.endswith(".lang")
    )
    for en_name in en_names:
        filename = Path(en_name).name
        if Path(filename).stem not in dialogue_prefixes:
            continue
        en = parse(jar.read(en_name).decode("utf-8-sig"))
        overlay_path = OVERLAY / filename
        pt_name = f"Server/Languages/pt-BR/{filename}"
        if overlay_path.exists():
            pt = parse(overlay_path.read_text(encoding="utf-8-sig"))
        elif pt_name in names:
            pt = parse(jar.read(pt_name).decode("utf-8-sig"))
        else:
            pt = {}
        missing = [(key, en[key]) for key in en.keys() - pt.keys()]
        identical = [
            (key, value) for key, value in en.items()
            if pt.get(key) == value and likely_user_facing_english(key, value)
        ]
        if missing or identical:
            print(f"\n{filename}: ausentes={len(missing)} ingles_identico={len(identical)}")
            for kind, entries in (("AUSENTE", sorted(missing)), ("INGLES", sorted(identical))):
                for key, value in entries:
                    print(f"  {kind} | {key} = {value}")
