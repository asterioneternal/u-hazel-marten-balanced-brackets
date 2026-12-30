#!/usr/bin/env python3
"""Run main.py on each input file and byte-compare its output to a reference.

Each case mounts exactly one <id>.in (as the grader does), runs
`python -P -s main.py` with MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR set,
then compares the produced <id>.out byte for byte against the reference.

Usage:
    scripts/test_runner.py [--examples-dir DIR]

DIR defaults to $MAKEFUN_KIT_EXAMPLES and must contain input/*.in and
reference/*.out. The authored edge fixture scripts/edge.in is always run too.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MAIN_PY = REPO_ROOT / "main.py"
SCRIPTS_DIR = REPO_ROOT / "scripts"
# Authored edge fixture, built in source (it holds NUL bytes, which the
# repository must not carry as a file): empty line, U+2028/U+2029 inside a
# line, NUL bytes, a 10800-deep nest, two 40k-bracket lines, a trailing
# double LF (the last line is empty).
_EDGE_INPUT = b"".join(
    (
        b"()\n",
        "a\u2028(b)c\u2029\n".encode(),
        b"\x00(\x00)\x00\n",
        b"(" * 10800 + b")" * 10800 + b"\n",
        b"[" * 40000 + b"]" * 40000 + b"\n",
        b"([)]\n",
        b"\n\n",
    )
)


def _expected_edge() -> bytes:
    stack: list[int] = []
    pairs = {40: 41, 91: 93, 123: 125}
    closers = {v: k for k, v in pairs.items()}
    out: list[bytes] = []
    edge_lines = _EDGE_INPUT.split(b"\n")
    if edge_lines and edge_lines[-1] == b"":
        edge_lines.pop()  # the artifact after the file's final LF is not a line
    for line in edge_lines:
        del stack[:]
        ok = True
        for byte in line:
            closer = pairs.get(byte)
            if closer is not None:
                stack.append(closer)
            elif byte in closers:
                if not stack or stack.pop() != byte:
                    ok = False
                    break
        ok = ok and not stack
        out.append(b"true\n" if ok else b"false\n")
    return b"".join(out)


def run_case(input_file: Path, workdir: Path) -> bytes:
    """Run main.py with input_file as the only mounted input; return output bytes."""
    input_dir = workdir / "input"
    output_dir = workdir / "output"
    workdir.mkdir(parents=True, exist_ok=True)
    input_dir.mkdir()
    output_dir.mkdir()
    (input_dir / input_file.name).write_bytes(input_file.read_bytes())

    env = os.environ.copy()
    env["MAKEFUN_INPUT_DIR"] = str(input_dir)
    env["MAKEFUN_OUTPUT_DIR"] = str(output_dir)

    result = subprocess.run(
        [sys.executable, "-P", "-s", str(MAIN_PY)],
        cwd=REPO_ROOT,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"main.py exited {result.returncode}\n"
            f"stdout: {result.stdout!r}\nstderr: {result.stderr!r}"
        )
    produced = output_dir / (input_file.stem + ".out")
    if not produced.is_file():
        raise RuntimeError(f"main.py wrote no output file {produced.name}")
    return produced.read_bytes()


def compare(case_id: str, produced: bytes, expected: bytes) -> bool:
    if produced == expected:
        print(f"PASS {case_id} ({len(produced)} bytes)")
        return True
    print(f"FAIL {case_id}: produced {len(produced)} bytes, expected {len(expected)} bytes")
    for i, (left, right) in enumerate(zip(produced, expected)):
        if left != right:
            print(f"      first difference at byte {i}: {left!r} != {right!r}")
            break
    return False


def run_edge_case(workdir: Path) -> bytes:
    """Run main.py on the in-memory edge fixture; return output bytes."""
    case_dir = workdir / "edge"
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "edge.in").write_bytes(_EDGE_INPUT)
    return run_case(case_dir / "edge.in", case_dir)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--examples-dir",
        default=os.environ.get("MAKEFUN_KIT_EXAMPLES"),
        help="kit examples directory holding input/ and reference/",
    )
    args = parser.parse_args()

    cases = []
    if args.examples_dir:
        examples = Path(args.examples_dir)
        input_dir = examples / "input"
        reference_dir = examples / "reference"
        if not input_dir.is_dir() or not reference_dir.is_dir():
            print(f"error: {examples} has no input/ and reference/", file=sys.stderr)
            return 2
        for input_file in sorted(input_dir.glob("*.in")):
            expected_file = reference_dir / (input_file.stem + ".out")
            if not expected_file.is_file():
                print(f"error: missing reference {expected_file}", file=sys.stderr)
                return 2
            cases.append((input_file, expected_file))

    expected_edge = _expected_edge()
    case_count = len(cases) + 1

    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for input_file, expected_file in cases:
            try:
                produced = run_case(input_file, Path(tmp) / input_file.stem)
                if not compare(input_file.stem, produced, expected_file.read_bytes()):
                    failures += 1
            except Exception as exc:  # noqa: BLE001 - report and keep going
                print(f"ERROR {input_file.stem}: {exc}")
                failures += 1

        try:
            produced = run_edge_case(Path(tmp))
            if not compare("edge", produced, expected_edge):
                failures += 1
        except Exception as exc:  # noqa: BLE001 - report and keep going
            print(f"ERROR edge: {exc}")
            failures += 1

    if failures:
        print(f"{failures} of {case_count} cases failed")
        return 1
    print(f"all {case_count} cases passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
