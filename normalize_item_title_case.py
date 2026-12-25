#!/usr/bin/env python3
"""Padroniza nomes de itens pt-BR conforme o Title Case usado pelo Hytale."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


ENTRY_RE = re.compile(r"^(?P<prefix>\s*)(?P<key>[^#!\s][^=]*?)(?P<spacing>\s*=\s*)(?P<value>.*)$")
TOKEN_RE = re.compile(r"\{[^{}]+\}|[\wÀ-ÖØ-öø-ÿ]+", re.UNICODE)
LOWERCASE_CONNECTORS = {
    "a", "as", "o", "os", "de", "da", "das", "do", "dos", "e", "em",
    "para", "por", "com", "sem", "um", "uma", "no", "na", "nos", "nas",
    "ao", "aos", "à", "às",
}


def title_case_name(value: str) -> str:
    word_index = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal word_index
        token = match.group(0)
        if token.startswith("{"):
            return token
        if not any(character.isalpha() for character in token):
            return token

        lowercase = token.casefold()
        if word_index > 0 and lowercase in LOWERCASE_CONNECTORS:
            replacement = lowercase
        elif token[0].islower():
            replacement = token[0].upper() + token[1:]
        else:
            replacement = token
        word_index += 1
        return replacement

    return TOKEN_RE.sub(replace, value)


def normalize_file(path: Path, audit_only: bool) -> list[tuple[str, str, str]]:
    original = path.read_text(encoding="utf-8-sig")
    lines = original.splitlines(keepends=True)
    changes: list[tuple[str, str, str]] = []
    output: list[str] = []

    for line in lines:
        ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
        content = line[:-len(ending)] if ending else line
        match = ENTRY_RE.match(content)
        if not match:
            output.append(line)
            continue

        key = match.group("key").strip()
        value = match.group("value")
        is_item_name = (
            (key.startswith("items.") or key.startswith("item."))
            and key.endswith(".name")
        )
        replacement = title_case_name(value) if is_item_name else value
        if replacement != value:
            changes.append((key, value, replacement))
            content = (
                match.group("prefix")
                + match.group("key")
                + match.group("spacing")
                + replacement
            )
        output.append(content + ending)

    if changes and not audit_only:
        path.write_text("".join(output), encoding="utf-8", newline="")
    return changes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).parent / "extracted" / "Server" / "Languages" / "pt-BR",
    )
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()

    total = 0
    for path in sorted(args.root.rglob("*.lang")):
        changes = normalize_file(path, args.audit_only)
        for key, old, new in changes:
            print(f"{path.name}: {key}: {old!r} -> {new!r}")
        total += len(changes)
    print(f"Nomes de itens a padronizar: {total}")
    return 1 if args.audit_only and total else 0


if __name__ == "__main__":
    raise SystemExit(main())
