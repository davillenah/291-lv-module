"""Plugin facade of the equipment schedule."""
import math
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.equipment_list import parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    transformer: dict
    boards: tuple
    groups: tuple
    spare_pct: float


class EquipmentListModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        groups = {}
        for d in requirements["protection.devices"]:
            key = (d["type"], d["curve"], d["in_a"], d["icu_ka"], d["rcd_ma"], d.get("rcd_type", ""))
            groups[key] = groups.get(key, 0) + 1
        rows = tuple(dict(type=k[0], curve=k[1], in_a=k[2], icu_ka=k[3], rcd_ma=k[4], rcd_type=k[5], count=n, spare=math.ceil(n * p.spare_pct / 100.0))
                     for k, n in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][1])))
        boards = tuple(dict(id=b["id"], name=b["name"], current_a=b["current_a"], required_kva=b["required_kva"]) for b in requirements["loads.boards"])
        return Results(dict(requirements["transformer.rating"]), boards, rows, p.spare_pct)

    def outputs(self, p, r):
        return [Output("equipment.schedule", dict(transformer=r.transformer, boards=[dict(b) for b in r.boards], devices=[dict(g) for g in r.groups]),
                       "-", "calculated")]

    def markers(self, p, r):
        w = words()
        boards = [f"| {w['board']} | {w['name']} | {w['current']} | {w['required']} |", "|---|---|---|---|"]
        boards += [f"| {b['id']} | {b['name']} | {compact(round(b['current_a'], 1))} | {compact(round(b['required_kva'], 1))} |" for b in r.boards]
        devices = [f"| {w['type']} | {w['curve']} | In [A] | Icu [kA] | {w['rcd']} | {w['quantity']} | {w['spare']} |", "|---|---|---|---|---|---|---|"]
        devices += [f"| {w['types'][g['type']]} | {g['curve']} | {compact(g['in_a'])} | {compact(g['icu_ka'])} | "
                    f"{(compact(g['rcd_ma']) + (' ' + g['rcd_type'] if g['rcd_type'] else '')) if g['rcd_ma'] else w['dash']} | {g['count']} | {g['spare']} |" for g in r.groups]
        t = r.transformer
        return {"TRANSFORMER": f"{compact(t['rating_kva'])} kVA, {compact(round(t['rated_current_a'], 1))} A", "BOARD_TABLE": "\n".join(boards),
                "DEVICE_TABLE": "\n".join(devices), "SPARE": compact(r.spare_pct), "DEVICE_COUNT": str(sum(g["count"] for g in r.groups))}

    def serialize(self, p, r):
        return dict(transformer=r.transformer, boards=[dict(b) for b in r.boards], devices=[dict(g) for g in r.groups], spare_pct=r.spare_pct)
