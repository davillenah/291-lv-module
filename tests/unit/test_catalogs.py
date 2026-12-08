import unittest

from lvharness.core import schema
from lvharness.core.errors import KnowledgeError
from lvharness.core.storage import read_json
from lvharness.knowledge.catalogs import Catalogs
from tests.support import ROOT

ROOT_CATALOGS = ROOT / "knowledge" / "catalogs" / "manufacturers"


class CatalogsTest(unittest.TestCase):
    def setUp(self):
        self.catalogs = Catalogs(ROOT_CATALOGS)

    def test_every_file_complies_with_its_schema(self):
        maker = read_json(ROOT / "schemas" / "manufacturer.schema.json")
        products = read_json(ROOT / "schemas" / "product-file.schema.json")
        for path in ROOT_CATALOGS.glob("*/*.json"):
            used = maker if path.name == "manufacturer.json" else products
            self.assertEqual(schema.validate(read_json(path), used), [], path.name)

    def test_the_catalogues_are_found_by_category(self):
        self.assertIn("abb", self.catalogs.manufacturers())
        self.assertGreaterEqual(len({p["manufacturer"] for p in self.catalogs.products("breakers")}), 3)
        self.assertTrue(all(p["manufacturer"] == "prysmian" for p in self.catalogs.products("cables", "prysmian")))

    def test_a_manufacturer_without_the_category_is_rejected(self):
        with self.assertRaises(KnowledgeError):
            self.catalogs.products("cables", "abb")

    def test_nothing_is_verified_until_someone_checks_it(self):
        self.assertEqual(self.catalogs.verified("breakers"), [])

    def test_product_ids_are_unique(self):
        ids = [p["id"] for c in ("breakers", "cables", "cable_trays") for p in self.catalogs.products(c)]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
