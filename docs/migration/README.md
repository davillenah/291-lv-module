# Migration ledger from EPC-291

`EPC-291-ledger.json` lists every electrical file of the source project with its SHA-256 hash and what became of it, so a
file is reviewed once and never twice. Nothing in `src/` or `tests/` reads the source project (rule 22): the ledger is a
record, not an input.

| Status | Meaning |
|---|---|
| `migrated` | copied once and adapted: norm data in `knowledge/standards`, in English, pending review |
| `reimplemented` | the method was rewritten in this structure (`shared/`, `modules/`) |
| `partial` | part of the method is here; the `note` says what is missing |
| `pending` | not migrated yet; it is on the backlog |
| `other-harness` | belongs to another harness of the family (`destination` names it) |
| `not-applicable` | a shim, or replaced by the engine of this harness |

When a source file changes, its hash changes: the entry must be reviewed again. When a `pending` or `partial` entry is
done, change its status and destination in the same change that ports it (`CHG` row in the backlog).

Scope of the ledger: the whole `harness/` folder of the source project, text files only (`.py .json .md .csv .yaml .xlsx`): normative
data, calculation, drawing and BIM engines, catalogues, schemas, configuration, knowledge, documentation, tests and tools. Examples and
reference cases of the source are not listed. PDFs, drawings, images, golden files and project data are never copied. The folders
`dist/`, `tmp/` and `projects/` of the source are build output or project data and are not part of the ledger.
