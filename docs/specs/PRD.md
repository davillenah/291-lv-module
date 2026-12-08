# Product requirements

## Purpose
Low-voltage (up to 1 kV) electrical engineering harness: produce low-voltage engineering calculation reports and data from validated project inputs, with traceable results.

## Users
A designer who owns the project data, and the licensed professional who reviews and signs.

## In scope
- Load schedule, demand and diversity, phase balance.
- Transformer and supply sizing.
- Feeders and branch circuits: ampacity, derating, voltage drop, raceway fill.
- Short circuit, protection and selectivity.
- Earthing arrangement of the installation (TT, TN, IT).
- Reports in Spanish or English, rebuilt from templates on every run, and numbered simulations with fictitious data.

## Out of scope
- Medium voltage (`291-mv-module`).
- Lighting design (`291-ltg-module`).
- Earthing grids and lightning protection (`291-elp-module`).
- Drawings (`291-dwg-module`) and 3D models (`modeler3d-harness`).
- Approval of engineering.

## Requirements
1. A change in an earlier module propagates through the whole pipeline.
2. Templates hold no project data and are never written by code.
3. Offline runs are reproducible.
4. Nothing private is published to the repository.
5. No norm value is hard-coded: it is read from `knowledge/standards` and stays `pending review` until a person approves it.

## Epics
| ID | Epic | PRD |
|---|---|---|
| EP-001 | Foundation | `docs/specs/epics/EP-001-foundation.md` |
| EP-002 | Loads and supply | `docs/specs/epics/EP-002-loads-and-supply.md` |
| EP-003 | Conductors and voltage drop | `docs/specs/epics/EP-003-conductors-and-voltage-drop.md` |
| EP-004 | Fault and protection | `docs/specs/epics/EP-004-fault-and-protection.md` |
| EP-005 | Deliverables | `docs/specs/epics/EP-005-deliverables.md` |
| EP-006 | Contracts and integration | `docs/specs/epics/EP-006-contracts-and-integration.md` |
