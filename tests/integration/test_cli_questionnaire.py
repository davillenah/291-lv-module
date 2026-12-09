"""show, questionnaire, handoff and migrate as a user types them, in temporary copies of an example."""
import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from lvharness import cli
from lvharness.core.storage import read_json, write_json
from tests.integration.test_examples import EXAMPLES

MODULE = "design-basis"


def command(*arguments):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main([str(a) for a in arguments])
    return code, out.getvalue(), err.getvalue()


def first_number(node, path=()):
    """Path of the first plain number of an input file, as ``a.b.0``."""
    if isinstance(node, dict):
        items = node.items()
    elif isinstance(node, list):
        items = enumerate(node)
    else:
        return path if isinstance(node, (int, float)) and not isinstance(node, bool) else None
    for key, value in items:
        found = first_number(value, path + (str(key),))
        if found:
            return found
    return None


class QuestionnaireFlowTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.project = self.root / "p"
        shutil.copytree(EXAMPLES / "commercial-building", self.project,
                        ignore=shutil.ignore_patterns(".lvharness", "simulations"))
        self.inputs = self.project / "inputs" / f"{MODULE}.json"
        self.path = ".".join((MODULE, *first_number(read_json(self.inputs))))

    def question(self, **changes):
        return {**dict(id="a-number", label="A number", type="number", expert="lv-expert", path=self.path,
                       min=0, max=1000000), **changes}

    def add(self, *questions):
        file = self.root / "questions.json"
        write_json(file, list(questions))
        return command("questionnaire", self.project, "add", file)

    def shown(self, what):
        code, out, _ = command("show", self.project, what)
        self.assertEqual(code, 0)
        return json.loads(out)

    def test_nothing_is_recorded_before_the_council_asks(self):
        self.assertIsNone(self.shown("questions"))
        self.assertEqual(self.shown("answers"), {})
        self.assertEqual(command("questionnaire", self.project, "status")[1].strip(), "open 0, applied 0")

    def test_add_then_show_and_status(self):
        code, out, _ = self.add(self.question())
        self.assertEqual((code, out.strip()), (0, "recorded: a-number"))
        recorded = self.shown("questions")
        self.assertEqual([q["id"] for q in recorded], ["a-number"])
        self.assertEqual(recorded[0]["status"], "open")
        self.assertEqual(command("questionnaire", self.project, "status")[1].strip(), "open 1, applied 0")

    def test_apply_writes_the_answer_into_the_input_and_marks_it_applied(self):
        self.add(self.question())
        answers = self.root / "answers.json"
        write_json(answers, {"a-number": 123})
        code, out, _ = command("questionnaire", self.project, "apply", "--answers", answers)
        self.assertEqual(code, 0)
        self.assertIn("applied 1 answers", out)
        value = read_json(self.inputs)
        for key in self.path.split(".")[1:]:
            value = value[int(key) if isinstance(value, list) else key]
        self.assertEqual(value, 123)
        self.assertEqual(self.shown("answers"), {"a-number": 123})
        self.assertEqual(command("questionnaire", self.project, "status")[1].strip(), "open 0, applied 1")

    def test_an_answer_outside_its_limits_is_an_error_and_changes_nothing(self):
        self.add(self.question())
        before = self.inputs.read_bytes()
        answers = self.root / "answers.json"
        write_json(answers, {"a-number": 10 ** 9})
        code, _, err = command("questionnaire", self.project, "apply", "--answers", answers)
        self.assertEqual(code, 1)
        self.assertIn("a-number", err)
        self.assertEqual(self.inputs.read_bytes(), before)

    def test_an_answer_without_a_question_is_an_error(self):
        self.add(self.question())
        answers = self.root / "answers.json"
        write_json(answers, {"nobody-asked": 1})
        code, _, err = command("questionnaire", self.project, "apply", "--answers", answers)
        self.assertEqual(code, 1)
        self.assertIn("nobody-asked", err)

    def test_a_question_about_a_value_the_inputs_do_not_have_is_refused(self):
        code, _, err = self.add(self.question(path=f"{MODULE}.no.such.value"))
        self.assertEqual(code, 1)
        self.assertIn("not in the inputs", err)

    def test_bad_questions_are_errors_not_traces(self):
        for bad in ([], [{"id": "x"}], [self.question(id="Bad Id")], [self.question(type="colour")]):
            with self.subTest(bad=str(bad)[:40]):
                file = self.root / "bad.json"
                write_json(file, bad)
                code, _, err = command("questionnaire", self.project, "add", file)
                self.assertEqual(code, 1)
                self.assertTrue(err.startswith("error:"))

    def test_questions_in_a_file_that_does_not_exist_are_an_error_not_a_trace(self):
        code, _, err = command("questionnaire", self.project, "add", self.root / "none.json")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))

    def test_requests_are_empty_before_a_run_and_listed_after(self):
        self.assertIsNone(self.shown("requests"))
        self.assertEqual(command("run", self.project, "--no-figures")[0], 0)
        found = self.shown("requests")
        self.assertIn("requests", found)
        self.assertIsInstance(found["requests"], list)


class HandoffAndMigrateTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.project = self.root / "p"
        shutil.copytree(EXAMPLES / "commercial-building", self.project,
                        ignore=shutil.ignore_patterns(".lvharness", "simulations"))

    def test_handoff_writes_one_valid_envelope_for_the_profile(self):
        command("run", self.project, "--no-figures")
        code, _, err = command("handoff", self.project, "--profile", "cad-bim")
        self.assertEqual(code, 1)
        self.assertIn("invented", err)  # the example is fictitious: refused unless declared
        code, out, _ = command("handoff", self.project, "--profile", "cad-bim", "--allow-synthetic")
        self.assertEqual(code, 0)
        written = Path(out.split("written:")[1].strip())
        names = [o["name"] for o in read_json(written)["outputs"]]
        self.assertTrue(names)
        code, _, _ = command("validate", written)
        self.assertEqual(code, 0)

    def test_handoff_before_a_run_is_an_error_not_a_trace(self):
        code, _, err = command("handoff", self.project, "--profile", "cad-bim", "--allow-synthetic")
        self.assertEqual(code, 1)
        self.assertIn("run the project first", err)


if __name__ == "__main__":
    unittest.main()
