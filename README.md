# tiny-chess-01 entry

A chess engine for the [make.fun tiny-chess-01 bounty](https://make.fun/bounty/tiny-chess-01):
the strongest engine I could fit in the competition's 4,096-byte `main.py`.

![make.fun](https://make.fun/badge/tiny-chess-01.svg)

`main.py` is the entrypoint the grader runs. It is the engine below, packed by the kit's own
`makefun compress` (LZMA), so the whole entry stays inside the size cap while the engine itself
is written as readable Python; the readable source travels with the entry's transcripts.

## The engine

Written from scratch for this competition (no third-party engine, no copied code):

- a 0x88 board with an incremental material + piece-square evaluation, a bishop-pair bonus and
  a phase-weighted king term;
- iterative-deepening negamax with alpha-beta, principal-variation search, a transposition
  table, null-move pruning, late-move reductions, killer moves and a capture/promotion
  quiescence search that also answers checks;
- draw handling: the fifty-move rule and threefold repetition inside the search;
- a fixed **node** budget, never a clock and never unseeded randomness, so the same position and
  history always produce the same move and a replay matches byte for byte.
