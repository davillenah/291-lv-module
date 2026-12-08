# Sprint log

## 2026-12-07
- Harness created from the skeleton of `291-lv-module` (EP-001).
- Epics and their PRDs written from the structure of EPC-291.
- EP-001: design basis, standards data (48 tables of AEA 90364 and the common practice series), example `commercial-building`.
- EP-002 to EP-004 modules: `load-schedule`, `transformer-sizing`, `feeder-sizing`, `voltage-drop`, `raceway-fill`, `short-circuit`,
  `protection-selectivity`, `earthing-arrangement`; examples for TN-S, TT and IT.
- Migration ledger of EPC-291 with the hash of every electrical file (`docs/migration/`); open items are `CHG-001` to `CHG-008`.
- Modules `standby-supply` and `motor-circuits` ported from `aea_backup` and `aea_motor`; `raceway-fill` built from the rule tables.
- Modules `reactive-compensation`, `board-thermal` and `electrification` ported; CHG-002 done.
- `feeder-sizing`: third harmonics (optional `third_harmonic_pct`): neutral current, harmonic factor and neutral not reduced.
- Module `transformer-fault-level` (impedance and K_T) ported from `short_circuit`.
- Module `fault-thermal` (exact kappa, peak and thermal equivalent) ported from `aea_icc_decay`.
- Handoff profile `cad-bim` with tests; ledger: rules, catalogue, pipeline, template generator and export classified (CHG-007 done).
- Module `project-summary` (one-page summary read from the other modules).
- Module `cable-list` (cable schedule with totals by section).
- Module `equipment-list` (transformer, boards and devices by type and rating).
- `feeder-sizing`: optional `route` of segments (kind, length, circuits, temperatures): the worst segment governs the ampacity.
- Module `special-locations` (701 bathrooms, 722 charging points); CHG-003 done.
- Module `socket-outlets` ported from `receptacles` (data in lv-practice); CHG-001 closed.
- Module `board-incomers`; the feeder sizing moved to `shared/feeder.py` and `shared/feeder_inputs.py` so two modules use it without importing each other.
- Module `generator-fault-level` (K_G, initial and sustained current); CHG-005 done.
- Engine tests restored for clauses, clause libraries, fingerprints, hidden folder and design feedback (CHG-008 done).
- Whole EPC-291 harness folder reviewed (ledger 1745 files); manufacturer catalogues, `fed_together` incomers and property tests brought in.
- Handoff cad-bim carries incomers, motors, standby, compensation, cables, equipment and fault levels; THD/D conversions and combustible volume added (CHG-004 done); ledger: 3 partial left.
