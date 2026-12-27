#!/usr/bin/env python3
"""Substitui a fala de presente codificada diretamente nas classes Diamond UI."""

from __future__ import annotations

import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
OVERLAY = ROOT / "overlay"
CLASSES = (
    "com/hexvane/aetherhaven/diamondui/DialogueAnim.class",
    "com/hexvane/aetherhaven/diamondui/DialogueStyle.class",
)

# As duas sequências têm exatamente 19 bytes em UTF-8. Isso permite trocar a
# constante sem alterar os índices ou o comprimento estrutural do classfile.
SOURCE = "Oh, is that for me?".encode("utf-8")
TARGET = "Então é para mim?".encode("utf-8")


def main() -> None:
    if len(SOURCE) != len(TARGET):
        raise RuntimeError("A substituição precisa preservar o tamanho em UTF-8")

    total = 0
    with zipfile.ZipFile(SOURCE_JAR) as archive:
        for entry in CLASSES:
            data = archive.read(entry)
            count = data.count(SOURCE)
            if count != 1:
                raise RuntimeError(f"Esperava uma ocorrência em {entry}; encontrei {count}")
            patched = data.replace(SOURCE, TARGET)
            destination = OVERLAY / entry
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(patched)
            total += count
            print(f"OK: {entry}")

    print(f"Ocorrências corrigidas: {total}")


if __name__ == "__main__":
    main()
