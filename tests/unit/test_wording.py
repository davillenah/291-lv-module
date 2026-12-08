"""Clauses, clause libraries and installation wording: the sentences that depend on the project."""
import tempfile
import unittest
from pathlib import Path

from lvharness.core import clause_library, clauses
from lvharness.core.errors import ParameterError
from lvharness.core.storage import write_json

LIBRARY = {"base": {"intro": "Base."},
           "supply": {"utility": {"intro": " Utility.", "points": ["a"]}, "generator": {"intro": " Generator.", "points": ["b"]}},
           "earthing": {"tn": {"points": ["c"]}, "tt": {"points": ["d"]}}}


class ClausesTest(unittest.TestCase):
    def test_a_text_clause_quotes_the_markers(self):
        self.assertEqual(clauses.render({"note": "Voltage {VOLTAGE} V"}, {"VOLTAGE": "400"}), {"CLAUSE_NOTE": "Voltage 400 V"})

    def test_a_list_becomes_a_bulleted_list(self):
        self.assertEqual(clauses.render({"points": ["one {X}", "two"]}, {"X": "1"})["CLAUSE_POINTS"], "- one 1\n- two")

    def test_an_unknown_field_is_rejected(self):
        with self.assertRaisesRegex(ParameterError, "unknown or malformed"):
            clauses.render({"note": "{MISSING}"}, {})

    def test_the_clauses_of_the_inputs_are_added_to_the_markers(self):
        raw = {"output_text": {"clauses": {"note": "x {A}"}}}
        merged = clauses.with_clauses(raw, {"A": "1"})
        self.assertEqual((merged["A"], merged["CLAUSE_NOTE"]), ("1", "x 1"))
        self.assertEqual(clauses.with_clauses({}, {"A": "1"}), {"A": "1"})


class ClauseLibraryTest(unittest.TestCase):
    def test_fragments_are_appended_in_the_order_of_the_groups(self):
        composed = clause_library.compose(LIBRARY, {"supply": "utility", "earthing": "tt"}, "m")
        self.assertEqual(composed["intro"], "Base. Utility.")
        self.assertEqual(composed["points"], ["a", "d"])

    def test_every_group_needs_exactly_one_choice(self):
        for choices in ({"supply": "utility"}, {"supply": "utility", "earthing": "tn", "extra": "x"}):
            with self.assertRaisesRegex(ParameterError, "exactly one option"):
                clause_library.compose(LIBRARY, choices, "m")

    def test_an_unknown_option_is_rejected(self):
        with self.assertRaisesRegex(ParameterError, "use one of"):
            clause_library.compose(LIBRARY, {"supply": "wind", "earthing": "tn"}, "m")

    def test_the_library_is_read_by_language_and_the_project_may_override(self):
        with tempfile.TemporaryDirectory() as temp:
            write_json(Path(temp) / "clauses.es.json", LIBRARY)
            raw = {"clause_options": {"supply": "generator", "earthing": "tn"}, "output_text": {"clauses": {"intro": "Mine."}}}
            done = clause_library.apply(raw, Path(temp), "es", "m")
            self.assertEqual(done["output_text"]["clauses"]["intro"], "Mine.")
            self.assertEqual(done["output_text"]["clauses"]["points"], ["b", "c"])
            with self.assertRaisesRegex(ParameterError, "no clause library"):
                clause_library.apply(raw, Path(temp), "en", "m")

    def test_inputs_without_options_are_left_alone(self):
        raw = {"a": 1}
        self.assertIs(clause_library.apply(raw, Path("."), "es", "m"), raw)


if __name__ == "__main__":
    unittest.main()
