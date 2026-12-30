"""Balanced-brackets checker.

Reads the single /input/<id>.in file (or MAKEFUN_INPUT_DIR when set) and
writes /output/<id>.out (or MAKEFUN_OUTPUT_DIR). A line ends only at an LF,
so the input is split on b"\n" and every other byte, including CR, NUL and
the UTF-8 encodings of U+0085, U+2028 and U+2029, stays inside its line.
Only the six ASCII bracket bytes ( ) [ ] { } count; every other byte is
ignored, including a line's trailing LF.
"""

import os
from pathlib import Path

INPUT_DIR = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

# opener byte -> the closer byte that must come later to match it
PAIR = {40: 41, 91: 93, 123: 125}

# deletes every byte but the six ASCII bracket bytes, so is_balanced only
# ever walks over actual brackets and a Python recursion limit never matters
DELETE_OTHERS = bytes(byte for byte in range(256) if byte not in b"()[]{}")


def is_balanced(line: bytes) -> bool:
    """Whether the six ASCII bracket bytes in line are balanced and nested."""
    stack = []
    for byte in line.translate(None, DELETE_OTHERS):
        expected = PAIR.get(byte)
        if expected is not None:
            stack.append(expected)
        elif not stack or stack.pop() != byte:
            return False
    return not stack


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for input_path in INPUT_DIR.glob("*.in"):
        output_path = OUTPUT_DIR / (input_path.stem + ".out")
        with input_path.open("rb") as source, output_path.open("wb") as target:
            for line in source:
                target.write(b"true\n" if is_balanced(line) else b"false\n")


if __name__ == "__main__":
    main()
