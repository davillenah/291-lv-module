# Setting up a project

## Start
`python harness.py new <directory> --from <existing project>` keeps the modules and the wording and empties every
design value. Without `--from` the skeleton comes from `schemas/inputs`, so the wording must be written too.
Either way `pending-data.md` lists what is missing. Wording copied from another project must be reviewed: it can
mention that project.

## Wording
Sentences that depend on the installation are `@@CLAUSE_<NAME>@@` markers filled from `output_text.clauses`.
The specification can compose them from its library. A clause written in the inputs replaces the composed one.
Library wording is a starting point and needs professional review.

## Choosing modules
`project.json` lists the modules to run. The design chain they read is required.

## System type
`project.json` declares `system_type`: `residential`, `commercial` (default) or `industrial`. It is the occupancy of
the installation: it separates the debates of the solution council and lets a module declare in its manifest the kinds
it applies to (`systems`); modules that do not apply are refused.

## Installation
`project.json` may describe the installation; every field is required when the section is present:

```json
"installation": {"supply": "utility", "phases": 3, "earthing": "tn-s", "voltage": "low", "country": "XX"}
```

Allowed values are in `core/installation.py` (`supply`: `utility`, `utility-standby`, `generator`; `phases`: 1 or 3;
`earthing`: `tt`, `tn-s`, `tn-c-s`, `it`; `voltage`: `low`). A module without a method for them is not calculated and
is listed as an open matter.

## Simulations
`python harness.py simulate <project> [--offline]` runs the whole pipeline in both languages and writes the next
`sim-NNN/` folder of the single folder `simulations/` (override: the `LVHARNESS_SIMULATIONS` variable). The number is
global: it does not depend on the project. The folder holds `es/` (`LEEME.md`) and `en/` (`README.md`), each with one
folder per memo and a summary with the state, the open matters and every numeric result that changed since the previous
simulation of the project, in its own language. Inputs, records, the build of each language, the council and
`rounds.json` are in its hidden `.lvharness/` folder.
`python harness.py simulate <project> --revise NNN [--reason "..."]` runs the pipeline again inside that folder:
it replaces only the memo folders and summaries it published, rebuilds the hidden build, keeps `.lvharness/council/`
(brief regenerated) and the number, and appends a round to `.lvharness/rounds.json`. Both commands build in a staging
folder, so a failed run leaves nothing half done. Simulations are never versioned. `run` remains the development
command and publishes where `project.json` says.

The solution council is one of its stages: each simulation writes `.lvharness/council/brief.md` and stays a draft
until the user accepts its proposal, which must add a demand to those in force, recorded with
`python harness.py council <project> propose <file>` and `decide accepted|rejected`.

## Issue state
`python harness.py status <project>` shows `draft` while any module reports an open matter, with the list.
