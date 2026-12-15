"""Plugin facade of the socket outlets."""
import math
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.socket_outlets import domain, parameters

TABLE = "socket-outlets-by-use"
PLAN = "sockets_plan.png"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    rooms: tuple
    height: dict
    source: dict


class SocketOutletsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        rules = {r["use"]: r for r in norm.rows(TABLE, "uses")}
        heights = {r["section"]: r for r in norm.rows(TABLE, "mounting_height_m")}
        caps = {r["family"]: r["maximum"] for r in norm.rows(TABLE, "circuit_max_outlets")}
        power = norm.mapping(TABLE, "outlet_power_va")
        unknown = sorted({r.use for r in p.rooms} - set(rules))
        if unknown:
            raise ParameterError(f"socket-outlets: no rule for the use {', '.join(unknown)}; known uses: {', '.join(sorted(rules))}")
        rows = tuple(self._room(r, p, rules[r.use], heights, caps, power) for r in p.rooms)
        return Results(rows, heights, norm.source(TABLE))

    @staticmethod
    def _room(room, p, rule, heights, caps, power):
        rule = domain.effective_rule(rule, room.narrow, room.length_m * room.width_m)
        required = room.count or domain.required_outlets(rule, room.length_m, room.width_m)
        family = "TUE" if room.special_use else rule["family"]
        each = power["special" if family == "TUE" else "general"]
        wet = rule["wet"] if room.wet is None else room.wet
        limits = heights[p.section]
        checks = dict(height_ok=domain.height_complies(p.mounting_height_m, limits["minimum"], limits["maximum"]),
                      wet_ok=(p.mounting_height_m >= heights["wet_room"]["minimum"]) if wet else True)
        placed = []
        if p.placement:
            placed = domain.positions(room.length_m, room.width_m, required, p.mounting_height_m,
                                      p.placement.corner_clearance_m, room.openings, p.placement.opening_clearance_m,
                                      p.placement.tag_prefix)
        return dict(id=room.id, name=room.name, use=room.use, area_m2=room.length_m * room.width_m, basis="project" if room.count else rule["basis"],
                    required=required, family=family, load_va=required * each, circuits_min=math.ceil(required / caps[family]), wet=wet,
                    complies=all(checks.values()), length_m=room.length_m, width_m=room.width_m,
                    openings=[dict(wall=w, offset_m=o, width_m=d) for w, o, d in room.openings], positions=placed, **checks)

    def outputs(self, p, r):
        found = [Output("sockets.rooms", [dict(x) for x in r.rooms], "-", "calculated")]
        if p.placement:  # the drawing harness places the outlets of every room on its plan
            found.append(Output("sockets.positions", [dict(room=x["id"], length_m=x["length_m"], width_m=x["width_m"],
                                                           family=x["family"], openings=x["openings"], outlets=x["positions"]) for x in r.rooms],
                                "m", "calculated"))
        return found

    def markers(self, p, r):
        w = words()
        lines = [f"| {w['room']} | {w['use']} | {w['area']} | {w['basis']} | {w['outlets']} | {w['family']} | {w['load']} | {w['circuits']} | {w['verdict']} |",
                 "|---|---|---|---|---|---|---|---|---|"]
        for x in r.rooms:
            lines.append(f"| {x['name'] or x['id']} | {w['uses'].get(x['use'], x['use'])} | {compact(round(x['area_m2'], 1))} | {w['bases'][x['basis']]} | "
                         f"{x['required']} | {x['family']} | {compact(round(x['load_va']))} | {x['circuits_min']} | {w['complies'] if x['complies'] else w['fails']} |")
        h = r.height[p.section]
        span = f"≥ {compact(h['minimum'])} m" if h["maximum"] is None else f"{compact(h['minimum'])} – {compact(h['maximum'])} m"
        return {"OUTLET_TABLE": "\n".join(lines), "PLACEMENT": self._placement(p, r, w), "SECTION": p.section, "HEIGHT": compact(p.mounting_height_m), "HEIGHT_LIMITS": span,
                "TOTAL_OUTLETS": str(sum(x["required"] for x in r.rooms)), "TOTAL_LOAD": compact(round(sum(x["load_va"] for x in r.rooms) / 1000.0, 2)),
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    @staticmethod
    def _placement(p, r, w):
        """The method and the table of positions, or the sentence that the project only counts the outlets."""
        if not p.placement:
            return w["placement"]["none"]
        rows = [f"| {w['room']} | {w['placement']['tag']} | {w['placement']['wall']} | x (m) | y (m) | z (m) |",
                "|---|---|---|---|---|---|"]
        for x in r.rooms:
            for o in x["positions"]:
                tag = o["tag"] if o["free"] else f"{o['tag']} ({w['placement']['blocked']})"
                rows.append(f"| {x['name'] or x['id']} | {tag} | {w['placement']['walls'][o['wall']]} | "
                            f"{compact(round(o['x_m'], 2))} | {compact(round(o['y_m'], 2))} | {compact(o['z_m'])} |")
        method = w["placement"]["method"].format(corner=compact(p.placement.corner_clearance_m),
                                                 opening=compact(p.placement.opening_clearance_m))
        return f"{method}\n\n" + "\n".join(rows) + f"\n\n![](./assets/{PLAN}){{ width=90% }}\n\n" + \
            f"::: {{custom-style=\"caption\"}}\n{w['placement']['caption']}\n:::"

    def figures(self, p, r, directory):
        if not p.placement:
            return []
        from lvharness.modules.socket_outlets import figures
        return [figures.plan(r.rooms, words()["placement"], directory / PLAN)]

    def serialize(self, p, r):
        return dict(rooms=[dict(x) for x in r.rooms], norm=r.source)

    def blockers(self, p, r):
        found = [f"{x['id']}: mounting height does not comply" for x in r.rooms if not x["complies"]]
        return found + [f"{x['id']}: outlet {o['tag']} has no free point on its wall, clear of corners and openings"
                        for x in r.rooms for o in x["positions"] if not o["free"]]
