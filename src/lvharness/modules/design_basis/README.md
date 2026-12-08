# design-basis

Question: which supply, site conditions and criteria must the low-voltage design meet?
Calculates nothing: it validates what the project declares and publishes it for every other module.

## Inputs (`inputs/design-basis.json`)
| Section | Fields |
|---|---|
| `project` (optional) | `client`, `site`, `locality`: text, shown in the report; never published |
| `supply` | `nominal_voltage_v`, `phase_voltage_v`, `frequency_hz`, `phases` (1 or 3), `earthing_system` (`TT`, `TN-S`, `TN-C-S`, `TN-C`, `IT`), `short_circuit.level_ka` and `short_circuit.origin` |
| `conditions` | `ambient_temp_c`, `soil_temp_c`, `soil_resistivity_km_w` |
| `criteria` | `vd_sectional_pct`, `vd_lighting_sockets_pct`, `vd_motors_pct`, `conductor_material` (`copper`, `aluminium`), `insulation` (`XLPE`, `PVC`), `min_section_lighting_mm2`, `min_section_sockets_mm2`, `rcd_sensitivity_ma`, `board_spare_pct`, `raceway_fill_max_pct` |

Nothing has a default: a missing value is an error. The short-circuit level has no value without its origin.
Values are checked for type and physical range only; the limits a standard sets are checked by the studies that use
the data, from `knowledge/standards`.

## Publishes
`supply.system`, `supply.short_circuit_ka`, `supply.short_circuit_origin`, `design.conditions`, `design.criteria`.
