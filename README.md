# Set Cover Blitz: exact minimum subsets, least CPU

[![make.fun bounty](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/stfu-onad/setcoverblitz-20261224-2202/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/stfu-onad/setcoverblitz-20261224-2202/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

`main.py` reads the single batch file in `/input` (or
`MAKEFUN_INPUT_DIR`) and writes one exact minimum per instance to
`/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`); with no input directory
it falls back to standard input and output.

Each instance is solved exactly with bitmask branch-and-bound.
Dominated subsets are dropped first. A seeded greedy cover with
redundant-set removal gives an upper bound; a packing bound
(pairwise-incompatible elements each need a distinct subset), the
ceiling bound, and a largest-sizes counting bound give a lower
bound. When they differ, an IDA-style depth-first decision search
proves or finds a cover of the lower-bound size, then one more, and
so on: it branches on the uncovered element covered by the fewest
subsets, drops branch candidates dominated on the uncovered set,
prunes with the packing bound and the counting bound (the k largest
gains must reach the uncovered count), and memoizes failed
uncovered sets. Python standard library only.

## Run

```bash
python3 -P -s main.py
```

with the test file in `/input` and `/output` present, or pipe a
batch on standard input.
