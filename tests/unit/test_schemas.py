"""Schemas agree with the Python validation they describe."""
import copy
import unittest

from lvharness.contracts.envelope import Envelope, Output, load_envelope
from lvharness.core.errors import ContractError
from lvharness.core.registry import Registry
from lvharness.core.schema import infer, validate
from lvharness.core.storage import read_json
from tests.support import REFERENCE_PROJECT, ROOT, raw_inputs, require_reference_project

SCHEMAS = ROOT / "schemas"


def sample():
    return Envelope.create("photovoltaic", "p", "m", "1.0.0", [Output("a.b", 1, "-")]).to_dict()


class SchemaCheckerTest(unittest.TestCase):
    def test_types_required_and_unexpected_keys(self):
        schema = infer({"a": 1, "b": [{"c": "x"}, {"c": "y", "d": True}], "e": None})
        self.assertEqual(validate({"a": 2.5, "b": [{"c": "z"}], "e": {}}, schema), [])
        errors = validate({"a": True, "b": [{"d": 1}], "f": 0}, schema)
        self.assertEqual(len(errors), 5, errors)

    def test_unknown_keywords_are_not_silently_ignored(self):
        with self.assertRaises(ValueError):
            validate(1, {"minimum": 2})


class EnvelopeSchemaTest(unittest.TestCase):
    def test_schema_and_contract_accept_and_reject_the_same_samples(self):
        schema = read_json(SCHEMAS / "envelope.schema.json")
        self.assertEqual(validate(sample(), schema), [])
        load_envelope(sample())
        changes = (lambda d: d.pop("revision"), lambda d: d["outputs"][0].update(name="Bad"),
                   lambda d: d["outputs"][0].update(unit=""), lambda d: d["outputs"][0].update(value=None),
                   lambda d: d["outputs"][0].update(status="final"), lambda d: d.update(contract_version="2.0"))
        for index, change in enumerate(changes):
            data = copy.deepcopy(sample())
            change(data)
            with self.subTest(case=index):
                self.assertTrue(validate(data, schema))
                with self.assertRaises(ContractError):
                    load_envelope(data)

    def test_handover_profiles_comply(self):
        schema = read_json(SCHEMAS / "handoff-profile.schema.json")
        for path in (ROOT / "handoffs").glob("*.json"):
            self.assertEqual(validate(read_json(path), schema), [], path.name)


class InputSchemaTest(unittest.TestCase):
    def test_every_module_has_an_input_schema(self):
        names = {path.name for path in (SCHEMAS / "inputs").glob("*.schema.json")}
        self.assertEqual(names, {f"{module}.schema.json" for module in Registry.discover().ids()})

    def test_reference_project_complies(self):
        require_reference_project()
        project = read_json(REFERENCE_PROJECT / "project.json")
        self.assertEqual(validate(project, read_json(SCHEMAS / "project.schema.json")), [])
        for module in project["modules"]:
            with self.subTest(module=module):
                schema = read_json(SCHEMAS / "inputs" / f"{module}.schema.json")
                self.assertEqual(validate(raw_inputs(module), schema), [])



if __name__ == "__main__":
    unittest.main()
