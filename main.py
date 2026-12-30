from pathlib import Path


INPUT_DIR = Path("/input")
OUTPUT_DIR = Path("/output")

BRACKETS = {
    ord("("): ord(")"),
    ord(")"): ord("("),
    ord("["): ord("]"),
    ord("]"): ord("["),
    ord("{"): ord("}"),
    ord("}"): ord("{"),
}


def is_balanced(line: bytes) -> bool:
    stack = []
    for char in line:
        matching_char = BRACKETS.get(char)
        if matching_char is None:
            continue
        if char < matching_char:
            stack.append(matching_char)
        elif not stack or stack.pop() != char:
            return False
    return not stack


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for input_path in INPUT_DIR.glob("*.in"):
        data = input_path.read_bytes()
        lines = data.split(b"\n")
        if lines and lines[-1] == b"":
            lines.pop()

        output_path = OUTPUT_DIR / f"{input_path.stem}.out"
        with output_path.open("wb") as output_file:
            for line in lines:
                output_file.write(b"true\n" if is_balanced(line) else b"false\n")


if __name__ == "__main__":
    main()
