#!/usr/bin/env python3
"""Localiza textos do calendário do Aetherhaven diretamente no constant pool Java.

Altera somente constantes UTF-8 usadas para exibição. Os nomes internos do enum
(SPRING, SUMMER, AUTUMN e WINTER) permanecem intactos para não afetar salvamentos,
comandos nem a lógica do calendário.
"""

from __future__ import annotations

import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "extracted"

REPLACEMENTS = {
    ROOT / "com/hexvane/aetherhaven/hud/AetherhavenCalendar$Season.class": {
        "Spring": "Primavera",
        "Summer": "Verão",
        "Autumn": "Outono",
        "Winter": "Inverno",
    },
    ROOT / "com/hexvane/aetherhaven/hud/AetherhavenCalendar.class": {
        "h:mm a": "HH:mm",
        "\x01, Year \x01": "\x01, Ano \x01",
    },
    ROOT / "com/hexvane/aetherhaven/hud/AetherhavenCalendar$CalendarDate.class": {
        "\x01 \x01, Year \x01": "\x01 \x01, Ano \x01",
    },
}


def patch_class(path: Path, replacements: dict[str, str]) -> list[tuple[str, str]]:
    data = path.read_bytes()
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError(f"Não é um arquivo .class válido: {path}")

    constant_pool_count = struct.unpack_from(">H", data, 8)[0]
    output = bytearray(data[:10])
    offset = 10
    index = 1
    changed: list[tuple[str, str]] = []

    while index < constant_pool_count:
        tag = data[offset]
        output.append(tag)
        offset += 1

        if tag == 1:  # CONSTANT_Utf8
            length = struct.unpack_from(">H", data, offset)[0]
            offset += 2
            raw = data[offset : offset + length]
            offset += length
            text = raw.decode("utf-8")
            replacement = replacements.get(text)
            if replacement is not None:
                encoded = replacement.encode("utf-8")
                output.extend(struct.pack(">H", len(encoded)))
                output.extend(encoded)
                changed.append((text, replacement))
            else:
                output.extend(struct.pack(">H", length))
                output.extend(raw)
        elif tag in {3, 4}:  # Integer, Float
            output.extend(data[offset : offset + 4])
            offset += 4
        elif tag in {5, 6}:  # Long, Double (ocupam duas entradas)
            output.extend(data[offset : offset + 8])
            offset += 8
            index += 1
        elif tag in {7, 8, 16, 19, 20}:  # Class, String, MethodType, Module, Package
            output.extend(data[offset : offset + 2])
            offset += 2
        elif tag in {9, 10, 11, 12, 17, 18}:  # refs, NameAndType, Dynamic
            output.extend(data[offset : offset + 4])
            offset += 4
        elif tag == 15:  # MethodHandle
            output.extend(data[offset : offset + 3])
            offset += 3
        else:
            raise ValueError(f"Tag desconhecida {tag} no constant pool de {path}")

        index += 1

    output.extend(data[offset:])

    missing = set(replacements) - {old for old, _ in changed}
    already_patched = {
        old
        for old, new in replacements.items()
        if new.encode("utf-8") in data and old.encode("utf-8") not in data
    }
    missing -= already_patched
    if missing:
        raise ValueError(f"Constantes esperadas não encontradas em {path.name}: {sorted(missing)!r}")

    if changed:
        path.write_bytes(output)
    return changed


def main() -> None:
    total = 0
    for class_file, replacements in REPLACEMENTS.items():
        changed = patch_class(class_file, replacements)
        for old, new in changed:
            print(f"{class_file.name}: {old!r} -> {new!r}")
        total += len(changed)
    print(f"Constantes alteradas: {total}")


if __name__ == "__main__":
    main()
