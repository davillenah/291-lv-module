import re
import tempfile
import unittest
from pathlib import Path

from lvharness.core import language
from lvharness.core.errors import HarnessError, ParameterError
from lvharness.core.formatting import compact, grouped, join_and, latex, number
from lvharness.core.localization import translate
from lvharness.core.project import Project
from lvharness.core.publishing import publish
from lvharness.core.registry import Registry
from tests.support import MODULES, REFERENCE_PROJECT, raw_inputs, require_reference_project

MARKER = re.compile(r"@@\w+@@")


class NumberFormatTest(unittest.TestCase):
    def test_spanish_is_the_default(self):
        self.assertEqual((number(3.5), grouped(1234.5, 1), compact(0.25)), ("3,50", "1.234,5", "0,25"))
        self.assertEqual((latex(number(1.5)), join_and(["a", "b"])), ("1{,}50", "a y b"))

    def test_english_uses_decimal_point(self):
        with language.use("en"):
            self.assertEqual((number(3.5), grouped(1234.5, 1), compact(0.25)), ("3.50", "1,234.5", "0.25"))
            self.assertEqual((latex(grouped(1234.5, 1)), join_and(["a", "b"])), ("1,234.5", "a and b"))
        self.assertEqual(language.current(), "es")

    def test_unknown_language_is_rejected(self):
        with self.assertRaises(ParameterError):
            with language.use("xx"):
                pass


class TranslationTest(unittest.TestCase):
    BASE = {"name": "tanque", "radius": 8, "list": [{"text": "uno", "value": 1}, {"text": "dos", "value": 2}]}

    def test_only_listed_texts_change(self):
        result = translate(self.BASE, {"name": "tank", "list": [{}, {"text": "two"}]})
        self.assertEqual(result, {"name": "tank", "radius": 8,
                                  "list": [{"text": "uno", "value": 1}, {"text": "two", "value": 2}]})
        self.assertEqual(self.BASE["name"], "tanque")

    def test_values_cannot_be_changed(self):
        for overlay in ({"radius": 9}, {"name": 3}, {"unknown": "x"}, {"list": [{}]}):
            with self.subTest(overlay=overlay), self.assertRaises(ParameterError):
                translate(self.BASE, overlay)


class TranslationFilesTest(unittest.TestCase):
    def test_every_module_has_a_valid_translation(self):
        require_reference_project()
        project = Project.load(REFERENCE_PROJECT)
        for module in MODULES:
            with self.subTest(module=module):
                path = project.translation_path(module, "en")
                self.assertTrue(path.is_file())
                translate(raw_inputs(module), raw_inputs(f"i18n/en/{module}"), module)

    def test_translated_templates_use_the_same_markers(self):
        registry = Registry.discover()
        for module in MODULES:
            with self.subTest(module=module):
                manifest = registry.get(module)
                markers = [set(MARKER.findall(manifest.template_for(lang).read_text(encoding="utf-8")))
                           for lang in ("es", "en")]
                self.assertEqual(markers[0], markers[1])


class TranslatedPublishingTest(unittest.TestCase):
    def test_translations_go_to_a_language_folder_and_keep_the_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            build = root / ".lvharness" / "build"
            (build / "assets").mkdir(parents=True)
            for name in ("report.md", "results.json"):
                (build / name).write_text("x", encoding="utf-8")
            targets = {"m": {"report": "out/memo.md", "record": "out/record.json", "assets": "out/assets"}}
            project = Project("p", "d", ("m",), (), (), targets, root)
            publish(project, "m", build, root / "template.es.md", "en")
            self.assertTrue((root / "out" / "en" / "memo.md").is_file())
            self.assertTrue((root / "out" / "en" / "assets").is_dir())
            self.assertFalse((root / "out" / "memo.md").exists())
            self.assertFalse(list(root.rglob("record.json")))

    def test_missing_translated_template_is_an_error(self):
        manifest = Registry.discover().get("design-basis")
        with self.assertRaises(HarnessError):
            manifest.template_for("fr")


if __name__ == "__main__":
    unittest.main()
