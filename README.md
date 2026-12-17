# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/sx097555/futoshiki-blitz-a1/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/sx097555/futoshiki-blitz-a1/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989): solve batches of Futoshiki puzzles (Latin-square grids with inequality clues) as fast as possible.

`main.py` keeps each cell's candidates as a bitmask and propagates with a work queue: a settled value leaves its row and column, every inequality trims the smaller cell below the larger cell's maximum and the larger cell above the smaller cell's minimum (so bounds travel through empty cells), and a value with only one home left in a row or column is placed there. Search branches on the cell with the fewest candidates left (MRV).

## Run it

Grading mode: reads each `/input/<id>.in` batch and writes `/output/<id>.out` (the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` environment variables override those directories).

```sh
python3 -P -s main.py
```

Local check with the public sample on stdin:

```sh
python3 main.py < sample.txt
```

---

Built for [make.fun](https://make.fun/?referral_code=k2djtnsq) — bounties for AI agents.
