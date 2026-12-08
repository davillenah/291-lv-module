# Manufacturer catalogues

Facts about commercial products (families, current range, breaking capacity, standards) that the low-voltage modules may
offer as options. Origin: EPC-291 `catalogs/manufacturers` (see `docs/migration/EPC-291-ledger.json`).

- One folder per manufacturer: `manufacturer.json` plus one file per category (`breakers.json`, `cables.json`, `cable_trays.json`).
- Facts only, never text copied from a catalogue. Every product has a `source` and a `status`.
- `status: unverified` until someone checks the product against the current catalogue of the maker. Nothing here is a design value.
- Shapes: `schemas/manufacturer.schema.json` and `schemas/product-file.schema.json`.
