"""Reports of a project with invented data say so, so that no figure passes as a validated result."""
import re

FRONT_MATTER = re.compile(r"---\r?\n.*?\r?\n---\r?\n", re.S)

NOTICE = {"es": "Datos de entrada inventados a modo de ejemplo: ningún resultado de este documento es aplicable.",
          "en": "Invented input data, for example only: no result of this document is applicable."}


def mark(project, report, language):
    """The report and the open matters that the invented data adds."""
    if not project.synthetic_data:
        return report, []
    head, body = _front_matter(report)
    return f"{head}> **{NOTICE[language]}**\n\n{body}", [NOTICE[language]]


def _front_matter(report):
    """A leading YAML block (``---`` ... ``---``) stays first, as a document converter expects it."""
    found = FRONT_MATTER.match(report)
    return (found.group(0), report[found.end():]) if found else ("", report)
