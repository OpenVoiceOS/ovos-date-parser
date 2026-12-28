"""The examples of docs/migration.md run, the page names each documented function, and the import warns with its address."""
import contextlib
import doctest
import io
import re
import subprocess
import sys
from pathlib import Path

import ovos_date_parser

DOCS = Path(__file__).resolve().parent.parent / "docs"
PAGE = (DOCS / "migration.md").read_text(encoding="utf-8")


def test_the_examples_give_the_output_they_show():
    test = doctest.DocTestParser().get_doctest(re.sub(r"^```.*\n", "", PAGE, flags=re.M), {}, "migration.md", None, 0)
    out = io.StringIO()
    runner = doctest.DocTestRunner()
    with contextlib.redirect_stdout(out):
        runner.run(test)
    assert runner.tries > 50
    assert runner.failures == 0, out.getvalue()


def test_the_page_names_each_documented_function():
    documented = set()
    for page in ("api.md", "helpers.md"):
        text = (DOCS / page).read_text(encoding="utf-8")
        documented |= {name for name in re.findall(r"`(\w+)(?:\([^`]*\))?`", text)
                       if callable(getattr(ovos_date_parser, name, None)) and name.islower()}
    assert {"nice_time", "extract_datetime", "get_week_range"} <= documented
    named = set(re.findall(r"\w+", PAGE))
    assert sorted(documented - named) == []


def test_the_import_warns_with_the_address_of_the_page():
    probe = subprocess.run([sys.executable, "-W", "always::DeprecationWarning", "-c", "import ovos_date_parser"],
                           capture_output=True, text=True, check=True)
    lines = [line for line in probe.stderr.splitlines() if "ovos-date-parser is deprecated" in line]
    assert len(lines) == 1
    assert lines[0].startswith("<string>:1: DeprecationWarning")
    assert lines[0].endswith("ovos-date-parser/blob/dev/docs/migration.md")
