#!/usr/bin/env python3
"""Completa pt-BR com todas as chaves ausentes de en-US.

Preserva as traducoes existentes, reutiliza traducoes ja presentes como memoria e
usa o Google Translate apenas para valores novos. O cache permite retomar a
execucao sem repetir requisicoes.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


SEPARATOR = "ZXQSPLITLANGQXZ"
PLACEHOLDER_RE = re.compile(
    r"(\{[^{}]+\}|\$\{[^{}]+\}|%\d+\$[a-zA-Z]|%[a-zA-Z]|<[^>]+>|\\[nrt])"
)
LINE_RE = re.compile(r"^(?P<indent>\s*)(?P<key>[^#!\s][^=]*?)(?P<before>\s*)=(?P<after>\s*)(?P<value>.*)$")


@dataclass(frozen=True)
class Entry:
    relative_file: Path
    key: str
    value: str


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def parse_folder(folder: Path) -> tuple[dict[str, Entry], list[str]]:
    entries: dict[str, Entry] = {}
    duplicates: list[str] = []
    for path in sorted(folder.rglob("*.lang")):
        rel = path.relative_to(folder)
        for line_no, line in enumerate(read_text(path).splitlines(), 1):
            match = LINE_RE.match(line)
            if not match:
                continue
            key = match.group("key").strip()
            entry = Entry(rel, key, match.group("value"))
            if key in entries:
                duplicates.append(f"{key}: {entries[key].relative_file} e {rel}:{line_no}")
            else:
                entries[key] = entry
    return entries, duplicates


def protect(text: str) -> tuple[str, list[str]]:
    saved: list[str] = []

    def repl(match: re.Match[str]) -> str:
        saved.append(match.group(0))
        return f"ZXQPH{len(saved) - 1:04d}QXZ"

    return PLACEHOLDER_RE.sub(repl, text), saved


def restore(text: str, saved: list[str]) -> str:
    for index, original in enumerate(saved):
        token = f"ZXQPH{index:04d}QXZ"
        if token not in text:
            raise ValueError(f"placeholder perdido na traducao: {token}")
        text = text.replace(token, original)
    return text


def google_translate(text: str, timeout: int = 40) -> str:
    payload = urllib.parse.urlencode(
        {"client": "gtx", "sl": "en", "tl": "pt", "dt": "t", "q": text}
    ).encode("utf-8")
    request = urllib.request.Request(
        "https://translate.googleapis.com/translate_a/single",
        data=payload,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return "".join(part[0] for part in data[0] if part and part[0] is not None)


def looks_language_neutral(value: str) -> bool:
    stripped = PLACEHOLDER_RE.sub("", value).strip()
    if not stripped:
        return True
    if re.fullmatch(r"[-+]?\d+(?:[.,]\d+)?%?", stripped):
        return True
    if re.fullmatch(r"[A-Z0-9_./:#@-]+", stripped) and " " not in stripped:
        return True
    return False


def load_cache(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    return json.loads(read_text(path))


def save_cache(path: Path, cache: dict[str, str]) -> None:
    path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def translate_values(
    values: list[str], cache_path: Path, memory: dict[str, str], offline: bool = False
) -> dict[str, str]:
    cache = load_cache(cache_path)
    result: dict[str, str] = {}
    pending: list[str] = []

    for value in values:
        if value in memory:
            result[value] = memory[value]
        elif value in cache:
            result[value] = cache[value]
        elif looks_language_neutral(value):
            result[value] = value
            cache[value] = value
        else:
            pending.append(value)

    print(f"Valores unicos: {len(values)}; memoria/cache/neutros: {len(result)}; a traduzir: {len(pending)}")

    index = 0
    while index < len(pending):
        batch: list[str] = []
        protected_batch: list[str] = []
        saved_batch: list[list[str]] = []
        char_count = 0
        while index + len(batch) < len(pending) and len(batch) < 24:
            value = pending[index + len(batch)]
            protected, saved = protect(value)
            added = len(protected) + len(SEPARATOR) + 2
            if batch and char_count + added > 3600:
                break
            batch.append(value)
            protected_batch.append(protected)
            saved_batch.append(saved)
            char_count += added

        joined = f"\n{SEPARATOR}\n".join(protected_batch)
        error: Exception | None = None
        if offline:
            try:
                os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"
                from argostranslate.translate import translate as argos_translate

                translated_joined = argos_translate(joined, "en", "pt")
                translated_parts = [part.strip() for part in re.split(rf"\s*{SEPARATOR}\s*", translated_joined)]
                if len(translated_parts) != len(batch):
                    raise ValueError(f"lote local retornou {len(translated_parts)} partes, esperado {len(batch)}")
                restored = [restore(text, saved) for text, saved in zip(translated_parts, saved_batch)]
                for source, translated in zip(batch, restored):
                    result[source] = translated
                    cache[source] = translated
                index += len(batch)
                save_cache(cache_path, cache)
                if index % 120 < len(batch) or index == len(pending):
                    print(f"Traduzidos {index}/{len(pending)} valores novos (offline)", flush=True)
                continue
            except Exception as exc:
                # Alguns modelos removem um token protegido em lotes longos.
                # Nesse caso, traduz cada trecho ao redor dos placeholders e
                # reinsere os placeholders originais sem alteracao.
                print(f"Lote local exigiu modo seguro: {exc}", flush=True)
                for source in batch:
                    pieces = PLACEHOLDER_RE.split(source)
                    translated_pieces: list[str] = []
                    for piece in pieces:
                        if not piece:
                            continue
                        if PLACEHOLDER_RE.fullmatch(piece):
                            translated_pieces.append(piece)
                        else:
                            translated_pieces.append(argos_translate(piece, "en", "pt"))
                    translated = "".join(translated_pieces).strip()
                    result[source] = translated
                    cache[source] = translated
                index += len(batch)
                save_cache(cache_path, cache)
                continue

        for attempt in range(5):
            try:
                translated_joined = google_translate(joined)
                translated_parts = [part.strip() for part in re.split(rf"\s*{SEPARATOR}\s*", translated_joined)]
                if len(translated_parts) != len(batch):
                    raise ValueError(f"lote retornou {len(translated_parts)} partes, esperado {len(batch)}")
                restored = [restore(text, saved) for text, saved in zip(translated_parts, saved_batch)]
                for source, translated in zip(batch, restored):
                    result[source] = translated
                    cache[source] = translated
                index += len(batch)
                save_cache(cache_path, cache)
                if index % 120 < len(batch) or index == len(pending):
                    print(f"Traduzidos {index}/{len(pending)} valores novos", flush=True)
                error = None
                break
            except Exception as exc:  # rede ou separador alterado
                error = exc
                time.sleep(min(2 ** attempt, 12))
        if error is not None:
            if len(batch) > 1:
                # Cai para uma traducao individual na proxima volta.
                pending[index:index + len(batch)] = batch[:1] + batch[1:]
                protected, saved = protect(pending[index])
                translated = restore(google_translate(protected), saved)
                result[pending[index]] = translated
                cache[pending[index]] = translated
                index += 1
                save_cache(cache_path, cache)
            else:
                raise RuntimeError(f"falha ao traduzir {batch[0]!r}: {error}") from error
    return result


def append_missing(pt_dir: Path, missing: list[Entry], translations: dict[str, str]) -> None:
    by_file: dict[Path, list[Entry]] = defaultdict(list)
    for entry in missing:
        by_file[entry.relative_file].append(entry)

    for relative_file, entries in sorted(by_file.items(), key=lambda item: str(item[0]).lower()):
        target = pt_dir / relative_file
        target.parent.mkdir(parents=True, exist_ok=True)
        existing = read_text(target) if target.exists() else ""
        prefix = ""
        if existing and not existing.endswith("\n"):
            prefix = "\n"
        if existing:
            prefix += "\n# Chaves adicionadas da versao en-US 5.0.4\n"
        lines = [f"{entry.key} = {translations[entry.value]}" for entry in entries]
        target.write_text(existing + prefix + "\n".join(lines) + "\n", encoding="utf-8")


def should_translate_identical(key: str, value: str) -> bool:
    """Seleciona valores ainda em ingles, sem alterar nomes de personagens/codigos."""
    if not re.search(r"[A-Za-z]{3}", value):
        return False
    if key.endswith(".speaker") or key.startswith("npcRoles."):
        return False
    if re.fullmatch(r"name\.\d+", key):
        return False
    stripped = PLACEHOLDER_RE.sub("", value).strip(" -–—|:/(),.0123456789")
    if not stripped:
        return False
    if any(token in key.lower() for token in ("debug", "internal", "presetid")):
        return False
    return True


def replace_values(pt_dir: Path, replacements: dict[str, str]) -> int:
    changed = 0
    for path in sorted(pt_dir.rglob("*.lang")):
        lines = read_text(path).splitlines()
        output: list[str] = []
        file_changed = False
        for line in lines:
            match = LINE_RE.match(line)
            if match and match.group("key").strip() in replacements:
                key = match.group("key").strip()
                line = (
                    f"{match.group('indent')}{match.group('key')}{match.group('before')}="
                    f"{match.group('after')}{replacements[key]}"
                )
                changed += 1
                file_changed = True
            output.append(line)
        if file_changed:
            path.write_text("\n".join(output) + "\n", encoding="utf-8")
    return changed


def build_memory(en: dict[str, Entry], pt: dict[str, Entry]) -> dict[str, str]:
    candidates: dict[str, list[str]] = defaultdict(list)
    for key in en.keys() & pt.keys():
        source = en[key].value.strip()
        translated = pt[key].value.strip()
        if source and translated and source != translated:
            candidates[source].append(translated)
    memory: dict[str, str] = {}
    for source, translations in candidates.items():
        memory[source] = Counter(translations).most_common(1)[0][0]
    return memory


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).parent / "extracted" / "Server" / "Languages")
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--offline", action="store_true", help="usa o modelo Argos Translate instalado localmente")
    parser.add_argument("--translate-identical", action="store_true", help="traduz valores user-facing ainda identicos ao ingles")
    args = parser.parse_args()

    en_dir = args.root / "en-US"
    pt_dir = args.root / "pt-BR"
    en, en_duplicates = parse_folder(en_dir)
    pt, pt_duplicates = parse_folder(pt_dir)
    missing_keys = sorted(en.keys() - pt.keys())
    extra_keys = sorted(pt.keys() - en.keys())
    missing = [en[key] for key in missing_keys]
    placeholder_mismatches = [
        key
        for key in en.keys() & pt.keys()
        if sorted(PLACEHOLDER_RE.findall(en[key].value))
        != sorted(PLACEHOLDER_RE.findall(pt[key].value))
    ]

    print(f"en-US: {len(en)} chaves; pt-BR: {len(pt)} chaves")
    print(f"Ausentes em pt-BR: {len(missing)}; extras em pt-BR: {len(extra_keys)}")
    print(f"Duplicadas: en-US={len(en_duplicates)}; pt-BR={len(pt_duplicates)}")
    print(f"Placeholders divergentes: {len(placeholder_mismatches)}")
    if args.audit_only:
        if placeholder_mismatches:
            for key in placeholder_mismatches[:30]:
                print(f"PLACEHOLDER: {key}")
        return 0 if not missing and not placeholder_mismatches else 2

    if args.translate_identical:
        identical = {
            key: en[key].value
            for key in en.keys() & pt.keys()
            if en[key].value.strip() == pt[key].value.strip()
            and should_translate_identical(key, en[key].value)
        }
        values = list(dict.fromkeys(identical.values()))
        translations = translate_values(
            values,
            Path(__file__).parent / "translation-cache-en-pt.json",
            build_memory(en, pt),
            offline=args.offline,
        )
        replacements = {key: translations[value] for key, value in identical.items()}
        changed = replace_values(pt_dir, replacements)
        print(f"Valores identicos selecionados: {len(identical)}; linhas alteradas: {changed}")
        return 0

    if not missing:
        return 0

    memory = build_memory(en, pt)
    values = list(dict.fromkeys(entry.value for entry in missing))
    translations = translate_values(
        values,
        Path(__file__).parent / "translation-cache-en-pt.json",
        memory,
        offline=args.offline,
    )
    append_missing(pt_dir, missing, translations)

    pt_after, duplicates_after = parse_folder(pt_dir)
    remaining = sorted(en.keys() - pt_after.keys())
    print(f"Resultado: pt-BR={len(pt_after)}; ausentes={len(remaining)}; duplicadas={len(duplicates_after)}")
    return 0 if not remaining else 3


if __name__ == "__main__":
    sys.exit(main())
