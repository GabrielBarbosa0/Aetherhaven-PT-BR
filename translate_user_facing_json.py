#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

from audit_residual_english import likely_english

ROOT = Path(__file__).parent
JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
OVERLAY = ROOT / "overlay"
CACHE = ROOT / "tools" / "user_facing_json_ptbr.json"


def is_target(path: str, key: str, value: object) -> bool:
    if not isinstance(value, str) or not likely_english(value):
        return False
    if "." in value and " " not in value:
        return False
    if path == "manifest.json":
        return key == "Description"
    if path.startswith("Server/Aetherhaven/Buildings/"):
        return key in {"displayName", "description"}
    if path.startswith("Server/Aetherhaven/Festivals/"):
        return key in {"displayName", "description", "name"}
    if path.startswith("Server/Aetherhaven/HorseTracks/"):
        return key in {"Name", "Description", "displayName", "description"}
    if path.startswith("subplugin-packs/") and path.endswith("asset-pack.json"):
        return key == "Description"
    if path.startswith("subplugin-packs/") and "/Server/Aetherhaven/Buildings/" in path:
        return key in {"displayName", "description"}
    return False


def walk(value: object, path: str, found: set[str]) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if is_target(path, key, child):
                found.add(child)
            walk(child, path, found)
    elif isinstance(value, list):
        for child in value:
            walk(child, path, found)


def replace(value: object, path: str, translations: dict[str, str]) -> object:
    if isinstance(value, dict):
        return {
            key: translations.get(child, child) if is_target(path, key, child)
            else replace(child, path, translations)
            for key, child in value.items()
        }
    if isinstance(value, list):
        return [replace(child, path, translations) for child in value]
    return value


def polish(text: str) -> str:
    fixes = {
        "Câmara Municipal": "Prefeitura",
        "Câmara municipal": "Prefeitura",
        "aldeões": "moradores",
        "aldeão": "morador",
        "inventário da cidade": "estoque da cidade",
        "stock da cidade": "estoque da cidade",
        "edifício": "construção",
        "parcela": "terreno",
    }
    for source, target in fixes.items():
        text = text.replace(source, target)
    return text.strip()


def main() -> None:
    os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"
    from argostranslate.translate import translate

    cache: dict[str, str] = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    docs: dict[str, object] = {}
    sources: set[str] = set()
    with zipfile.ZipFile(JAR) as jar:
        names = [
            name for name in jar.namelist()
            if name == "manifest.json"
            or name.startswith("Server/Aetherhaven/Buildings/") and name.endswith(".json")
            or name.startswith("Server/Aetherhaven/Festivals/") and name.endswith(".json")
            or name.startswith("Server/Aetherhaven/HorseTracks/") and name.endswith(".json")
            or name.startswith("subplugin-packs/") and name.endswith("asset-pack.json")
            or name.startswith("subplugin-packs/") and "/Server/Aetherhaven/Buildings/" in name and name.endswith(".json")
        ]
        for name in sorted(names):
            overlay = OVERLAY / Path(name)
            raw = overlay.read_text(encoding="utf-8-sig") if overlay.exists() else jar.read(name).decode("utf-8-sig")
            doc = json.loads(raw)
            docs[name] = doc
            walk(doc, name, sources)

    pending = sorted(source for source in sources if source not in cache)
    print(f"Textos visíveis em JSON: {len(sources)}; novos: {len(pending)}")
    for index, source in enumerate(pending, 1):
        cache[source] = polish(translate(source, "en", "pt"))
        if index % 10 == 0 or index == len(pending):
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Traduzidos {index}/{len(pending)}")

    if "--apply" not in sys.argv:
        print("Cache gerado; use --apply depois da revisão.")
        return

    changed = 0
    for name, doc in docs.items():
        updated = replace(doc, name, cache)
        if updated == doc:
            continue
        target = OVERLAY / Path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        changed += 1
    print(f"JSONs atualizados no overlay: {changed}")


if __name__ == "__main__":
    main()
