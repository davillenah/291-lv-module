"""Board documents (CHG-034): template loops, the cable nomenclature, the busbar values of every board and one
calculation report and one summary per board, written beside the index and delivered with it."""
import tempfile
import unittest

from lvharness.core.errors import TemplateError
from lvharness.core.templating import render
from lvharness.modules.board_documents import domain
from tests.integration.test_examples import run


class LoopTest(unittest.TestCase):
    def test_a_loop_line_is_written_once_per_row(self):
        text = "| a |\n| @@ROW_LOOP_START@@ @@ID@@ | @@B@@ @@ROW_LOOP_END@@ |\nend @@B@@\n"
        self.assertEqual(render(text, {"B": "x", "ROW_LOOP": [{"ID": "1"}, {"ID": "2", "B": "y"}]}), "| a |\n| 1 | x |\n| 2 | y |\nend x\n")

    def test_no_rows_removes_the_line_and_a_missing_row_marker_is_an_error(self):
        self.assertEqual(render("a\n- @@S_LOOP_START@@@@N@@@@S_LOOP_END@@\nb", {"S_LOOP": []}), "a\n\nb")
        with self.assertRaisesRegex(TemplateError, "N"):
            render("- @@S_LOOP_START@@@@N@@@@S_LOOP_END@@", {"S_LOOP": [{}]})

    def test_line_endings_are_kept(self):
        self.assertEqual(render("x\r\n@@R_LOOP_START@@@@V@@@@R_LOOP_END@@\r\n", {"R_LOOP": [{"V": "1"}, {"V": "2"}]}), "x\r\n1\r\n2\r\n")


class NomenclatureTest(unittest.TestCase):
    def test_single_core_cables(self):
        self.assertEqual(domain.cable_spec(3, 6, 6, 6), "3×(1×6) + N(1×6) + PE(1×6)")
        self.assertEqual(domain.cable_spec(3, 95, 0, 50, 1, 2), "2×[3×(1×95) + PE(1×50)]")

    def test_multicore_cables(self):
        self.assertEqual(domain.cable_spec(3, 6, 6, 6, 5), "4×6/PE6")
        self.assertEqual(domain.cable_spec(1, 6, 6, 6, 3), "2×6/PE6")
        self.assertEqual(domain.cable_spec(3, 50, 25, 25, 5), "3×50+N25/PE25")
        self.assertEqual(domain.cable_spec(3, 6, 6, 6, 4), "4×6 + PE(1×6)")
        self.assertEqual(domain.cable_spec(3, 95, 95, 50, 5, 2), "2×[4×95/PE50]")

    def test_the_main_device_of_a_board(self):
        devices = [{"id": "Q0", "circuit": "", "upstream": ""}, {"id": "Q1", "circuit": "B2", "upstream": "Q0"}]
        self.assertEqual(domain.main_device("B2", devices, False)["id"], "Q1")
        self.assertEqual(domain.main_device("B1", devices, True)["id"], "Q0")
        self.assertIsNone(domain.main_device("B3", devices, False))
        declared = devices + [{"id": "Q3", "circuit": "", "board": "B3", "upstream": "Q0"}]
        self.assertEqual(domain.main_device("B3", declared, False)["id"], "Q3")


class ExampleTest(unittest.TestCase):
    def test_every_board_gets_both_documents_and_busbar_values_accumulate(self):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, reports = run("commercial-building", "es", temp)
            names = sorted(p.name for p in (pipeline.build / "board-documents" / "documents").iterdir())
            self.assertEqual(names, ["BT-MC-20_TG_Memoria_de_Calculo.md", "BT-MC-20_TS1_Memoria_de_Calculo.md",
                                     "BT-SP-02_TG_Sintesis.md", "BT-SP-02_TS1_Sintesis.md"])
            text = (pipeline.build / "board-documents" / "documents" / "BT-SP-02_TS1_Sintesis.md").read_text(encoding="utf-8")
            self.assertNotIn("@@", text)
            self.assertIn("| Tablero de origen | TG |", text)
            self.assertIn("| Protección general | Interruptor en caja moldeada, 80 A, 36 kA |", text)
            values = {r.module_id: r.envelope.values() for r in reports}
            faults = {b["board"]: b for b in values["short-circuit"]["short_circuit.boards"]}
            drops = {b["board"]: b for b in values["voltage-drop"]["voltage_drop.boards"]}
            self.assertLess(faults["TS1"]["ik_max_a"], faults["TG"]["ik_max_a"])
            self.assertLess(faults["TS1"]["ik_min_a"], faults["TS1"]["ik_max_a"])
            self.assertAlmostEqual(drops["TS1"]["accumulated_pct"], drops["TG"]["accumulated_pct"] + drops["TS1"]["drop_pct"])

    def test_documents_open_with_their_heading_block_and_a_compact_table(self):
        from lvharness.core import synthetic
        marked, _ = synthetic.mark(type("P", (), {"synthetic_data": True})(), "---\r\ntitle: x\r\n---\r\n# Objeto", "es")
        self.assertTrue(marked.startswith("---\r\ntitle: x\r\n---\r\n> **"))
        with tempfile.TemporaryDirectory() as temp:
            pipeline, _ = run("commercial-building", "es", temp)
            folder = pipeline.build / "board-documents" / "documents"
            report = (folder / "BT-MC-20_TS1_Memoria_de_Calculo.md").read_text(encoding="utf-8")
            summary = (folder / "BT-SP-02_TS1_Sintesis.md").read_text(encoding="utf-8")
        self.assertTrue(report.startswith("---"))
        self.assertIn("documento: \"BT-MC-20_TS1_Memoria_de_Calculo\"", report)
        self.assertIn("revision: \"A\"", report)
        self.assertIn("| TS1-1 | Iluminación piso 1 | 2,95 | MCB C 16 A 30 kA; diferencial 30 mA tipo A |", report)
        self.assertNotIn("Referencias de Ingeniería", summary)

    def test_the_english_run_names_its_documents_in_english(self):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, _ = run("commercial-building", "en", temp)
            names = sorted(p.name for p in (pipeline.build / "board-documents" / "documents").iterdir())
            self.assertEqual(names[0], "LV-MC-20_TG_Calculation_Report.md")


if __name__ == "__main__":
    unittest.main()
