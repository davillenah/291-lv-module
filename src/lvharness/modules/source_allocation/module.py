"""Plugin facade of the allocation of boards to supply sources (CHG-040)."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.source_allocation import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    sources: tuple
    unallocated: tuple  # boards of the load schedule with no source: fed from another board, or forgotten


class SourceAllocationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        loads = {b["id"]: b for b in requirements["loads.boards"]}
        unknown = sorted({b for b, _ in p.allocation} - set(loads))
        if unknown:
            raise ParameterError(f"source-allocation: the load schedule has no board {', '.join(unknown)}")
        mains = {d["board"]: d["in_a"] for d in requirements.get("protection.devices") or () if d.get("board") and d.get("type") != "rccb"}
        rows = []
        for s in p.sources:
            boards = [dict(board=b, ib_a=loads[b]["current_a"], in_a=mains.get(b)) for b, src in p.allocation if src == s.id]
            load = domain.source_load(s.capacity_a, s.existing_ib_a, s.existing_in_a, [(b["ib_a"], b["in_a"]) for b in boards])
            rows.append(dict(id=s.id, kind=s.kind, description=s.description, capacity_a=s.capacity_a, existing_ib_a=s.existing_ib_a,
                             existing_in_a=s.existing_in_a, boards=boards, **load))
        allocated = {b for b, _ in p.allocation}
        return Results(tuple(rows), tuple(b for b in loads if b not in allocated))

    def outputs(self, p, r):
        return [Output("sources.allocation", [dict(s) for s in r.sources], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['source']} | {w['kind']} | {w['boards']} | {w['capacity']} | {w['existing']} | ΣIb [A] | {w['use']} | ΣIn [A] | {w['ib_check']} | {w['in_check']} |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for s in r.sources:
            names = ", ".join(b["board"] for b in s["boards"]) or w["dash"]
            in_text = compact(round(s["in_a"], 1)) + ("" if s["in_complete"] else " *")
            head.append(f"| {s['id']} | {w['kinds'][s['kind']]} | {names} | {compact(s['capacity_a'])} | {compact(round(s['existing_ib_a'], 1))} | "
                        f"{compact(round(s['ib_a'], 1))} | {compact(round(s['use_pct'], 1))} % | {in_text} | {_mark(w, s['ib_ok'])} | "
                        f"{_mark(w, s['in_ok']) if s['in_ok'] is not None else w['unknown']} |")
        failing = [s["id"] for s in r.sources if not s["ib_ok"]]
        return {"SOURCE_TABLE": "\n".join(head), "FAILING": ", ".join(failing) or w["none"],
                "UNALLOCATED": ", ".join(r.unallocated) or w["none"], "COUNT": str(len(r.sources))}

    def serialize(self, p, r):
        return dict(sources=[dict(s) for s in r.sources], unallocated=list(r.unallocated))

    def blockers(self, p, r):
        return [f"{s['id']}: the boards allocated to it and its existing load exceed its capacity" for s in r.sources if not s["ib_ok"]]

    def warnings(self, p, r):
        return [f"{s['id']}: the sum of the rated currents of its protections exceeds its capacity" for s in r.sources if s["in_ok"] is False]


def _mark(w, ok):
    return w["yes"] if ok else w["no"]
