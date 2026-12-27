#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from audit_residual_english import class_utf8_constants, likely_english
from tools.patch_class_utf8 import patch_class

ROOT = Path(__file__).parent
JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
OVERLAY = ROOT / "overlay"
PT_LANG = OVERLAY / "Server" / "Languages" / "pt-BR"
CACHE = ROOT / "tools" / "page_class_literals_ptbr.json"
CLASS_NAME = re.compile(
    r"(?:Page|Ui|Hud)\.class$|"
    r"(?:BubbleLines|ReactLines|ToolHuds)\.class$|"
    r"(?:ClinicCareSystem\$Availability|CommunityCenterService|GuardKitService|"
    r"GuardDutyService|GuildResidentInvitation|HuntService(?:\$Run)?|InnOutreach|"
    r"CharterRelocationService|PlotPlacementService|PlotPlacementValidator|"
    r"TownProjectsService|CourierAssignments|TownWarehouse|TownWorkplaces|"
    r"WorkplaceRules)\.class$"
)
LANG_LINE = re.compile(r"^\s*([^#!\s][^=]*?)\s*=\s*(.*)$")
CONTROL = re.compile(r"([\x00-\x1f]+|\{[^{}]+\}|%\d*\$?[A-Za-z]|<[^>]+>)")
SEP = "ZXQCLASSSPLITQXZ"


def parse_lang(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in text.splitlines():
        match = LANG_LINE.match(line)
        if match:
            result[match.group(1).strip()] = match.group(2).strip()
    return result


def translation_memory() -> dict[str, str]:
    memory: dict[str, str] = {}
    with zipfile.ZipFile(JAR) as jar:
        names = set(jar.namelist())
        for en_name in sorted(n for n in names if n.startswith("Server/Languages/en-US/") and n.endswith(".lang")):
            filename = Path(en_name).name
            pt_path = PT_LANG / filename
            if not pt_path.exists():
                continue
            en = parse_lang(jar.read(en_name).decode("utf-8-sig"))
            pt = parse_lang(pt_path.read_text(encoding="utf-8-sig"))
            for key, source in en.items():
                translated = pt.get(key)
                if translated and translated != source:
                    memory.setdefault(source, translated)
    return memory


def protect(text: str) -> tuple[str, list[str]]:
    saved: list[str] = []
    def repl(match: re.Match[str]) -> str:
        saved.append(match.group(0))
        return f"ZXQPH{len(saved):04d}QXZ"
    return CONTROL.sub(repl, text), saved


def restore(text: str, saved: list[str]) -> str:
    for index, original in enumerate(saved, 1):
        text = text.replace(f"ZXQPH{index:04d}QXZ", original)
    return text


def google_translate(text: str) -> str:
    payload = urllib.parse.urlencode(
        {"client": "gtx", "sl": "en", "tl": "pt", "dt": "t", "q": text}
    ).encode("utf-8")
    request = urllib.request.Request(
        "https://translate.googleapis.com/translate_a/single",
        data=payload,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        data = json.loads(response.read().decode("utf-8"))
    return "".join(part[0] for part in data[0] if part and part[0] is not None)


def polish(text: str) -> str:
    replacements = {
        "Town Hall": "Prefeitura",
        "town hall": "prefeitura",
        "local de trabalho": "local de trabalho",
        "aldeão": "morador",
        "aldeões": "moradores",
        "Maestria": "Maestria",
        "mochila": "mochila",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    return text.strip()


def argos_translate_safe(source: str) -> str:
    os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"
    from argostranslate.translate import translate as argos_translate

    pieces = CONTROL.split(source)
    translated: list[str] = []
    for piece in pieces:
        if not piece:
            continue
        if CONTROL.fullmatch(piece):
            translated.append(piece)
        else:
            translated.append(argos_translate(piece, "en", "pt"))
    return polish("".join(translated))


def main() -> None:
    cache: dict[str, str] = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    memory = translation_memory()
    with zipfile.ZipFile(JAR) as jar:
        class_names = sorted(name for name in jar.namelist() if CLASS_NAME.search(name))
        pending_by_class: dict[str, list[str]] = {}
        for name in class_names:
            overlay_path = OVERLAY / Path(name)
            data = overlay_path.read_bytes() if overlay_path.exists() else jar.read(name)
            values = sorted({value for value in class_utf8_constants(data) if likely_english(value)})
            values = [
                value for value in values
                if not any(token in value for token in ("/", "(", ")", "#", "%s", "Exception"))
                and not re.fullmatch(r"[A-Za-z0-9_.$-]+", value)
            ]
            if values:
                pending_by_class[name] = values

        all_values = sorted({value for values in pending_by_class.values() for value in values})
        unresolved = [value for value in all_values if value not in cache and value not in memory]
        print(f"Classes: {len(pending_by_class)}; textos: {len(all_values)}; novos: {len(unresolved)}")

        offline = "--offline" in __import__("sys").argv
        if offline:
            for index, source in enumerate(unresolved, 1):
                cache[source] = argos_translate_safe(source)
                if index % 20 == 0 or index == len(unresolved):
                    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    print(f"Traduzidos {index}/{len(unresolved)} (offline)")
            unresolved = []

        batch_size = 18
        for start in range(0, len(unresolved), batch_size):
            batch = unresolved[start:start + batch_size]
            protected_batch: list[str] = []
            saved_batch: list[list[str]] = []
            for source in batch:
                protected, saved = protect(source)
                protected_batch.append(protected)
                saved_batch.append(saved)
            last_error: Exception | None = None
            for attempt in range(4):
                try:
                    joined = f"\n{SEP}\n".join(protected_batch)
                    translated_joined = google_translate(joined)
                    translated_batch = [
                        part.strip() for part in re.split(rf"\s*{SEP}\s*", translated_joined)
                    ]
                    if len(translated_batch) != len(batch):
                        raise ValueError(
                            f"Lote retornou {len(translated_batch)} partes; esperado {len(batch)}"
                        )
                    for source, translated, saved in zip(batch, translated_batch, saved_batch):
                        cache[source] = polish(restore(translated, saved))
                    last_error = None
                    break
                except Exception as exc:
                    last_error = exc
                    time.sleep(2 ** attempt)
            if last_error is not None:
                raise last_error
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Traduzidos {min(start + len(batch), len(unresolved))}/{len(unresolved)}")

        translations = {**cache, **memory}
        changed_total = 0
        for name, values in pending_by_class.items():
            overlay_path = OVERLAY / Path(name)
            if not overlay_path.exists():
                overlay_path.parent.mkdir(parents=True, exist_ok=True)
                with jar.open(name) as source, overlay_path.open("wb") as destination:
                    shutil.copyfileobj(source, destination)
            replacements = {value: translations[value] for value in values if value in translations}
            changed = patch_class(overlay_path, replacements)
            changed_total += changed
            print(f"{name}: {changed}")
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Total substituído: {changed_total}")


if __name__ == "__main__":
    main()
