#!/usr/bin/env python3
"""Gera a localização pt-BR completa do Jornal da Cidade.

Extrai as páginas já traduzidas do JAR, completa as páginas ausentes a partir
de en-US e sincroniza os metadados/subtópicos das páginas existentes.
"""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

from translate_missing_lang import translate_values


EN_PREFIX = "Server/Aetherhaven/GuideTopics/en-US/"
PT_PREFIX = "Server/Aetherhaven/GuideTopics/pt-BR/"

GLOSSARY = {
    "Town Journal": "Jornal da Cidade",
    "Townsfolk": "Moradores",
    "townsfolk": "moradores",
    "Villagers": "Aldeões",
    "villagers": "aldeões",
    "Villager": "Aldeão",
    "villager": "aldeão",
    "Workplaces": "Locais de trabalho",
    "workplaces": "locais de trabalho",
    "Workplace": "Local de trabalho",
    "workplace": "local de trabalho",
    "Innkeeper": "Estalajadeiro",
    "innkeeper": "estalajadeiro",
    "Inn": "Estalagem",
    "Elder": "Ancião",
    "Town Level": "Nível da cidade",
    "Town Rank": "Patente da cidade",
    "Town Records Shelf": "Estante de Registros da Cidade",
    "Town Charter": "Carta da Cidade",
    "Guild Hall": "Sede da Guilda",
    "Warehouse": "Armazém",
    "Mastery": "Maestria",
}

FRONT_VALUE_RE = re.compile(r"^(name|description):\s*(.*)$")
MARKDOWN_PREFIX_RE = re.compile(
    r"^(?P<prefix>\s*(?:#{1,6}\s+|[-*+]\s+|\d+\.\s+|>\s*)?)(?P<text>.*)$"
)
CODE_RE = re.compile(r"(```.*?```|`[^`]+`|https?://\S+|\]\([^)]*\))", re.DOTALL)
ENGLISH_WORD_RE = re.compile(
    r"\b(?:the|your|you|and|with|from|for|this|that|these|each|open|start|"
    r"town|building|villager|workplace|quest|available|guide|page|pages|"
    r"requires|become|use|into|their|where|when|what|how|can|will|has|have)\b",
    re.IGNORECASE,
)


def decode(data: bytes) -> str:
    return data.decode("utf-8-sig").replace("\r\n", "\n")


def protect_terms(text: str) -> tuple[str, list[str]]:
    targets: list[str] = []

    def code_repl(match: re.Match[str]) -> str:
        targets.append(match.group(0))
        return f"ZXQGUIDE{len(targets) - 1:04d}QXZ"

    text = CODE_RE.sub(code_repl, text)
    for source, target in sorted(GLOSSARY.items(), key=lambda item: -len(item[0])):
        pattern = re.compile(rf"\b{re.escape(source)}\b")

        def glossary_repl(_match: re.Match[str], replacement: str = target) -> str:
            targets.append(replacement)
            return f"ZXQGUIDE{len(targets) - 1:04d}QXZ"

        text = pattern.sub(glossary_repl, text)
    return text, targets


def restore_terms(text: str, targets: list[str]) -> str:
    for index, target in enumerate(targets):
        token = f"ZXQGUIDE{index:04d}QXZ"
        text = text.replace(token, target)
    return text


def is_translatable(line: str, in_front_matter: bool) -> tuple[str, str, str] | None:
    if not line.strip():
        return None
    if in_front_matter:
        match = FRONT_VALUE_RE.match(line)
        if not match:
            return None
        raw = match.group(2).strip()
        quote = '"' if raw.startswith('"') and raw.endswith('"') else ""
        value = raw[1:-1] if quote else raw
        return f"{match.group(1)}: ", value, quote
    stripped = line.strip()
    if stripped.startswith("![") or re.fullmatch(r"\|?[\s|:-]+\|?", stripped):
        return None
    match = MARKDOWN_PREFIX_RE.match(line)
    assert match
    if not re.search(r"[A-Za-z]", match.group("text")):
        return None
    return match.group("prefix"), match.group("text"), ""


def translate_document(text: str, translations: dict[str, str], protected: dict[str, list[str]]) -> str:
    lines = text.splitlines()
    output: list[str] = []
    in_front = False
    delimiter_count = 0
    for line in lines:
        if line.strip() == "---":
            delimiter_count += 1
            in_front = delimiter_count == 1
            output.append(line)
            continue
        parts = is_translatable(line, in_front)
        if parts is None:
            output.append(line)
            continue
        prefix, source, quote = parts
        prepared, _ = protect_terms(source)
        translated = restore_terms(translations[prepared], protected[prepared])
        output.append(f"{prefix}{quote}{translated}{quote}")
    return "\n".join(output).rstrip() + "\n"


def collect_sources(text: str, values: list[str], protected: dict[str, list[str]]) -> None:
    in_front = False
    delimiter_count = 0
    for line in text.splitlines():
        if line.strip() == "---":
            delimiter_count += 1
            in_front = delimiter_count == 1
            continue
        parts = is_translatable(line, in_front)
        if parts is None:
            continue
        prepared, targets = protect_terms(parts[1])
        protected.setdefault(prepared, targets)
        values.append(prepared)


def looks_english(line: str) -> bool:
    """Reconhece linhas inteiras que ficaram em inglês nas páginas pt-BR antigas."""
    plain = re.sub(r"[`*_#|>\[\]()]", " ", line)
    return len(ENGLISH_WORD_RE.findall(plain)) >= 2


def collect_residual_sources(text: str, values: list[str], protected: dict[str, list[str]]) -> None:
    in_front = False
    delimiter_count = 0
    for line in text.splitlines():
        if line.strip() == "---":
            delimiter_count += 1
            in_front = delimiter_count == 1
            continue
        parts = is_translatable(line, in_front)
        if parts is None or not looks_english(parts[1]):
            continue
        prepared, targets = protect_terms(parts[1])
        protected.setdefault(prepared, targets)
        values.append(prepared)


def translate_residual_lines(
    text: str, translations: dict[str, str], protected: dict[str, list[str]]
) -> str:
    lines = text.splitlines()
    output: list[str] = []
    in_front = False
    delimiter_count = 0
    for line in lines:
        if line.strip() == "---":
            delimiter_count += 1
            in_front = delimiter_count == 1
            output.append(line)
            continue
        parts = is_translatable(line, in_front)
        if parts is None or not looks_english(parts[1]):
            output.append(line)
            continue
        prefix, source, quote = parts
        prepared, _ = protect_terms(source)
        translated = restore_terms(translations[prepared], protected[prepared])
        output.append(f"{prefix}{quote}{translated}{quote}")
    return "\n".join(output).rstrip() + "\n"


def synchronize_front_matter(english: str, portuguese: str) -> str:
    """Mantém o texto pt-BR, mas usa a lista atual de subtópicos do en-US."""
    if "sub-topics:" not in english:
        return portuguese
    en_match = re.search(r"(?ms)^sub-topics:\n(?:  - .+\n)+", english)
    if not en_match:
        return portuguese
    pt_match = re.search(r"(?ms)^sub-topics:\n(?:  - .+\n)+", portuguese)
    if pt_match:
        return portuguese[: pt_match.start()] + en_match.group(0) + portuguese[pt_match.end() :]
    end = portuguese.find("\n---", 4)
    return portuguese[:end] + "\n" + en_match.group(0).rstrip() + portuguese[end:]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=Path("guide-translation-cache-en-pt.json"))
    args = parser.parse_args()

    with zipfile.ZipFile(args.jar) as archive:
        english = {
            name.removeprefix(EN_PREFIX): decode(archive.read(name))
            for name in archive.namelist()
            if name.startswith(EN_PREFIX) and name.endswith(".md")
        }
        portuguese = {
            name.removeprefix(PT_PREFIX): decode(archive.read(name))
            for name in archive.namelist()
            if name.startswith(PT_PREFIX) and name.endswith(".md")
        }

    missing = sorted(set(english) - set(portuguese))
    values: list[str] = []
    protected: dict[str, list[str]] = {}
    for name in missing:
        collect_sources(english[name], values, protected)
    for name in sorted(set(english) & set(portuguese)):
        synchronized = synchronize_front_matter(english[name], portuguese[name])
        collect_residual_sources(synchronized, values, protected)
    unique_values = list(dict.fromkeys(values))
    translations = translate_values(unique_values, args.cache, memory={})

    args.output.mkdir(parents=True, exist_ok=True)
    for name, en_text in english.items():
        if name in portuguese:
            result = synchronize_front_matter(en_text, portuguese[name])
            result = translate_residual_lines(result, translations, protected)
        else:
            result = translate_document(en_text, translations, protected)
        (args.output / name).write_text(result, encoding="utf-8", newline="\n")

    print(f"Páginas en-US: {len(english)}")
    print(f"Páginas pt-BR preservadas/sincronizadas: {len(portuguese)}")
    print(f"Páginas pt-BR criadas: {len(missing)}")
    print(f"Total gerado: {len(list(args.output.glob('*.md')))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
