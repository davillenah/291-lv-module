"""The commands as a user types them: the usual path of a project through the command line, in a temporary copy."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from lvharness import cli
from tests.integration.test_examples import copy_example
from tests.support import ROOT


def command(*arguments):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main([str(a) for a in arguments])
    return code, out.getvalue(), err.getvalue()


class CommandLineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.project = copy_example("commercial-building", cls.temp.name)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_modules_lists_the_modules_of_the_registry(self):
        code, out, _ = command("modules")
        self.assertEqual(code, 0)
        self.assertTrue(out.strip())

    def test_run_status_and_handoff_follow_one_another(self):
        code, out, _ = command("run", self.project, "--no-figures")
        self.assertEqual(code, 0)
        self.assertIn("[ok]", out)
        code, out, _ = command("status", self.project)
        self.assertEqual(code, 0)
        self.assertTrue(out.strip())
        code, _, err = command("handoff", self.project, "--profile", "cad-bim")
        self.assertEqual((code, "invented" in err), (1, True))  # the example is fictitious: refused unless declared
        code, out, _ = command("handoff", self.project, "--profile", "cad-bim", "--allow-synthetic")
        self.assertEqual(code, 0)
        self.assertIn("written:", out)
        self.assertTrue(Path(out.split("written:")[1].strip()).is_file())

    def test_the_exchange_file_of_a_run_is_a_valid_envelope_set(self):
        command("run", self.project, "--no-figures")
        code, out, _ = command("validate", self.project / ".lvharness" / "build" / "exchange.json")
        self.assertEqual(code, 0)
        self.assertIn("valid:", out)

    def test_a_second_run_reuses_what_did_not_change(self):
        command("run", self.project, "--no-figures")
        _, out, _ = command("run", self.project, "--no-figures")
        self.assertIn("unchanged", out)

    def test_schemas_validate_and_missing_do_not_fail_on_a_complete_project(self):
        code, out, _ = command("missing", self.project)
        self.assertEqual(code, 0)
        self.assertIn("empty values", out)

    def test_an_unknown_profile_is_an_error_not_a_trace(self):
        command("run", self.project, "--no-figures")
        code, _, err = command("handoff", self.project, "--profile", "no-such-profile")
        self.assertEqual(code, 1)
        self.assertIn("available: cad-bim", err)

    def test_a_folder_that_is_no_project_is_an_error_not_a_trace(self):
        code, _, err = command("status", ROOT / "docs")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))


if __name__ == "__main__":
    unittest.main()
