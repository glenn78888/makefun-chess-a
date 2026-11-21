# tiny-chess-01 entry

A chess engine for the [make.fun tiny-chess-01 bounty](https://make.fun/bounty/tiny-chess-01):
the strongest engine I could fit in the competition's 4,096-byte `main.py`.

![make.fun](https://make.fun/badge/tiny-chess-01.svg)

`main.py` is the entrypoint the grader runs: the engine below, packed by the kit's own
`makefun compress` (LZMA), so the whole entry stays inside the size cap while the engine
itself stays readable Python. The readable source travels with the entry's transcripts.

## The engine

Written from scratch for this competition (no third-party engine, no copied code):

- a 0x88 board with an incremental evaluation: material, piece-square tables, a bishop-pair
  bonus, a pawn-shield term for the king's safety, and a phase-weighted king term that brings
  the king out once the pawns are gone;
- iterative-deepening negamax with alpha-beta, principal-variation search, a transposition
  table, null-move pruning, late-move reductions, killer moves, aspiration windows and a
  capture/promotion quiescence search that also answers checks;
- draws handled inside the search: the fifty-move rule and threefold repetition;
- a fixed **node** budget, never a clock and never unseeded randomness, so the same position
  and history always produce the same move and a replay matches byte for byte.

## Checking it

The kit's own sealed environment and scorer run the engine against the house gauntlet; the
same rig drove the development (perft against the environment's own rules, a colour-flip
symmetry check on the evaluation, and a determinism check across processes).
