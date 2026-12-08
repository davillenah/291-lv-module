# Product backlog

Macro backlog: one line per epic. Each epic has its PRD with the stories; the stories enter the sprint backlog only when
the epic is started. `CHG` is a change left open by an earlier modification. Priority: 1 highest. Status: open,
in progress, blocked, done. No project data here.

Scope: low-voltage (up to 1 kV) electrical engineering harness. One discipline is finished before the next starts.

## Epics
| ID | Epic | Goal | PRD | Priority | Status |
|---|---|---|---|---|---|
| EP-001 | Foundation | Engine ready and the shared facts of every low-voltage study in one design basis, fed by standards data. | `docs/specs/epics/EP-001-foundation.md` | 1 | in progress |
| EP-002 | Loads and supply | Know the demand of every board and size the supply that feeds it. | `docs/specs/epics/EP-002-loads-and-supply.md` | 1 | in progress |
| EP-003 | Conductors and voltage drop | Size every cable and prove it carries the current within the voltage-drop limits. | `docs/specs/epics/EP-003-conductors-and-voltage-drop.md` | 2 | in progress |
| EP-004 | Fault and protection | Prove that every device breaks the worst fault and that protection discriminates. | `docs/specs/epics/EP-004-fault-and-protection.md` | 2 | in progress |
| EP-005 | Deliverables | Issue the documents of the discipline in Spanish and English, rebuilt from templates on every run. | `docs/specs/epics/EP-005-deliverables.md` | 3 | open |
| EP-006 | Contracts and integration | Exchange data with the other harnesses only through the versioned communication contract. | `docs/specs/epics/EP-006-contracts-and-integration.md` | 2 | open |

## Open changes (`CHG`)
| ID | Change | Impact | Paths | Priority | Status |
|---|---|---|---|---|---|
| CHG-001 | Branch-circuit layout (`receptacles`): module `socket-outlets` added; wall placement belongs to the drawing harness | owner decision taken by the request to migrate everything | `docs/migration/EPC-291-ledger.json` | 3 | done |
| CHG-002 | Degrees of electrification, DPMS and simultaneity coefficients (module `electrification`) | EP-002 follow-up | `modules/electrification` | 2 | done |
| CHG-003 | Port special locations 701 and 722 (motor circuits, standby supply and reactive compensation and board thermal are done) | new modules; data already migrated | `modules/` | 3 | done |
| CHG-004 | THD conversions, combustible volume and the aluminium-then-copper search in `feeder-sizing` (third harmonics and route segments done) | EP-003 follow-up | `modules/feeder_sizing`, `shared/conductors.py` | 3 | open |
| CHG-005 | Generator contribution to the short circuit: module `generator-fault-level` (K_G, initial and sustained current); lambda curves and power-station units are not reproduced | EP-004 follow-up | `modules/generator_fault_level` | 3 | done |
| CHG-006 | Rule checks over the `rules-*` tables and the technical specification (summary, cable and equipment schedules, board incomers done; the memo of a board is the set of module reports) | EP-005 | `knowledge/standards`, `modules/` | 3 | open |
| CHG-007 | Single-line diagram export and handoff profile for `291-dwg-module` (profile `cad-bim` done; the diagram itself is in the drawing harness) | EP-006 | `contracts/`, `handoffs/` | 2 | done |
| CHG-008 | Restore the engine tests of handover, clause library and data sources when their features return | EP-001 | `tests/unit` | 3 | open |
