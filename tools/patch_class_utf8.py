#!/usr/bin/env python3
"""Replace exact UTF-8 constants in a Java class file without changing bytecode."""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path


def u2(data: bytes, offset: int) -> int:
    return struct.unpack_from(">H", data, offset)[0]


def patch_class(path: Path, replacements: dict[str, str]) -> int:
    data = path.read_bytes()
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError(f"Not a Java class: {path}")

    cp_count = u2(data, 8)
    out = bytearray(data[:10])
    pos = 10
    index = 1
    changed = 0

    while index < cp_count:
        tag = data[pos]
        out.append(tag)
        pos += 1

        if tag == 1:
            length = u2(data, pos)
            raw = data[pos + 2 : pos + 2 + length]
            value = raw.decode("utf-8")
            replacement = replacements.get(value)
            if replacement is None:
                out.extend(data[pos : pos + 2 + length])
            else:
                encoded = replacement.encode("utf-8")
                if len(encoded) > 65535:
                    raise ValueError(f"Replacement too long: {value!r}")
                out.extend(struct.pack(">H", len(encoded)))
                out.extend(encoded)
                changed += 1
            pos += 2 + length
        elif tag in (3, 4, 9, 10, 11, 12, 17, 18):
            out.extend(data[pos : pos + 4])
            pos += 4
        elif tag in (5, 6):
            out.extend(data[pos : pos + 8])
            pos += 8
            index += 1
        elif tag in (7, 8, 16, 19, 20):
            out.extend(data[pos : pos + 2])
            pos += 2
        elif tag == 15:
            out.extend(data[pos : pos + 3])
            pos += 3
        else:
            raise ValueError(f"Unknown constant-pool tag {tag} at index {index}")

        index += 1

    out.extend(data[pos:])
    path.write_bytes(out)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("class_file", type=Path)
    parser.add_argument("replacements_json", type=Path)
    args = parser.parse_args()

    replacements = json.loads(args.replacements_json.read_text(encoding="utf-8"))
    changed = patch_class(args.class_file, replacements)
    print(f"{args.class_file}: {changed} constant(s) replaced")


if __name__ == "__main__":
    main()
