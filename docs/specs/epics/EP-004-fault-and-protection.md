# EP-004 Fault and protection
Harness: `291-lv-module` · Priority: 2 · Status: open

## Goal
Prove that every device breaks the worst fault and that protection discriminates.

## Scope
- Short-circuit levels, breaking capacity and thermal withstand.
- Selectivity and back-up between devices.
- Earthing arrangement checks: protective conductor, loop impedance, residual current devices.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] `short-circuit` module: maximum and minimum three-phase currents. `transformer-fault-level` module added (impedance and K_T). `fault-thermal` module added (exact peak factor, thermal equivalent). `generator-fault-level` module added.
- [x] `protection-selectivity` module.
- [x] `earthing-arrangement` module: TN, TT and IT, with an example of each.

## Source in EPC-291
calculation/short_circuit, calculation/selectivity, calculation/grounding. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
