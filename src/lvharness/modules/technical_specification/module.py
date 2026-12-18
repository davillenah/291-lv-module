"""Plugin facade of the technical specification. It writes the chapters of the specification that depend on the design
from what the other modules published, and checks what the written specification states; nothing is recalculated."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.technical_specification import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    system: dict
    boards: tuple  # (id, name, required kVA)
    installations: dict  # {kind: [circuits]}
    cable: dict  # materials, insulations and the range of sections of the feeders
    tests: tuple  # identifiers of the verifications
    checks: tuple  # (item, declared, design, state)
    devices: int
    circuits: int
    conditions: dict  # design.conditions when published, else empty


class TechnicalSpecificationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        feeders, system = requirements["feeders.sections"], requirements["supply.system"]
        devices = requirements.get("protection.devices") or ()
        used = domain.installations(feeders)
        sections = sorted(f["section_mm2"] for f in feeders)
        cable = dict(materials=sorted({f["material"] for f in feeders}), insulations=sorted({f["insulation"] for f in feeders}),
                     smallest_mm2=sections[0] if sections else 0, largest_mm2=sections[-1] if sections else 0)
        tests = domain.tests(system["earthing_system"], system["phases"], any(d.get("rcd_ma") for d in devices))
        checks = domain.checks(p.declared, list(used), cable["materials"], cable["insulations"])
        boards = tuple((b["id"], b["name"], b["required_kva"]) for b in requirements["loads.boards"])
        return Results(dict(system), boards, used, cable, tuple(tests), tuple(checks), len(devices), len(feeders),
                       dict(requirements.get("design.conditions") or {}))

    def outputs(self, p, r):
        w = words()
        return [Output("specification.chapters", dict(installations={k or "other": v for k, v in r.installations.items()}, tests=list(r.tests)),
                       "-", "calculated"),
                Output("specification.checks", [dict(item=i, declared=d, design=g, state=s) for i, d, g, s in r.checks], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        table = [f"| {w['item']} | {w['declared']} | {w['design']} | {w['state']} |", "|---|---|---|---|"]
        table += [f"| {w['items'][i]} | {self._value(w, i, d)} | {self._value(w, i, g)} | {w['states'][s]} |" for i, d, g, s in r.checks]
        failing = [f"{w['items'][i]}: {self._value(w, i, g)}" for i, _, g, s in r.checks if s == "fails"]
        return {**self._chapters(p, r, w), "CHECK_TABLE": "\n".join(table) if r.checks else w["no_declared"],
                "FAILING": "; ".join(failing) or w["none"]}

    @staticmethod
    def _value(w, item, value):
        if not value:
            return w["dash"]
        if item == "raceway":
            return w["installations"].get(value, value)
        return ", ".join(w["words"].get(v.strip(), v.strip()) for v in value.split(","))

    @staticmethod
    def _chapters(p, r, w):
        """The markers of the chapters written from the design."""
        s, k = r.system, r.conditions
        return {
            "PROJECT": p.project, "BOARD_COUNT": str(len(r.boards)), "CIRCUIT_COUNT": str(r.circuits),
            "CONDITIONS": w["conditions"].format(ambient=compact(k["ambient_temp_c"]), soil=compact(k["soil_temp_c"])) if k else w["no_conditions"],
            "SUPPLY": w["supply"].format(un=compact(s["nominal_voltage_v"]), uph=compact(s["phase_voltage_v"]), hz=compact(s["frequency_hz"]),
                                         phases=w["phases"][str(s["phases"])], earthing=s["earthing_system"]),
            "BOARD_LOOP": [{"BOARD_ID": i, "BOARD_NAME": n, "BOARD_KVA": compact(round(k, 1))} for i, n, k in r.boards],
            "INSTALLATION_LOOP": [{"INSTALLATION": w["installations"].get(k, w["installations"]["other"]), "INSTALLATION_CIRCUITS": ", ".join(c)}
                                  for k, c in r.installations.items()],
            "CABLE": w["cable"].format(material=" / ".join(w["words"][m] for m in r.cable["materials"]), insulation=" / ".join(r.cable["insulations"]),
                                       voltage=p.cable_rated_voltage, smallest=compact(r.cable["smallest_mm2"]), largest=compact(r.cable["largest_mm2"])),
            "DEVICES": w["devices"].format(count=r.devices) if r.devices else w["no_devices"],
            "STANDARD_LOOP": [{"STANDARD": t} for t in p.standards],
            "TEST_LOOP": [{"TEST": w["tests"][t]} for t in r.tests]}

    def serialize(self, p, r):
        return dict(installations=r.installations, cable=r.cable, tests=list(r.tests), checks=[list(c) for c in r.checks])

    def warnings(self, p, r):
        return [f"the specification describes a {d} raceway the design does not install" for i, d, _, s in r.checks if s == "unused"]

    def blockers(self, p, r):
        return [f"the specification disagrees with the design on {i}: it states {d or 'nothing'}, the design installs {g}"
                for i, d, g, s in r.checks if s == "fails"]
