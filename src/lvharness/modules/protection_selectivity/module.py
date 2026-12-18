"""Plugin facade of the protection and selectivity study."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.protection_selectivity import domain, parameters
from lvharness.shared import conductors

FACTORS = "short-circuit-calculation-factors"
CONVENTIONS = "overcurrent_conventions"
RESIDUAL = "residual_current_selectivity"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    devices: tuple
    ratio_min: float
    sources: tuple
    rcd_chain: dict = None  # minimum sensitivity ratio and non-actuating time of type S (CHG-037)
    origins: tuple = ()  # each board incomer against the device that protects it at its origin (CHG-041)


class ProtectionSelectivityModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        incomers = {f["circuit"]: f for f in requirements.get("incomers.sections") or ()}
        feeders = {**{f["circuit"]: f for f in requirements["feeders.sections"]}, **incomers}  # a device may sit at the origin of an incomer
        board_faults = {b["board"]: b for b in requirements.get("short_circuit.boards") or ()}
        ends = {**{cid: {"ik_min_end_a": board_faults[f["board"]]["ik_min_a"]} for cid, f in incomers.items() if f["board"] in board_faults},
                **{c["circuit"]: c for c in requirements["short_circuit.circuits"]}}
        ik_max = requirements["short_circuit.origin"]["ik_max_a"]
        norm = NormTables.load()
        skipped = set(requirements.get("feeders.unsized") or ())  # a feeder no section satisfies blocks in feeder-sizing; the rest of the study goes on without it (CHG-024)
        devices = [d for d in p.devices if d.circuit not in skipped]
        unknown = [d.circuit for d in devices if d.circuit and d.circuit not in feeders]
        if unknown:
            raise ParameterError(f"protection-selectivity: the feeder sizing (and the board incomers) has no circuit {', '.join(unknown)}")
        multiples = {r["curve"]: r for r in norm.rows(FACTORS, "magnetic_trip_multiples_of_in")}
        by_id = {d.id: d for d in p.devices}
        ratio = norm.value(FACTORS, "thermal_selectivity_ratio", "min_upstream_to_downstream_in")
        rules = (requirements.get("design.criteria") or {}).get("rcd_by_kind") or {}
        chain = dict(ratio=norm.value(FACTORS, RESIDUAL, "min_sensitivity_ratio"), s_ms=norm.value(FACTORS, RESIDUAL, "s_type_non_actuating_ms"))
        rows = tuple(self._rcd_chain(self._residual(self._device(d, by_id, feeders, ends, ik_max, multiples, norm, ratio), d, by_id, feeders, rules),
                                     d, by_id, chain) for d in devices)
        origins = tuple(self._origin(f, devices, ends, multiples, norm) for f in incomers.values())
        return Results(rows, ratio, (norm.source(FACTORS),), chain, origins)

    @staticmethod
    def _origin(f, devices, ends, multiples, norm):
        """The device at the origin of a board incomer: its own (a device whose circuit is the incomer), else the main device of the
        board it comes from; a plug-in unit without protection leaves the cable to that one. The cable is protected when the least
        fault at its far end trips the device and the cable withstands the energy it lets through (771.19, CHG-041)."""
        own = next((d for d in devices if d.circuit == f["circuit"]), None)
        device = own or next((d for d in devices if f.get("fed_from") and d.board == f["fed_from"] and d.type != "rccb"), None)
        row = dict(circuit=f["circuit"], board=f["board"], fed_from=f.get("fed_from") or "", device=device.id if device else "", own=bool(own))
        if device is None or f["circuit"] not in ends:
            return {**row, "verified": False, "ok": False}
        curve = multiples.get(device.curve)
        trip = device.trip_current_a or (curve["must_trip_at_or_below"] * device.in_a if curve else 0.0)
        k = conductors.adiabatic_k(norm, f["insulation"], f["material"], f["section_mm2"])
        row.update(verified=True, ik_min_end_a=ends[f["circuit"]]["ik_min_end_a"], trip_current_a=trip,
                   magnetic_ok=bool(trip) and ends[f["circuit"]]["ik_min_end_a"] >= trip,
                   thermal_ok=domain.thermal_ok(f["section_mm2"] * f["parallel"], k, device.let_through_i2t_a2s))
        row["ok"] = row["magnetic_ok"] and row["thermal_ok"]
        return row

    @staticmethod
    def _residual(row, d, by_id, feeders, rules):
        """The residual-current device that covers the circuit (its own or the first above it) against the rule of its load kind."""
        rule = rules.get(feeders[d.circuit].get("kind")) if d.circuit and rules else None
        if rule is None:
            return row
        cover = d
        while cover and not cover.rcd_ma:
            cover = by_id.get(cover.upstream)
        found = dict(device=cover.id, sensitivity_ma=cover.rcd_ma, type=cover.rcd_type) if cover else dict(device="", sensitivity_ma=0, type="")
        row["residual"] = dict(**found, required_ma=rule["sensitivity_ma"], required_type=rule["type"],
                               ok=domain.residual_ok(found["sensitivity_ma"], found["type"], rule))
        row["complies"] = row["complies"] and row["residual"]["ok"]
        return row

    @staticmethod
    def _rcd_chain(row, d, by_id, chain):
        """A residual-current device against the first one above it: only the one nearest the fault may trip (CHG-037)."""
        if not d.rcd_ma:
            return row
        up = by_id.get(d.upstream)
        while up and not up.rcd_ma:
            up = by_id.get(up.upstream)
        if up is None:
            return row
        delay = lambda x: domain.rcd_delay_ms(x.rcd_delay, chain["s_ms"])  # noqa: E731
        found = domain.rcd_discrimination(up.rcd_ma, delay(up), d.rcd_ma, delay(d), chain["ratio"])
        row["rcd_selectivity"] = dict(upstream=up.id, upstream_ma=up.rcd_ma, upstream_delay=up.rcd_delay, **found)
        row["complies"] = row["complies"] and found["ok"]
        return row

    @staticmethod
    def _overcurrent_above(d, by_id):
        """The first device above with an overcurrent release (a residual-current device alone is passed over)."""
        up = by_id.get(d.upstream)
        while up and up.type == "rccb":
            up = by_id.get(up.upstream)
        return up

    @classmethod
    def _device(cls, d, by_id, feeders, ends, ik_max, multiples, norm, ratio):
        if d.type == "rccb":
            return cls._rccb(d, by_id, ik_max)
        k2 = norm.value(FACTORS, CONVENTIONS, "k2_" + d.type)
        row = dict(id=d.id, circuit=d.circuit, type=d.type, curve=d.curve, in_a=d.in_a, icu_ka=d.icu_ka, rcd_ma=d.rcd_ma, rcd_type=d.rcd_type,
                   rcd_delay=d.rcd_delay, upstream=d.upstream, board=d.board, i2_a=domain.conventional_current_a(d.in_a, k2),
                   breaking_ok=domain.breaking_ok(d.icu_ka, ik_max))
        curve = multiples.get(d.curve)
        row["trip_current_a"] = d.trip_current_a or (curve["must_trip_at_or_below"] * d.in_a if curve else 0.0)
        if d.circuit:
            f = feeders[d.circuit]
            row["overload"] = domain.overload(f["ib_a"], d.in_a, f["iz_a"], k2, norm.value(FACTORS, CONVENTIONS, "max_i2_over_iz"))
            k = conductors.adiabatic_k(norm, f["insulation"], f["material"], f["section_mm2"])
            row["thermal_ok"] = domain.thermal_ok(f["section_mm2"] * f["parallel"], k, d.let_through_i2t_a2s)
            # a fuse has no curve: it declares the current that blows it in the required time (CHG-041)
            if d.circuit in ends:
                row["magnetic_ok"] = bool(row["trip_current_a"]) and ends[d.circuit]["ik_min_end_a"] >= row["trip_current_a"]
        up = cls._overcurrent_above(d, by_id)
        if up:
            up_curve = multiples.get(up.curve)
            row["selectivity"] = domain.selectivity(up.in_a, d.in_a, up_curve["must_not_trip_below"] if up_curve else 1.0, ratio, ik_max)
        row["complies"] = _complies(row)
        return row

    @classmethod
    def _rccb(cls, d, by_id, ik_max):
        """A residual-current device feeding several breakers: its rating against what it feeds, and its fault withstand."""
        below = [x.in_a for x in by_id.values() if x.upstream == d.id]
        above = cls._overcurrent_above(d, by_id)
        row = dict(id=d.id, circuit=d.circuit, type=d.type, curve=d.curve, in_a=d.in_a, icu_ka=d.icu_ka, rcd_ma=d.rcd_ma, rcd_type=d.rcd_type,
                   rcd_delay=d.rcd_delay, upstream=d.upstream, board=d.board, i2_a=0.0, breaking_ok=domain.breaking_ok(d.icu_ka, ik_max), trip_current_a=0.0,
                   rating_ok=domain.rccb_rating_ok(d.in_a, below, above.in_a if above else None))
        row["complies"] = row["breaking_ok"] and row["rating_ok"]
        return row

    def outputs(self, p, r):
        return [Output("protection.devices", [dict(d) for d in r.devices], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['device']} | {w['circuit']} | {w['type']} | In [A] | Icu [kA] | {w['breaking']} | {w['overload']} | {w['magnetic']} | {w['thermal']} | {w['selectivity']} | {w['residual']} | {w['rcd_selectivity']} |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for d in r.devices:
            head.append(f"| {d['id']} | {d['circuit'] or w['dash']} | {_label(d)} | {compact(d['in_a'])} | {compact(d['icu_ka'])} | "
                        f"{_mark(w, d['breaking_ok'])} | {_overload(w, d)} | "
                        f"{_mark(w, d['magnetic_ok']) if 'magnetic_ok' in d else w['dash']} | "
                        f"{_mark(w, d['thermal_ok']) if 'thermal_ok' in d else w['dash']} | {_selectivity(w, d)} | {_residual(w, d)} | {_rcd_chain(w, d)} |")
        failing = [d["id"] for d in r.devices if not d["complies"]]
        return {"DEVICE_TABLE": "\n".join(head), "FAILING": ", ".join(failing) or w["none"], "RATIO": compact(r.ratio_min),
                "RCD_RATIO": compact(r.rcd_chain["ratio"]), "RCD_S_MS": compact(r.rcd_chain["s_ms"]), "ORIGIN_TABLE": _origins(w, r.origins),
                "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        return dict(devices=[dict(d) for d in r.devices], thermal_ratio_min=r.ratio_min, rcd_chain=dict(r.rcd_chain), norm=list(r.sources),
                    origins=[dict(o) for o in r.origins])

    def blockers(self, p, r):
        return ([f"{d['id']}: protection check not satisfied" for d in r.devices if not d["complies"]]
                + [f"{o['circuit']}: the incomer cable is not protected at its origin by {o['device']}" for o in r.origins if o["verified"] and not o["ok"]])

    def warnings(self, p, r):
        return [f"{o['circuit']}: no device at the origin of the incomer is declared, its short-circuit protection is not verified"
                for o in r.origins if not o["verified"]]


def _complies(row):
    checks = [row["breaking_ok"], *row.get("overload", {}).values(), row.get("thermal_ok", True), row.get("magnetic_ok", True)]
    if "selectivity" in row:
        checks.append(row["selectivity"]["thermal_ok"])
    return all(checks)


def _origins(w, origins):
    """The table of the incomers against the device at their origin, or a line when there is none."""
    if not origins:
        return w["no_incomers"]
    rows = [f"| {w['incomer']} | {w['from']} | {w['device']} | Ik min [kA] | {w['trip']} [kA] | {w['magnetic']} | {w['thermal']} |", "|---|---|---|---|---|---|---|"]
    for o in origins:
        if not o["verified"]:
            rows.append(f"| {o['circuit']} | {o['fed_from'] or w['source']} | {o['device'] or w['none']} | {w['dash']} | {w['dash']} | {w['unverified']} | {w['dash']} |")
            continue
        rows.append(f"| {o['circuit']} | {o['fed_from'] or w['source']} | {o['device']} | {compact(round(o['ik_min_end_a'] / 1000, 2))} | "
                    f"{compact(round(o['trip_current_a'] / 1000, 2))} | {_mark(w, o['magnetic_ok'])} | {_mark(w, o['thermal_ok'])} |")
    return "\n".join(rows)


def _overload(w, d):
    """Overload of a breaker; for a residual-current device alone, its rating against what it feeds."""
    if "rating_ok" in d:
        return _mark(w, d["rating_ok"])
    return _mark(w, all(d["overload"].values())) if "overload" in d else w["dash"]


def _residual(w, d):
    """The residual-current device covering the circuit against the rule of its load kind."""
    if "residual" not in d:
        return w["dash"]
    s = d["residual"]
    found = f"{s['device']} {compact(s['sensitivity_ma'])} mA {s['type'] or '?'}" if s["device"] else w["none"]
    return f"{found} / {compact(s['required_ma'])} mA {s['required_type']}: {_mark(w, s['ok'])}"


def delay_text(w, delay):
    """``instantáneo``, ``S`` or ``300 ms``."""
    return w["instantaneous"] if delay == "" else ("S" if delay == "S" else f"{compact(delay)} ms")


def _rcd_chain(w, d):
    """The residual-current device against the first one above it: sensitivity ratio and delay."""
    if "rcd_selectivity" not in d:
        return w["dash"]
    s = d["rcd_selectivity"]
    return (f"{s['upstream']} {compact(s['upstream_ma'])} mA {delay_text(w, s['upstream_delay'])} / "
            f"{compact(d['rcd_ma'])} mA {delay_text(w, d['rcd_delay'])}: {_mark(w, s['ok'])}")


def _mark(w, ok):
    return w["yes"] if ok else w["no"]


def _selectivity(w, d):
    if "selectivity" not in d:
        return w["dash"]
    s = d["selectivity"]
    return f"{w['total'] if s['total'] else w['partial']} ({compact(round(s['limit_a'] / 1000, 2))} kA)" if s["thermal_ok"] else w["no"]


def _label(d):
    return d["type"].upper() if d["curve"].upper() == d["type"].upper() else f"{d['type'].upper()} {d['curve']}".strip()
