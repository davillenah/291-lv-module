# 291-lv-module

Low-voltage (up to 1 kV) electrical engineering harness. Self-contained calculation modules, project data kept apart, and a versioned contract to talk to the
harnesses of other disciplines.

## Quick start
No installation needed:
```
python harness.py modules
python harness.py run ../00-projects/<project>/<language>/low-voltage
python harness.py validate ../00-projects/<project>/<language>/low-voltage/build/exchange.json
python harness.py knowledge search "<terms>"
python -m unittest discover -s tests -t .
```
Requires Python 3.11+, numpy and matplotlib. `pip install -e .` also provides the `lvharness` command.

## Layout
| Path | Content |
|---|---|
| `src/lvharness/core` | Engine: registry, pipeline, parameters, templating |
| `src/lvharness/contracts` | Communication contract |
| `src/lvharness/modules` | One self-contained plugin per memo |
| `src/lvharness/shared` | Domain knowledge used by several modules |
| `src/lvharness/knowledge` | Research repository |
| `../00-projects/` | Data of each job, outside the harness; `build/` is generated |
| `knowledge/research.json` | Research already done |
| `.claude/agents/` | Engineering and platform agents |
| `tests/` | Unit, integration, golden and agent tests |
| `docs/` | Documentation |

## Documentation
[Architecture](docs/architecture.md) · [Coding standards](docs/coding-standards.md) · [Testing](docs/testing.md) ·
[Communication contract](docs/communication-contract.md) · [Agents](docs/agents.md) ·
[Adding a module](docs/adding-a-module.md) · [Project setup](docs/project-setup.md) · [Product requirements](docs/specs/PRD.md) ·
[Backlog](docs/agile/PRODUCT_BACKLOG.md) · [Decisions](docs/adr)

## Status
Phase E0: the engine is in place and there is no calculation module yet. The macro plan is
`docs/agile/PRODUCT_BACKLOG.md`; each epic has its PRD in `docs/specs/epics/`. Results will be preliminary until a
licensed professional reviews and signs them.

## Scope
Low-voltage (up to 1 kV) electrical engineering harness. See `docs/specs/PRD.md`. Other disciplines are independent harnesses; data crosses only through the
communication contract.

## What is not in this repository
Project inputs, images, published reports, golden reports built from private data, standards documents and
simulations are private (see `.gitignore`).
