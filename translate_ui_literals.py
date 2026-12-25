#!/usr/bin/env python3
"""Traduz textos visiveis gravados diretamente nos arquivos .ui do Aetherhaven."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from translate_missing_lang import translate_values


LITERAL_RE = re.compile(
    r'(?P<prefix>\b(?:Text|TooltipText)\s*:\s*")(?P<value>(?:\\.|[^"\\])*)(?P<suffix>")'
)

MANUAL = {
    "UI style": "Estilo da interface",
    "Use English for Aetherhaven": "Usar inglês no Aetherhaven",
    "Only changes this mod. Applies immediately and is saved for your character.":
        "Altera somente este mod. A mudança é aplicada imediatamente e salva para o seu personagem.",
    "Quest list on screen": "Lista de missões na tela",
    "Town": "Cidade",
    "Guide": "Guia",
    "Quests": "Missões",
    "Work priorities": "Prioridades de trabalho",
    "Bills": "Contas",
    "Outposts": "Postos avançados",
    "Settings": "Configurações",
    "TOWN CONSTRUCTION": "CONSTRUÇÃO DA CIDADE",
    "TOWN WAREHOUSE": "ARMAZÉM DA CIDADE",
    "WORKPLACE": "LOCAL DE TRABALHO",
    "WORKPLACES": "LOCAIS DE TRABALHO",
    "WORKPLACE TASKS": "TAREFAS DO LOCAL DE TRABALHO",
    "WORKPLACE STATION": "ESTAÇÃO DE TRABALHO",
    "WORKPLACE NAME": "NOME DO LOCAL DE TRABALHO",
    "NAME THIS WORKPLACE": "NOMEIE ESTE LOCAL DE TRABALHO",
    "CHOOSE A TOWNSFOLK": "ESCOLHA UM MORADOR",
    "CREATE A TOWNSFOLK": "CRIAR UM MORADOR",
    "TOWNSFOLK": "MORADOR",
    "FOOD WORKPLACE": "LOCAL DE TRABALHO DE ALIMENTOS",
    "LEATHERWORKER'S BACKPACK WORKSHOP": "OFICINA DE MOCHILAS DO COUREIRO",
}


def eligible(value: str) -> bool:
    if not re.search(r"[A-Za-z]{2}", value):
        return False
    if value.startswith("%") or value.startswith("$"):
        return False
    if re.fullmatch(r"[A-Z]{1,2}", value):
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).parent / "extracted" / "Common" / "UI" / "Custom" / "Aetherhaven",
    )
    args = parser.parse_args()

    occurrences: list[tuple[Path, str]] = []
    for path in sorted(args.root.rglob("*.ui")):
        text = path.read_text(encoding="utf-8-sig")
        for match in LITERAL_RE.finditer(text):
            value = match.group("value")
            if eligible(value):
                occurrences.append((path, value))

    values = list(dict.fromkeys(value for _, value in occurrences))
    print(f"Arquivos .ui: {len(set(path for path, _ in occurrences))}")
    print(f"Textos literais: {len(occurrences)}; valores unicos: {len(values)}")
    if args.audit_only:
        for value in values:
            print(value)
        return 0

    pending = [value for value in values if value not in MANUAL]
    translated = translate_values(
        pending,
        Path(__file__).parent / "translation-cache-en-pt.json",
        {},
        offline=True,
    )
    translated.update(MANUAL)

    changed = 0
    for path in sorted(set(path for path, _ in occurrences)):
        text = path.read_text(encoding="utf-8-sig")

        def repl(match: re.Match[str]) -> str:
            nonlocal changed
            value = match.group("value")
            if value not in translated or translated[value] == value:
                return match.group(0)
            changed += 1
            escaped = translated[value].replace("\\", "\\\\").replace('"', '\\"')
            return match.group("prefix") + escaped + match.group("suffix")

        updated = LITERAL_RE.sub(repl, text)
        if updated != text:
            path.write_text(updated, encoding="utf-8")

    print(f"Literais alterados: {changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
