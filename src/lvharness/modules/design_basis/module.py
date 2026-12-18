"""Plugin facade of the design basis: it checks the data and publishes them for every study."""
from dataclasses import asdict
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.design_basis import parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class DesignBasisModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        """Nothing is calculated: the design basis only validates what the project declares."""
        return p

    def outputs(self, p, results):
        s = results.supply
        system = {key: value for key, value in asdict(s).items() if not key.startswith("short_circuit")}
        return [Output("supply.system", system, "-", "input"),
                Output("supply.short_circuit_ka", s.short_circuit_ka, "kA", "declared"),
                Output("supply.short_circuit_origin", s.short_circuit_origin, "-", "declared"),
                Output("design.conditions", asdict(results.conditions), "-", "input"),
                Output("design.criteria", asdict(results.criteria), "-", "input")]

    def blockers(self, p, results):
        if results.supply.short_circuit_assumed:
            return ["the short-circuit level at the origin is assumed: the supplier must declare it before issuing"]
        return []

    def markers(self, p, results):
        w = words()
        s, c, k, who = results.supply, results.conditions, results.criteria, results.identity
        return {
            "CLIENT": who.get("client", w["dash"]), "SITE": who.get("site", w["dash"]), "LOCALITY": who.get("locality", w["dash"]),
            "NOMINAL_VOLTAGE": compact(s.nominal_voltage_v), "PHASE_VOLTAGE": compact(s.phase_voltage_v),
            "FREQUENCY": compact(s.frequency_hz), "PHASES": str(s.phases), "EARTHING_SYSTEM": s.earthing_system,
            "SHORT_CIRCUIT": compact(s.short_circuit_ka) + (f" ({w['assumed']})" if s.short_circuit_assumed else ""), "SHORT_CIRCUIT_ORIGIN": s.short_circuit_origin,
            "AMBIENT_TEMP": compact(c.ambient_temp_c), "SOIL_TEMP": compact(c.soil_temp_c),
            "SOIL_RESISTIVITY": compact(c.soil_resistivity_km_w),
            "VD_SECTIONAL": compact(k.vd_sectional_pct), "VD_LIGHTING_SOCKETS": compact(k.vd_lighting_sockets_pct),
            "VD_MOTORS": compact(k.vd_motors_pct), "CONDUCTOR_MATERIAL": w["material"][k.conductor_material],
            "INSULATION": k.insulation, "MIN_SECTION_LIGHTING": compact(k.min_section_lighting_mm2),
            "MIN_SECTION_SOCKETS": compact(k.min_section_sockets_mm2),
            "MIN_SECTION_ANY": f"{compact(k.min_section_any_mm2)} mm²" if k.min_section_any_mm2 else w["no_min_any"], "RCD_SENSITIVITY": compact(k.rcd_sensitivity_ma),
            "RCD_BY_KIND": "; ".join(f"{w['kinds'].get(kind, kind)} {compact(r['sensitivity_ma'])} mA {w['type']} {r['type']}"
                                     for kind, r in (k.rcd_by_kind or {}).items()) or w["no_rcd_rules"],
            "BOARD_SPARE": compact(k.board_spare_pct), "RACEWAY_FILL": compact(k.raceway_fill_max_pct)}

    def serialize(self, p, results):
        return dict(identity=results.identity, supply=asdict(results.supply), conditions=asdict(results.conditions),
                    criteria=asdict(results.criteria))
