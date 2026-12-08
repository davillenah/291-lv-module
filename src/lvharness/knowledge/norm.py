"""Norm data the calculations rely on, read from the extracted tables of ``knowledge/standards``.

``NormTables`` is plain data once loaded: the domain code of a module receives it and never touches a file.
Every table keeps the status ``pending review`` until a person approves it, and a result built on one says so.
"""
from pathlib import Path

from lvharness.core.errors import KnowledgeError
from lvharness.knowledge.standards import Standards

STANDARDS_ROOT = Path(__file__).resolve().parents[3] / "knowledge" / "standards"
USED = ("aea-90364", "lv-practice")


class NormTables:
    def __init__(self, tables):
        self._tables = dict(tables)

    @classmethod
    def load(cls, root=STANDARDS_ROOT, standards=USED):
        library = Standards(root)
        return cls({t["id"]: t for name in standards if name in library.names() for t in library.tables(name)})

    def table(self, ident):
        if ident not in self._tables:
            raise KnowledgeError(f"no norm table {ident!r}")
        return self._tables[ident]

    def grid(self, ident, name):
        for grid in self.table(ident)["grids"]:
            if grid["name"] == name:
                return grid
        raise KnowledgeError(f"{ident}: no grid {name!r}")

    def rows(self, ident, name):
        """The rows of a grid as dictionaries keyed by column name."""
        grid = self.grid(ident, name)
        return [dict(zip(grid["columns"], row)) for row in grid["rows"]]

    def mapping(self, ident, name):
        """A ``name``/``value`` grid as a dictionary."""
        return {row["name"]: row["value"] for row in self.rows(ident, name)}

    def value(self, ident, name, key):
        mapping = self.mapping(ident, name)
        if key not in mapping:
            raise KnowledgeError(f"{ident}.{name}: no value {key!r}")
        return mapping[key]

    def source(self, ident):
        """Where a table comes from, for the references of a report."""
        table = self.table(ident)
        return {"id": ident, "title": table["title"], "clause": table["source"].get("clause", ""),
                "pages": table["source"].get("pages", []), "status": table["status"]}
