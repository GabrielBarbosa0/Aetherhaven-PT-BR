#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
PT_ROOT = ROOT / "overlay" / "Server" / "Languages" / "pt-BR"
LINE = re.compile(r"^\s*([^#!\s][^=]*?)\s*=\s*(.*)$")
REF = re.compile(r'"([a-z0-9_]+)\.([a-zA-Z0-9_.]+)"')
PLACEHOLDER = re.compile(r"\{[^{}]+\}|%[a-zA-Z]|<[^>]+>")
ENGLISH_MARKERS = {
    "the", "this", "that", "these", "those", "your", "you", "yours", "with", "without",
    "from", "into", "about", "after", "before", "where", "when", "while", "what", "which",
    "would", "could", "should", "will", "shall", "have", "has", "had", "here", "there",
    "build", "building", "town", "museum", "guild", "house", "work", "worker", "ready",
    "collect", "complete", "view", "leave", "back", "hello", "good", "thank", "birthday",
    "later", "perhaps", "understood", "bring", "take", "make", "find", "need", "place",
    "room", "hall", "door", "item", "items", "storage", "reward", "resident", "residents",
    "profession", "curator", "crafter", "doctor", "leatherworker", "stablemaster", "manager",
}
NEUTRAL_KEYS = re.compile(r"(^|\.)(speaker|id|sound|clip|npc|role|debug)(\.|$)", re.I)


def parse(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for raw in text.splitlines():
        match = LINE.match(raw)
        if match:
            result[match.group(1).strip()] = match.group(2).strip()
    return result


def words(value: str) -> set[str]:
    clean = PLACEHOLDER.sub(" ", value.lower())
    return set(re.findall(r"[a-z]+", clean))


def likely_untranslated(key: str, value: str) -> bool:
    if NEUTRAL_KEYS.search(key):
        return False
    tokens = words(value)
    return bool(tokens & ENGLISH_MARKERS)


with zipfile.ZipFile(JAR) as jar:
    names = set(jar.namelist())
    en_files = sorted(
        name for name in names
        if name.startswith("Server/Languages/en-US/") and name.endswith(".lang")
    )
    records: list[tuple[str, str, str, str | None]] = []
    effective_by_file: dict[str, tuple[dict[str, str], dict[str, str]]] = {}
    for en_name in en_files:
        filename = Path(en_name).name
        en = parse(jar.read(en_name).decode("utf-8-sig"))
        overlay = PT_ROOT / filename
        pt_name = f"Server/Languages/pt-BR/{filename}"
        if overlay.exists():
            pt = parse(overlay.read_text(encoding="utf-8-sig"))
        elif pt_name in names:
            pt = parse(jar.read(pt_name).decode("utf-8-sig"))
        else:
            pt = {}
        effective_by_file[Path(filename).stem] = (en, pt)
        for key, source in en.items():
            records.append((filename, key, source, pt.get(key)))

    dialogue_refs: set[tuple[str, str]] = set()
    for name in names:
        if name.startswith("Server/Aetherhaven/Dialogue/") and name.endswith(".json"):
            text = jar.read(name).decode("utf-8-sig")
            dialogue_refs.update(REF.findall(text))


def summarize(rows: list[tuple[str, str, str, str | None]]) -> dict[str, object]:
    total = len(rows)
    present = sum(pt is not None for _, _, _, pt in rows)
    missing = total - present
    missing_rows = [(f, k, en) for f, k, en, pt in rows if pt is None]
    identical = [(f, k, en) for f, k, en, pt in rows if pt is not None and en == pt]
    likely = [(f, k, en) for f, k, en in identical if likely_untranslated(k, en)]
    mixed = [
        (f, k, pt) for f, k, _, pt in rows
        if pt is not None and likely_untranslated(k, pt)
    ]
    strict_translated = total - missing - len(identical)
    conservative_translated = total - missing - len(likely)
    return {
        "total": total,
        "present": present,
        "missing": missing,
        "missing_examples": missing_rows[:100],
        "files_with_missing": Counter(f for f, _, _ in missing_rows).most_common(30),
        "identical": len(identical),
        "likely_untranslated": len(likely),
        "coverage_present_pct": round(present * 100 / total, 2) if total else 100,
        "strict_changed_pct": round(strict_translated * 100 / total, 2) if total else 100,
        "conservative_translated_pct": round(conservative_translated * 100 / total, 2) if total else 100,
        "identical_examples": identical[:80],
        "files_with_identical": Counter(f for f, _, _ in identical).most_common(30),
        "likely_examples": likely[:40],
        "files_with_likely": Counter(f for f, _, _ in likely).most_common(20),
        "possible_english_fragments": mixed[:80],
        "files_with_possible_english_fragments": Counter(f for f, _, _ in mixed).most_common(30),
    }


dialogue_rows: list[tuple[str, str, str, str | None]] = []
unresolved_list: list[tuple[str, str]] = []
unresolved_refs = 0
for stem, key in sorted(dialogue_refs):
    pair = effective_by_file.get(stem)
    if not pair or key not in pair[0]:
        unresolved_refs += 1
        unresolved_list.append((stem, key))
        continue
    en, pt = pair
    dialogue_rows.append((f"{stem}.lang", key, en[key], pt.get(key)))

result = {
    "all_language_entries": summarize(records),
    "dialogue_referenced_entries": summarize(dialogue_rows),
    "dialogue_refs_not_found_in_en_us": unresolved_refs,
    "dialogue_refs_not_found_list": unresolved_list,
    "language_files_en_us": len(effective_by_file),
}
print(json.dumps(result, ensure_ascii=False, indent=2))
