# EP-003 Conductors and voltage drop
Harness: `291-lv-module` · Priority: 2 · Status: open

## Goal
Size every cable and prove it carries the current within the voltage-drop limits.

## Scope
- Design current, ampacity and derating.
- Voltage drop against the 1, 3 and 5 % limits (Al, then Cu).
- Raceway fill: trays, conduits and ducts.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] `feeder-sizing` module (sources `feeder_sizing`, `aea90364`): section by ampacity, minimum section and voltage drop. Third harmonics and routes of several segments done.
- [x] `voltage-drop` module: independent check and the section needed where it fails.
- [x] `raceway-fill` module: occupancy and minimum diameter (no source engine existed: built from the rule tables).

## Source in EPC-291
calculation/feeder_sizing, calculation/aea90364, calculation/voltage_drop. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
