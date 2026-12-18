"""Strict marker substitution. Templates are only ever read."""
import re

from lvharness.core.errors import TemplateError

MARKER = re.compile(r"@@(\w+)@@")
# a line holding @@<NAME>_LOOP_START@@ ... @@<NAME>_LOOP_END@@ is written once per row of the value <NAME>_LOOP
LOOP = re.compile(r"^(?P<line>.*?@@(?P<name>\w+)_LOOP_START@@.*?@@(?P=name)_LOOP_END@@.*)$", re.M)


def markers_in(text):
    """Names of the markers present in a template."""
    return set(MARKER.findall(text))


def _rows(match, values):
    """The line of a loop, once per row; the row values come before the values of the document."""
    name = match.group("name")
    rows = values.get(f"{name}_LOOP")
    if not isinstance(rows, (list, tuple)):
        raise TemplateError(f"template loop {name}: the value {name}_LOOP must be a list of rows")
    line = re.sub(rf"@@{name}_LOOP_START@@ ?| ?@@{name}_LOOP_END@@", "", match.group("line"))
    written = []
    for row in rows:
        merged = {**values, **row}
        missing = sorted(markers_in(line) - set(merged))
        if missing:
            raise TemplateError(f"template loop {name}: row markers without a value: " + ", ".join(missing))
        written.append(MARKER.sub(lambda m: str(merged[m.group(1)]), line))
    return "\n".join(written)


def render(template, values):
    """Replace every marker. Fails, listing them, if any marker has no value.

    Line endings of the template are preserved. Values without a marker are allowed, so that
    the owner of a template can remove content without touching any code. Loop lines are expanded first;
    an empty list of rows removes the line.
    """
    newline = "\r\n" if "\r\n" in template else "\n"
    template = LOOP.sub(lambda match: _rows(match, values), template.replace("\r\n", "\n"))
    missing = sorted(markers_in(template) - set(values))
    if missing:
        raise TemplateError("template markers without a value: " + ", ".join(missing))
    text = MARKER.sub(lambda match: str(values[match.group(1)]), template)
    return text.replace("\n", newline)
