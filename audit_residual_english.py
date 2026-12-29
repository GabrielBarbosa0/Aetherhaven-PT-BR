#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
OVERLAY = ROOT / "overlay"

MARKERS = {
    "a", "about", "active", "after", "all", "and", "animal", "animals", "are",
    "as", "ask", "available", "back", "before", "build", "building", "buildings",
    "button", "can", "cancel", "choose", "city", "claim", "clear", "click", "close",
    "complete", "completed", "confirm", "continue", "current", "day", "description",
    "each", "empty", "energy", "for", "from", "get", "gold", "has", "have", "here",
    "house", "how", "in", "inn", "is", "item", "items", "leave", "level", "locked",
    "materials", "menu", "need", "needs", "next", "no", "not", "of", "open", "owned",
    "page", "pen", "people", "place", "player", "previous", "ready", "required", "reset",
    "resident", "residents", "reward", "save", "select", "shop", "slot", "storage", "talk",
    "the", "this", "to", "town", "unlocked", "upgrade", "use", "view", "villager",
    "villagers", "where", "with", "work", "worker", "workplace", "you", "your",
}
PORTUGUESE = {
    "a", "ao", "aos", "as", "com", "como", "da", "das", "de", "do", "dos", "e",
    "em", "esta", "este", "isso", "na", "nas", "no", "nos", "o", "os", "ou", "para",
    "por", "que", "se", "seu", "sua", "um", "uma", "você",
}
USER_JSON_KEYS = re.compile(
    r"(?:^|_)(?:displayname|description|title|subtitle|body|text|label|hint|tooltip|message|prompt|name)$",
    re.I,
)
LANG_LINE = re.compile(r"^\s*([^#!\s][^=]*?)\s*=\s*(.*)$")
UI_TEXT = re.compile(
    r"(?:Text|TextTooltip|Tooltip|Title|Subtitle|Description|Hint)\s*:\s*"
    r'"((?:[^"\\]|\\.){2,})"',
    re.I,
)
WORDS = re.compile(r"[A-Za-zÀ-ÿ']+")


def likely_english(text: str) -> bool:
    if len(text) < 4 or text.startswith(("http://", "https://")):
        return False
    if re.fullmatch(r"[A-Z0-9_./:#@+\-]+", text) and " " not in text:
        return False
    words = [word.lower() for word in WORDS.findall(text)]
    if len(words) < 2:
        return False
    en = sum(word in MARKERS for word in words)
    pt = sum(word in PORTUGUESE for word in words)
    return en >= 2 and en > pt


def effective_files() -> dict[str, bytes]:
    with zipfile.ZipFile(JAR) as jar:
        files = {name: jar.read(name) for name in jar.namelist() if not name.endswith("/")}
    for path in OVERLAY.rglob("*"):
        if path.is_file():
            files[path.relative_to(OVERLAY).as_posix()] = path.read_bytes()
    return files


def class_utf8_constants(data: bytes) -> list[str]:
    if len(data) < 10 or data[:4] != b"\xca\xfe\xba\xbe":
        return []
    count = struct.unpack_from(">H", data, 8)[0]
    offset = 10
    result: list[str] = []
    index = 1
    while index < count and offset < len(data):
        tag = data[offset]
        offset += 1
        if tag == 1:
            size = struct.unpack_from(">H", data, offset)[0]
            offset += 2
            raw = data[offset:offset + size]
            offset += size
            try:
                result.append(raw.decode("utf-8"))
            except UnicodeDecodeError:
                pass
        elif tag in {3, 4}:
            offset += 4
        elif tag in {5, 6}:
            offset += 8
            index += 1
        elif tag in {7, 8, 16, 19, 20}:
            offset += 2
        elif tag in {9, 10, 11, 12, 17, 18}:
            offset += 4
        elif tag == 15:
            offset += 3
        else:
            break
        index += 1
    return result


def scan_file(name: str, data: bytes) -> list[tuple[str, str]]:
    suffix = Path(name).suffix.lower()
    findings: list[tuple[str, str]] = []
    if suffix == ".class":
        for value in class_utf8_constants(data):
            if (
                likely_english(value)
                and not any(token in value for token in ("/", "(", ")", "#", "%s", "Exception"))
                and not re.fullmatch(r"[A-Za-z0-9_.$-]+", value)
            ):
                findings.append(("class", value))
        return findings
    if suffix not in {".lang", ".ui", ".json", ".md", ".txt", ".properties"}:
        return findings
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return findings
    if suffix == ".lang":
        for line in text.splitlines():
            match = LANG_LINE.match(line)
            if match and likely_english(match.group(2)):
                findings.append(("lang", f"{match.group(1).strip()} = {match.group(2).strip()}"))
    elif suffix == ".json":
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            value = None
        def walk(node: object, key: str = "") -> None:
            if isinstance(node, dict):
                for child_key, child in node.items():
                    walk(child, str(child_key))
            elif isinstance(node, list):
                for child in node:
                    walk(child, key)
            elif isinstance(node, str) and USER_JSON_KEYS.search(key) and likely_english(node):
                findings.append(("json", f"{key} = {node}"))
        walk(value)
    else:
        candidates = UI_TEXT.findall(text) if suffix == ".ui" else text.splitlines()
        for candidate in candidates:
            candidate = candidate.strip()
            if likely_english(candidate):
                findings.append((suffix.lstrip("."), candidate))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit possible English text in the mod and optional world data.")
    parser.add_argument("kinds", nargs="*", help="Optional output filters, such as lang, ui, json or class.")
    parser.add_argument("--world-root", type=Path, action="append", default=[],
                        help="World mod-data directory to scan; may be repeated. Read-only.")
    args = parser.parse_args()
    for world_root in args.world_root:
        if not world_root.is_dir():
            parser.error(f"World directory not found: {world_root}")
    sys.stdout.reconfigure(errors="replace")
    files = effective_files()
    findings: list[tuple[str, str, str]] = []
    for name, data in files.items():
        if name.startswith("Server/Languages/") and not name.startswith("Server/Languages/pt-BR/"):
            continue
        if "/GuideTopics/" in name and "/GuideTopics/pt-BR/" not in name:
            continue
        for kind, value in scan_file(name, data):
            findings.append((kind, name, value))
    for world_root in args.world_root:
        if not world_root.exists():
            continue
        for path in world_root.rglob("*.json"):
            for kind, value in scan_file(str(path), path.read_bytes()):
                findings.append((f"world-{kind}", str(path), value))
    print(f"TOTAL={len(findings)}")
    print("POR_TIPO=" + json.dumps(Counter(kind for kind, _, _ in findings), ensure_ascii=False))
    print("POR_ARQUIVO=" + json.dumps(Counter(name for _, name, _ in findings).most_common(40), ensure_ascii=False))
    selected = set(args.kinds)
    for kind, name, value in findings:
        if selected and kind not in selected:
            continue
        print(f"{kind}\t{name}\t{value}")


if __name__ == "__main__":
    main()
