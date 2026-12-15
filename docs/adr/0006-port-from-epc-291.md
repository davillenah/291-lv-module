# ADR 0006: modules are ported from EPC-291 once, then evolve here
**Decision.** The engines and norm data of `EPC-291` for this discipline are the starting point of the modules. Each is
copied once, split into `domain`, `parameters`, `presenter` and `record`, fed by `knowledge/standards` instead of
embedded tables, and given a manifest, templates in both languages and an example.
**Why.** The methods exist and were tested there; the structure of this harness is different (plugins, contract,
i18n, simulations), so a straight copy would not fit.
**Consequence.** Every ported module records its origin below. Nothing imports from `EPC-291`. PDFs, golden files and
project data are never copied. Norm values keep the status `pending review` until a person approves them.

## Origins
| Module | Source in EPC-291 (`harness/src/engines/` unless stated) | Ported |
|---|---|---|
| load-schedule | calculation/load_balance (current_and_loads, phase_balance) | done; electrification degrees pending (CHG-002) |
| transformer-sizing | calculation/transformer_sizing | done |
| feeder-sizing | calculation/feeder_sizing, calculation/aea90364 | done; third harmonics and routes done |
| voltage-drop | calculation/voltage_drop | done; unit-drop table and GDC methods are data only |
| raceway-fill | rules of the norm (no source engine) | done |
| short-circuit | calculation/short_circuit | done; decay pending (CHG-005) |
| protection-selectivity | calculation/selectivity | done |
| earthing-arrangement | calculation/grounding (installation checks only) | done; electrodes belong to `291-elp-module` |
| standby-supply | calculation/aea90364 (aea_backup) | done |
| motor-circuits | calculation/aea90364 (aea_motor) | done |
| reactive-compensation | calculation/aea90364 (aea_reactive) | done |
| board-thermal | calculation/aea90364 (aea_panel_thermal) | done |
| electrification | calculation/load_balance (aea_demand), aea90364 (simultaneity) | done as a check; no factor applied automatically |
| transformer-fault-level | calculation/short_circuit (impedancia_transformador, factor_kt) | done |
| fault-thermal | calculation/short_circuit (aea_icc_decay: kappa_exacto, factor_m) | done; generator decay pending (CHG-005) |
| special-locations | calculation/aea90364 (aea_special_locations) | done; IP degrees and charging mode are project decisions |
| socket-outlets | calculation/receptacles (pipeline, data/uses.json, layout.py) | done; positions on the walls since CHG-020 (published as `sockets.positions`), the plan drawing belongs to the drawing harness |
| norm data | config/normative/AR/electrical/aea90364 | done: `knowledge/standards/aea-90364`, `lv-practice` |
| common helpers | calculation/calc_common | done: `knowledge/norm.py`, `shared/` |

The hash and the destination of every source file are in `docs/migration/EPC-291-ledger.json`.

## Update: the whole `harness/` folder was reviewed

The ledger now lists every text file of the source `harness/` folder (1745 files). Brought in: the manufacturer catalogues
(`knowledge/catalogs`, facts only, all `unverified`), the incomers that feed a board together (`fed_together`) and the property tests
of the formulas (`tests/unit/test_properties.py`). The rest is not electrical-low-voltage: other harnesses (drawing, photovoltaic,
project management, lighting...) or the EPC platform itself (pipeline, CLI, permissions, discovery). The source file
`config/disciplines/electrical_lv_engine_inputs.json` holds unresolved merge markers and is not valid JSON.
