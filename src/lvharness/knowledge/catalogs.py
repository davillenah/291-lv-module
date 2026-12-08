"""Manufacturer catalogues: facts about commercial products, each with its source and verification status."""
from pathlib import Path

from lvharness.core.errors import KnowledgeError
from lvharness.core.storage import read_json


class Catalogs:
    def __init__(self, root):
        self.root = Path(root)

    def manufacturers(self):
        return sorted(p.parent.name for p in self.root.glob("*/manufacturer.json"))

    def products(self, category, manufacturer=None):
        """Products of a category (``breakers``, ``cables``, ``cable_trays``), each with its manufacturer id."""
        names = [manufacturer] if manufacturer else self.manufacturers()
        found = []
        for name in names:
            path = self.root / name / f"{category}.json"
            if manufacturer and not path.is_file():
                raise KnowledgeError(f"{name} has no {category} catalogue")
            if path.is_file():
                found += [dict(product, manufacturer=name) for product in read_json(path)["products"]]
        return found

    def verified(self, category, manufacturer=None):
        """Only the products that someone checked against the current catalogue of the maker."""
        return [p for p in self.products(category, manufacturer) if p["status"] == "verified"]
