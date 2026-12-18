# Adding a module

Create `src/lvharness/modules/<name>/` (or a folder in a plugin directory listed in `project.json`).

| File | Content |
|---|---|
| `manifest.json` | `id`, `version`, `title`, `entry_point`, `template`, `requires`, `publishes` |
| `template.es.md`, `template.en.md` | wording and `@@MARKERS@@`, no data |
| `parameters.py` | validated immutable parameters |
| `domain.py` | pure calculation |
| `presenter.py` | marker texts |
| `record.py` | calculation record |
| `module.py` | subclass of `lvharness.core.module.Module` |

Then add `projects/<project>/inputs/<id>.json`, list the id in `project.json`, put static images in
`projects/<project>/assets/<id>/`, write unit tests and golden files, and document its inputs in the module README.

The published outputs must match `publishes` exactly.

## Template structure
Introduction, design data, general methodology, calculation, results, conclusions, references and annexes, in that
order; extra sections may sit between them. Captions use the Word style `Anexo`. Both languages. Checked by
`tests/unit/test_templates.py`.

## Outputs without a method
List in `may_omit` an output the module leaves unpublished when it has no method for it, instead of publishing a
placeholder. Modules that require it are skipped with that reason.

## Wording that follows the installation
A module may ship `installation.<language>.json`: for a dimension of the installation (`connection`, `country`), the
clauses of each value, marked in the template as `@@CLAUSE_<NAME>@@`. `undeclared` names the option of a project that
does not describe its installation; `fallback` the generic option used, and reported as open, for any other value.
Clauses given in the project inputs replace them.

## Loops and extra documents
A line holding `@@<NAME>_LOOP_START@@ ... @@<NAME>_LOOP_END@@` is written once per row of the marker value
`<NAME>_LOOP` (a list of mappings whose keys are the markers of the line); no rows removes the line. A module that
writes more than its report (one document per board, ...) returns `core.module.Document` objects from `documents()`:
each is rendered from `template-<name>.<language>.md` of the module and saved under `documents/` of its build, and a
simulation or a publish puts them beside the report. See `modules/board_documents`.
