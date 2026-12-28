"""Compress resources/hyphenation/dictionary/hyph_*.dic to .dic.zlib.

The Rust crate embeds the .zlib blobs via include_bytes! and inflates them
at first use (miniz_oxide), so the built DLL/rlib carries the dictionaries
in compressed form. Run after adding or updating a dictionary:

    python tools/compress_dictionaries.py
"""

import sys
import zlib
from pathlib import Path

DICT_DIR = Path(__file__).resolve().parent.parent / "resources" / "hyphenation" / "dictionary"


def main() -> int:
    dics = sorted(DICT_DIR.glob("*__hyph_*.dic"))
    if not dics:
        print(f"no *__hyph_*.dic found in {DICT_DIR}", file=sys.stderr)
        return 1
    for dic in dics:
        raw = dic.read_bytes()
        blob = zlib.compress(raw, 9)
        # 解压回环校验，防止生成损坏的嵌入数据
        assert zlib.decompress(blob) == raw, f"roundtrip failed: {dic}"
        out = dic.with_suffix(dic.suffix + ".zlib")
        out.write_bytes(blob)
        print(f"{dic.name}: {len(raw)} -> {len(blob)} bytes ({out.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
