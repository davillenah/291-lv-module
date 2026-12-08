"""Plugin facade of the special locations."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.special_locations import parameters
from lvharness.shared import backup

TABLE = "special-locations"
MULTI = "770-electrification-and-simultaneity"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    bathrooms: tuple
    points: tuple
    limits: dict
    sources: tuple


class SpecialLocationsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        zone, ev, multi = norm.mapping(TABLE, "zone_701"), norm.mapping(TABLE, "ev_charging"), norm.mapping(MULTI, "multi_socket_circuit")
        bathrooms = tuple(self._bathroom(b, zone) for b in p.bathrooms)
        points = tuple(self._point(c, ev, multi) for c in p.charging_points)
        return Results(bathrooms, points, dict(zone, **ev, **multi), (norm.source(TABLE), norm.source(MULTI)))

    @staticmethod
    def _bathroom(b, zone):
        induction = backup.induction_t(b.current_a, b.distance_m)
        return dict(id=b.id, induction_t=induction, limit_t=zone["max_induction_t"], zone_2_radius_m=backup.zone_2_radius_m(zone["zone_2_radius_m"], b.partition_width_m),
                    complies=induction <= zone["max_induction_t"])

    @staticmethod
    def _point(c, ev, multi):
        checks = backup.multi_socket_checks(c.sockets, c.circuit_a, c.outlet_max_a, multi["max_sockets"], multi["min_current_a"], multi["outlet_fraction"])
        checks.update(residual_ok=0 < c.residual_ma <= ev["rated_residual_current_ma"], dc_ok=0 < c.dc_detection_ma <= ev["dc_detection_ma"])
        return dict(id=c.id, sockets=c.sockets, **checks, complies=all(checks.values()))

    def outputs(self, p, r):
        return [Output("special.locations", dict(bathrooms=[dict(b) for b in r.bathrooms], charging_points=[dict(x) for x in r.points]), "-", "calculated")]

    def markers(self, p, r):
        w = words()
        ok = lambda flag: w["complies"] if flag else w["fails"]
        bath = [f"| {w['bathroom']} | B [µT] | {w['limit']} [µT] | {w['zone2']} [m] | {w['verdict']} |", "|---|---|---|---|---|"]
        bath += [f"| {b['id']} | {compact(round(b['induction_t'] * 1e6, 2))} | {compact(round(b['limit_t'] * 1e6, 2))} | {compact(b['zone_2_radius_m'])} | {ok(b['complies'])} |"
                 for b in r.bathrooms]
        ev = [f"| {w['point']} | {w['sockets']} | {w['sockets_ok']} | {w['half_ok']} | {w['minimum_ok']} | {w['residual_ok']} | {w['dc_ok']} |", "|---|---|---|---|---|---|---|"]
        ev += [f"| {x['id']} | {x['sockets']} | {ok(x['sockets_ok'])} | {ok(x['half_outlets_ok'])} | {ok(x['minimum_current_ok'])} | {ok(x['residual_ok'])} | {ok(x['dc_ok'])} |"
               for x in r.points]
        l = r.limits
        return {"BATHROOM_TABLE": "\n".join(bath) if r.bathrooms else w["none"], "CHARGING_TABLE": "\n".join(ev) if r.points else w["none"],
                "MAX_SOCKETS": compact(l["max_sockets"]), "MIN_CURRENT": compact(l["min_current_a"]), "RESIDUAL": compact(l["rated_residual_current_ma"]),
                "DC": compact(l["dc_detection_ma"]), "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        return dict(bathrooms=[dict(b) for b in r.bathrooms], charging_points=[dict(x) for x in r.points], limits=dict(r.limits), norm=list(r.sources))

    def blockers(self, p, r):
        return [f"{x['id']}: does not meet the special-location criteria" for x in [*r.bathrooms, *r.points] if not x["complies"]]
