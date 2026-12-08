# EP-002 Loads and supply
Harness: `291-lv-module` · Priority: 1 · Status: open

## Goal
Know the demand of every board and size the supply that feeds it.

## Scope
- Loads by board with demand and diversity factors.
- Phase balance.
- Transformer or supply sizing from the demand.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] `load-schedule` module (source `load_balance`). `electrification` module added (degree, DPMS and simultaneity coefficients).
- [x] `transformer-sizing` module.
- [x] Branch-circuit layout (`receptacles`): module `socket-outlets` (count by use, load, circuits, mounting height); wall placement left to the drawing harness.

## Source in EPC-291
calculation/load_balance, calculation/transformer_sizing. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
