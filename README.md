# u-hazel-marten-balanced-brackets

[![make.fun · u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/asterioneternal/u-hazel-marten-balanced-brackets/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc/asterioneternal/u-hazel-marten-balanced-brackets/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc)

For each line of the input file, `main.py` (Python 3.13, stdlib only) writes `true` or
`false` — whether that line's `()[]{}` brackets are balanced and properly nested — to the
output file, one lowercase word plus LF per line. Built for the make.fun bounty
[u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-balanced-b4e41ffc).

## How it works

- Reads `/input/<id>.in`, writes `/output/<id>.out` (overridable with `MAKEFUN_INPUT_DIR` /
  `MAKEFUN_OUTPUT_DIR` for local testing).
- Streams the file line by line; a line ends only at an LF (never `splitlines` — CR, NUL,
  U+0085, U+2028/U+2029 all stay inside their line).
- Deletes every byte but the six ASCII bracket bytes (`bytes.translate`), then walks an
  iterative stack: openers push their expected closer, a closer must match the stack top,
  and the stack must be empty at the line's end. No recursion, so 10,800-deep nests are safe.
- Runs in well under a second on the largest legal input (12 MB, 500k lines, 40k brackets
  per line) — measured 0.84 s worst case.

## Testing

```
MAKEFUN_KIT_EXAMPLES=<kit>/examples python3 scripts/test_runner.py
```

byte-compares the program's output against the kit's five public reference answers plus an
authored edge fixture (empty lines, U+2028/U+2029, NUL, 10800-deep nest, 40k-bracket lines,
trailing double LF).

`makefun check` (kit CLI, with transcripts): **16 passed, 0 failed**.
`makefun grade-local`: **100 of 100 points, 5/5 dev examples**, L1 regrade reproduced byte
for byte.

MIT licensed. Wallet claim: `.makefun/owner.json`.
