# Sprint log

Entries up to 2026-12-17. Every later entry is its own file in `sprint-log/`; `python tools/sprint_log.py` prints the whole log.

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

## 2026-12-08: ownership, steps 1 and 2
Three commands let whoever coordinates avoid touching this harness's files: `import` (lists an envelope under this project's
own imports), `questionnaire apply --answers` (saves the given answers as this project's own, then applies them) and `show`
(project, questions, answers, requests, read-only JSON). Existing commands and outputs are unchanged.

## 2026-12-08: H-04, one place for the project paths
`Project` now builds every path used to read `project.json`, the inputs, their translations and the provenance and assets of a
project: new `document_file`, `read_document`, `inputs_file`, `translation_files` and `copy_inputs`. The sites that built those
paths by themselves now call them. Nothing else changed: same layout, same files, same output. `tests/unit/test_project_facade.py`
lists every line outside `core/project.py` that still builds such a path, with the reason it is not a read of project data.

## 2026-12-08: the data of a project is written only through Project
The design loop, the questionnaire and scaffold no longer write project data themselves: `Project` has `write_document`, `write_inputs`, `write_translation`, `write_pending`, `record_decision`, `write_questionnaire` and `write_questionnaire_text`. The layout stays the one of this harness (project file and inputs in view); `Project` also answers `translation_file`, `pending_file` and `questionnaire_directory`. Same layout, files and output. `tests/unit/test_project_writes_audit.py` lists every file that still writes, with the matrix row it belongs to; `test_project_writers.py` fixes the writers.

## 2026-12-08: permanent tests for the writes and the simulation snapshot
Two test files: `test_data_flows.py` runs the design loop (`pending`, `apply`, the history of decisions) and the creation of a project (`create`, `from_project`) on real projects, and `test_simulation_snapshot.py` runs a whole `simulate` on a project with no modules and checks the copy of the inputs and of the project file. Before them, line coverage showed that no executed test reached those lines in most harnesses. Tests only; no source changed.

## 2026-12-08: functional audit, command parity
`handoff --allow-synthetic` and `missing` added to the CLI like pv and modeler3d (CHG-009). 3 new tests; suite 448 OK.

## 2026-12-08: functional audit, second pass
One message for a folder that is no project (CHG-011) and smoke tests of the commands that had none.

## 2026-12-08: functional audit, third pass
Smoke tests of simulate, new, import, schemas, council and migrate; three defects fixed; the behaviour of `schemas` is registered as open.

## 2026-12-08: functional audit, third pass
Smoke tests of simulate, new, import, schemas, council and migrate; three defects fixed; the behaviour of `schemas` is registered as open.

## 2026-12-08: functional audit, fourth pass
One message for a project that was never run; `show`, `questionnaire`, `handoff`, `export` and `migrate` exercised through the command line.

## 2026-12-08: functional audit, fifth pass
Five defects of the CLI fixed (library, knowledge import, council count) with tests; `library` speed registered as open.

## 2026-12-08: functional audit, sixth pass
Sweep with damaged files over every command; all tracebacks and internal messages found are fixed and covered by `test_cli_errors.py`. `cli.py` coverage of modeler3d and lv went from 58 % to 97 and 98 %.

## 2026-12-14: socket outlets placed on the walls (CHG-020)
Port of the outlet placement of EPC-291: positions along the walls, clear of corners and of declared doors and windows, table and plan figure in BT-MC-17, and `sockets.positions` published for the drawing harness. The commercial example places its outlets.
