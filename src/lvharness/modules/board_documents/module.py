"""Plugin facade of the board documents. It gathers, per board, what the other modules published and writes the
calculation report and the summary of the board from their own templates; nothing is recalculated."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import MISSING, compact, number
from lvharness.core.module import Document, Module
from lvharness.core.storage import read_json
from lvharness.modules.board_documents import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    boards: tuple  # per board: its facts and the rows of its circuits, raw numbers
    gaps: tuple  # (board, what is missing) left blank in its documents


def _index(rows, key):
    return {r[key]: r for r in rows}


class BoardDocumentsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        known = _index(requirements["loads.boards"], "id")
        unknown = [b.id for b in p.boards if b.id not in known]
        if unknown:
            raise ParameterError(f"board-documents: the load schedule has no board {', '.join(unknown)}")
        data = self._data(requirements)
        boards, gaps = [], []
        for b in p.boards:
            facts, missing = self._facts(b, known[b.id], requirements, data)
            rows = [self._row(c, data, facts["busbar_drop_pct"]) for c in requirements["loads.circuits"] if c["board"] == b.id]
            boards.append(dict(facts=facts, rows=rows))
            gaps += [(b.id, m) for m in missing]
        return Results(tuple(boards), tuple(gaps))

    @staticmethod
    def _data(requirements):
        """The published records, each indexed by circuit or board."""
        schedule = requirements.get("cables.schedule", {}).get("rows", [])
        return dict(system=requirements["supply.system"], devices=requirements["protection.devices"],
                    device=_index([d for d in requirements["protection.devices"] if d.get("circuit")], "circuit"),
                    feeders=_index(requirements["feeders.sections"], "circuit"), drops=_index(requirements["voltage_drop.circuits"], "circuit"),
                    incomers=_index(requirements.get("incomers.sections", ()), "circuit"), cores={r["circuit"]: r["cores"] for r in schedule},
                    faults=_index(requirements.get("short_circuit.boards", ()), "board"),
                    busbars=_index(requirements.get("voltage_drop.boards", ()), "board"))

    @staticmethod
    def _facts(b, board, requirements, data):
        """What the documents say of the board itself, and the names of what the data does not give."""
        system, incomer = data["system"], data["incomers"].get(b.id)
        fault, busbar = data["faults"].get(b.id), data["busbars"].get(b.id)
        circuits = [c for c in requirements["loads.circuits"] if c["board"] == b.id]
        origin = incomer is not None and not incomer.get("fed_from")
        facts = dict(id=b.id, name=board["name"], fed_from=incomer.get("fed_from") if incomer else None, voltage_v=system["nominal_voltage_v"],
                     phase_voltage_v=system["phase_voltage_v"], frequency_hz=system["frequency_hz"], phases=system["phases"],
                     earthing=system["earthing_system"], installed_kva=domain.installed_kva(circuits), demand_kva=board["demand_kva"],
                     power_factor=board["power_factor"], ib_a=incomer["ib_a"] if incomer else board["current_a"],
                     main=domain.main_device(b.id, data["devices"], origin or len(requirements["loads.boards"]) == 1),
                     incomer=dict(incomer) if incomer else None, ik_max_a=fault["ik_max_a"] if fault else None,
                     ik_min_a=fault["ik_min_a"] if fault else None, busbar_drop_pct=busbar["accumulated_pct"] if busbar else None,
                     busbar=b.busbar, circuits=len(circuits))
        missing = [key for key, value in (("incomer", incomer), ("fault", fault), ("busbar_drop", busbar), ("main", facts["main"]))
                   if value is None]
        return facts, missing

    @staticmethod
    def _row(c, data, busbar_drop):
        """One outgoing circuit as the table of the documents shows it."""
        f, drop = data["feeders"].get(c["id"], {}), data["drops"].get(c["id"])
        accumulated = None if drop is None else drop["drop_pct"] + (busbar_drop or 0.0)
        voltage = data["system"]["nominal_voltage_v"] if c["phases"] == 3 else data["system"]["phase_voltage_v"]
        return dict(id=c["id"], description=c["description"], demand_kva=c["demand_kva"], device=data["device"].get(c["id"]),
                    residual=domain.covering_rcd(data["device"].get(c["id"]), data["devices"]),
                    voltage_v=voltage, phases=c["phases"], ib_a=c["ib_a"], power_factor=c["power_factor"], feeder=dict(f) if f else None,
                    cores=data["cores"].get(c["id"], 1), accumulated_pct=accumulated)

    def outputs(self, p, r):
        w = words()
        rows = [dict(board=b["facts"]["id"], calculation=w["files"]["calculation"].format(board=b["facts"]["id"]),
                     summary=w["files"]["summary"].format(board=b["facts"]["id"])) for b in r.boards]
        return [Output("documents.boards", rows, "-", "calculated")]

    def markers(self, p, r):
        w = words()
        table = [f"| {w['board']} | {w['name']} | {w['circuits']} | {w['calculation']} | {w['summary']} |", "|---|---|---|---|---|"]
        for b in r.boards:
            i = b["facts"]["id"]
            table.append(f"| {i} | {b['facts']['name']} | {b['facts']['circuits']} | {w['files']['calculation'].format(board=i)} | "
                         f"{w['files']['summary'].format(board=i)} |")
        gaps = "\n".join(f"- {w['gaps'][what].format(board=board)}" for board, what in r.gaps) or w["no_gaps"]
        return {"PROJECT": p.project, "BOARD_COUNT": str(len(r.boards)), "BOARD_TABLE": "\n".join(table), "OPEN_MATTERS": gaps}

    def documents(self, p, r):
        w = words()
        result = []
        for b in r.boards:
            markers = self._document_markers(p, b, w)
            i = b["facts"]["id"]
            result += [Document("board-calculation", w["files"]["calculation"].format(board=i), markers),
                       Document("board-summary", w["files"]["summary"].format(board=i), markers)]
        return result

    def _document_markers(self, p, board, w):
        """Every marker of both documents of one board."""
        f, board_spec = board["facts"], next(b for b in p.boards if b.id == board["facts"]["id"])
        incomer, main = f["incomer"], f["main"]
        neutral = bool(incomer and incomer["neutral_mm2"])
        values = {
            "PANEL_TAG": f["id"], "PROJECT_IDENTIFICATION": p.project, **self._heading(p, board_spec, w), "UPSTREAM_PANEL_ID": f["fed_from"] or (w["origin"] if incomer else MISSING),
            "PANEL_NOMINAL_VOLTAGE": f"{compact(f['voltage_v'])}/{compact(f['phase_voltage_v'])} V", "PANEL_FREQUENCY": f"{compact(f['frequency_hz'])} Hz",
            "PANEL_SYSTEM_TYPE": w["system"][str(f["phases"])] + (w["with_neutral"] if neutral or f["phases"] == 1 else "") + " + PE",
            "EARTHING_SYSTEM": f["earthing"], "PANEL_TOTAL_INSTALLED_POWER": number(f["installed_kva"]),
            "PANEL_APPARENT_DEMAND": number(f["demand_kva"]), "PANEL_POWER_FACTOR": number(f["power_factor"]),
            "FEEDER_DESIGN_CURRENT_IB": number(f["ib_a"], 1), "MAIN_PROTECTION_FINAL_SELECTION": self._device(main, w) if main else MISSING,
            "FEEDER_CONDUCTOR_SPEC": self._cable(incomer, f["phases"], board_spec.incomer_cores, p, w) if incomer else MISSING,
            "FEEDER_LENGTH": compact(incomer["length_m"]) if incomer else MISSING,
            "FEEDER_INSTALLATION_METHOD": w["method"].format(method=incomer["method"]) if incomer else MISSING,
            "PANEL_MAX_3PH_SC_RESULT": number(f["ik_max_a"] / 1000.0) if f["ik_max_a"] is not None else MISSING,
            "PANEL_MIN_SC_RESULT": number(f["ik_min_a"] / 1000.0) if f["ik_min_a"] is not None else MISSING,
            "PANEL_BUSBAR_ACCUMULATED_VD_PERCENT": number(f["busbar_drop_pct"]) if f["busbar_drop_pct"] is not None else MISSING,
            "BUSBAR_SYSTEM_SPECIFICATION": board_spec.busbar, "CIRCUIT_COUNT": str(f["circuits"]),
            "PANEL_TECHNICAL_OBSERVATIONS": "\n".join(f"{n}. {o}" for n, o in enumerate(board_spec.observations, 1)) or w["no_observations"],
            "PANEL_CALCULATION_REFERENCE": w["files"]["calculation"].format(board=f["id"]).removesuffix(".md"),
            "PANEL_SINGLE_LINE_DIAGRAM_REFERENCE": board_spec.single_line or MISSING, "PROTECTION_CALCULATION_REFERENCE": w["protection_reference"],
            "ADDITIONAL_ENGINEERING_REFERENCE": board_spec.additional or MISSING,
            "STANDARD_LOOP": [{"REGULATORY_STANDARD": s} for s in p.standards],
            "CIRCUIT_ROW_LOOP": [self._circuit(row, p, w) for row in board["rows"]]}
        return values

    @staticmethod
    def _heading(p, board, w):
        """The document block at the top of both documents: codes, revision and date (the codes default to the file names)."""
        files = {k: w["files"][k].format(board=board.id).removesuffix(".md") for k in ("calculation", "summary")}
        return {"CALCULATION_DOCUMENT_CODE": board.calculation_code or files["calculation"], "SUMMARY_DOCUMENT_CODE": board.summary_code or files["summary"],
                "DOCUMENT_REVISION": p.revision or "–", "DOCUMENT_DATE": p.issue_date or "–"}

    @staticmethod
    def _device(d, w):
        """``Interruptor termomagnético 160 A, 36 kA, diferencial 300 mA`` in one line."""
        parts = [w["devices"].get(d["type"], d["type"]), f"{compact(d['in_a'])} A"]
        parts += [w["curve"].format(curve=d["curve"])] if d.get("curve") in w["curves"] else []
        parts += [f"{compact(d['icu_ka'])} kA"] + ([BoardDocumentsModule._residual(d, w)] if d.get("rcd_ma") else [])
        return ", ".join(parts)

    @staticmethod
    def _residual(d, w):
        """``diferencial 30 mA tipo A`` of a device, its own or the one above that covers the circuit."""
        text = w["residual"].format(ma=compact(d["rcd_ma"]))
        text += " " + w["rcd_type"].format(type=d["rcd_type"]) if d.get("rcd_type") else ""
        delay = d.get("rcd_delay", "")
        return text + (" " + w["rcd_delay"].format(delay="S" if delay == "S" else f"{compact(delay)} ms") if delay != "" else "")

    @staticmethod
    def _cable(f, phases, cores, p, w):
        """Build, material, insulation and rated voltage of a cable run, as the nomenclature of the report writes it."""
        spec = domain.cable_spec(phases, f["section_mm2"], f["neutral_mm2"], f["pe_mm2"], cores, f["parallel"])
        return f"{spec.replace('.', ',') if language.decimal_comma() else spec} mm², {w['materials'].get(f['material'], f['material'])}, " \
               f"{f['insulation']}, {p.cable_rated_voltage}"

    def _circuit(self, row, p, w):
        """The markers of one row of the table of outgoing circuits."""
        d, f = row["device"], row["feeder"]
        spec = domain.cable_spec(row["phases"], f["section_mm2"], f["neutral_mm2"] if row["phases"] == 3 else f["section_mm2"], f["pe_mm2"],
                                 row["cores"], f["parallel"]) if f else MISSING
        spec = spec.replace(".", ",") if language.decimal_comma() else spec
        return {"CIRCUIT_ID": row["id"], "CIRCUIT_LOAD_DESC": row["description"], "CIRCUIT_APPARENT_POWER_KVA": number(row["demand_kva"]),
                "CIRCUIT_PROTECTION_DEVICE": w["devices"].get(d["type"], d["type"]) if d else MISSING,
                "CIRCUIT_PROTECTION_RATING": f"{compact(d['in_a'])} A" if d else MISSING,
                "CIRCUIT_PROTECTION_CURVE": w["curve"].format(curve=d["curve"]) if d and d.get("curve") in w["curves"] else MISSING,
                "CIRCUIT_BREAKING_CAPACITY": f"{compact(d['icu_ka'])} kA" if d else MISSING,
                "CIRCUIT_DIFFERENTIAL_PROTECTION": self._residual(row["residual"], w) if row["residual"] else (w["no_residual"] if d else MISSING),
                "CIRCUIT_NOMINAL_VOLTAGE": f"{compact(row['voltage_v'])} V", "CIRCUIT_SUPPLY_TYPE": w["supply"][str(row["phases"])],
                "CIRCUIT_IB": f"{number(row['ib_a'], 1)} A", "CIRCUIT_POWER_FACTOR": number(row["power_factor"]),
                "CIRCUIT_SECTION_AND_PE": f"{spec} mm²" if f else MISSING,
                "CIRCUIT_CONDUCTOR_MATERIAL": w["materials"].get(f["material"], f["material"]) if f else MISSING,
                "CIRCUIT_INSULATION_TYPE": f["insulation"] if f else MISSING, "CIRCUIT_CABLE_RATED_VOLTAGE": p.cable_rated_voltage,
                "CIRCUIT_INSTALLATION_METHOD": w["method"].format(method=f["method"]) if f else MISSING,
                "CIRCUIT_LENGTH": f"{compact(f['length_m'])} m" if f else MISSING,
                "CIRCUIT_ACCUMULATED_VD_PERCENT": number(row["accumulated_pct"]) if row["accumulated_pct"] is not None else MISSING,
                "CIRCUIT_CABLE_ID": row["id"], "CIRCUIT_PROTECTION_SUMMARY": self._short_protection(d, row["residual"], w),
                "CIRCUIT_INSTALLATION_SUMMARY": f"{f['method']}: {compact(f['length_m'])} m" if f else MISSING}

    @staticmethod
    def _short_protection(d, residual, w):
        """``MCB C 16 A 6 kA; diferencial 30 mA tipo A``: the compact form of the table of the calculation report."""
        if not d:
            return MISSING
        text = " ".join(x for x in (d["type"].upper() if d["type"] != "fusible_gg" else "gG", d.get("curve") if d.get("curve") in w["curves"] else "",
                                       f"{compact(d['in_a'])} A", f"{compact(d['icu_ka'])} kA") if x)
        return text + (f"; {BoardDocumentsModule._residual(residual, w)}" if residual else "")

    def serialize(self, p, r):
        return dict(boards=[dict(b) for b in r.boards], gaps=[list(g) for g in r.gaps])

    def warnings(self, p, r):
        w = words()
        return [w["gaps"][what].format(board=board) for board, what in r.gaps]
