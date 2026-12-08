# Design handover

This harness resolves the electrical design. Diagrams, plans, 3D and BIM models, and any CAD tool or MCP server belong
to an independent harness (`modeler3d-harness`), which receives one envelope of the communication contract.

```
python harness.py run ../00-projects/<project>/<language>/low-voltage
python harness.py handoff ../00-projects/<project>/<language>/low-voltage --profile <profile>
```

The result is `.lvharness/build/handoff/<profile>.json` inside the project. The requested names are listed in
`handoffs/<profile>.json`; asking for something nobody publishes is an error.

## Profiles
| Profile | Consumer | Outputs |
|---|---|---|
| `cad-bim` | drawing and 3D harnesses | supply, boards and circuits, transformer, feeders, voltage drop, short circuit at the origin, protection devices, earthing checks and raceway fill |

A project whose data is invented (`synthetic_data`) is never handed over.

## Limits
The file holds project data: it stays with the project and is never committed.
