"""Plugin facade of the feeder sizing."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.feeder_sizing import domain, parameters
from lvharness.shared import conductors as c
from lvharness.shared import voltage
from lvharness.shared.conductors import NormDataError

SOURCES = ("771-16-I-admissible-current", "771-16-III-admissible-current", "771-13-minimum-sections", "771-18-disconnection-times", "rules-conductors")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    feeders: tuple
    unsized: tuple
    sources: tuple
    failed: tuple = ()  # (circuit, reason) of the feeders no section satisfies: the study goes on and they block (CHG-024)
    crowded: tuple = ()  # circuits laid with more cables in one layer than the table lists


class FeederSizingModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        circuits = {c["id"]: c for c in requirements["loads.circuits"]}
        unknown = [f.circuit for f in p.feeders if f.circuit not in circuits]
        if unknown:
            raise ParameterError(f"feeder-sizing: the load schedule has no circuit {', '.join(unknown)}")
        norm = NormTables.load()
        busbar = voltage.busbar_drops(requirements.get("incomers.sections", ()),
                                      {b["id"]: b["power_factor"] for b in requirements.get("loads.boards", ())}, requirements["supply.system"])
        upstream = {cid: busbar[c["board"]][1] for cid, c in circuits.items() if c["board"] in busbar}
        feeders, failed = [], []
        for f in p.feeders:
            try:
                feeders.append(domain.size(norm, f, {**circuits[f.circuit], "upstream_drop_pct": upstream.get(f.circuit, 0.0)},
                                           requirements["design.criteria"], requirements["design.conditions"], requirements["supply.system"]))
            except (NormDataError, ValueError) as error:
                failed.append((f.circuit, str(error)))
        if not feeders:
            raise ParameterError(f"feeder-sizing: no feeder could be sized: {failed[0][1]}")
        unsized = tuple(sorted(set(circuits) - {f.circuit for f in p.feeders}))
        return Results(tuple(feeders), unsized, tuple(norm.source(t) for t in SOURCES), tuple(failed), _crowded(norm, p.feeders))

    def outputs(self, p, r):
        keys = ("circuit", "board", "kind", "section_type", "phases", "ib_a", "length_m", "method", "section_mm2", "pe_mm2", "neutral_mm2", "iz_a",
                "material", "insulation", "parallel", "r_ohm_km", "x_ohm_km", "protection_in_a", "neutral_current_a")
        return [Output("feeders.sections", [{k: f[k] for k in keys} for f in r.feeders], "-", "calculated"),
                Output("feeders.unsized", [cid for cid, _ in r.failed], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['circuit']} | {w['ib']} | {w['method']} | {w['factor']} | {w['iz']} | {w['section']} | {w['pe']} | {w['neutral']} | {w['bound']} |",
                "|---|---|---|---|---|---|---|---|---|"]
        for f in r.feeders:
            neutral = compact(f["neutral_mm2"]) if f["neutral_mm2"] else w["dash"]
            head.append(f"| {f['circuit']} | {compact(round(f['ib_a'], 1))} | {f['method']} | {compact(round(_product(f['factors']), 3))} | "
                        f"{compact(round(f['iz_a'], 1))} | {compact(f['section_mm2'])} | {compact(f['pe_mm2'])} | {neutral} | {w['bounds'][f['bound_by']]} |")
        checks = [f"- {f['circuit']}: Ib {compact(round(f['ib_a'], 1))} A ≤ In {compact(f['protection_in_a'])} A ≤ Iz {compact(round(f['iz_a'], 1))} A: "
                  f"{w['complies'] if all(f['overload'].values()) else w['fails']}" for f in r.feeders if "overload" in f]
        harmonics = [f"- {f['circuit']}: h3 {compact(f['third_harmonic_pct'])} %, I_N {compact(round(f['neutral_current_a'], 1))} A, "
                     f"{w['factor_word']} {compact(f['harmonic_factor'])} ({w['applied'][f['harmonic_applied_to']]})" for f in r.feeders if f["third_harmonic_pct"] > 0]
        return {"FEEDER_TABLE": "\n".join(head), "OVERLOAD_CHECKS": "\n".join(checks) or w["no_protection"],
                "HARMONICS": "\n".join(harmonics) or w["no_harmonics"], "UNSIZED": ", ".join((*r.unsized, *(cid for cid, _ in r.failed))) or w["none"], "COUNT": str(len(r.feeders)),
                **self._cables(r.feeders, w),
                "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    @staticmethod
    def _cables(feeders, w):
        """Material and insulation: one for all, or each combination with the circuits that take it (CHG-038)."""
        combos = {}
        for f in feeders:
            combos.setdefault((f["material"], f["insulation"]), []).append(f["circuit"])
        if len(combos) <= 1:
            material, insulation = next(iter(combos), (None, w["none"]))
            return {"MATERIAL": w["material"].get(material, w["none"]), "INSULATION": insulation}
        text = "; ".join(f"{w['material'][m]} {i} ({', '.join(ids)})" for (m, i), ids in combos.items())
        return {"MATERIAL": text, "INSULATION": w["by_group"]}

    def serialize(self, p, r):
        return dict(feeders=[dict(f) for f in r.feeders], unsized=list(r.unsized), norm=list(r.sources))

    def warnings(self, p, r):
        found = [f"{f['circuit']}: overload protection not satisfied" for f in r.feeders if "overload" in f and not all(f["overload"].values())]
        found += [f"{f['circuit']}: no {f['changed_from']} section carries it, sized in {f['material']}" for f in r.feeders if "changed_from" in f]
        found += [f"{cid}: more circuits in one layer than the table lists; the factor of nine holds (note of Table 771.16.IV): "
                  "check that every cable fits side by side on the tray, otherwise split it or lay a second tray" for cid in r.crowded]
        return found + ([f"circuits without a feeder: {', '.join(r.unsized)}"] if r.unsized else [])

    def blockers(self, p, r):
        return [f"{cid}: not sized ({reason}); split the tray, lay a second one or change the installation method" for cid, reason in r.failed]


def _crowded(norm, feeders):
    """Circuits on a route (or segment) with more grouped circuits in one layer than the table lists."""
    found = []
    for f in feeders:
        legs = [(seg.kind, seg.circuits) for seg in f.route] if f.route else [(None, f.grouped_circuits)]
        rows = {r["segment_type"]: r for r in norm.rows(c.RULES, "route_segment_methods")} if f.route else {}
        if c.spaced_apart(norm, f.method or "E", f.spacing_diameters):
            continue
        if any(c.beyond_single_layer_table(norm, rows[kind]["multicore_method"] if kind else f.method, n, rows[kind].get("air_item") if kind else None)
               for kind, n in legs):
            found.append(f.circuit)
    return tuple(found)


def _product(factors):
    result = 1.0
    for value in factors.values():
        result *= value
    return result
