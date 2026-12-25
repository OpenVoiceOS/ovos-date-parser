"""Compare the tables and the example outputs of the docs with the source.

    python3 docs/check_examples.py

It reads the source and the tests as text and as syntax trees. It never
imports the package, so it needs Python only. It exits 1 on a difference.

Each comment line of a ``python`` block is an expected output. It needs a row
in ``PINS`` that names the test assertion with the same value.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_date_parser"
PAGES = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md"))]
TEXT = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in PAGES}
MODULES = {p.stem: ast.parse(p.read_text(encoding="utf-8")) for p in PKG.glob("*.py")}

errors = []
counts = {}


def check(label, ok, detail=""):
    counts[label] = counts.get(label, 0) + 1
    if not ok:
        errors.append(f"{label}: {detail}")


def same(label, documented, source):
    check(label, documented == source,
          f"only in docs {sorted(set(documented) - set(source), key=str)}, "
          f"only in source {sorted(set(source) - set(documented), key=str)}"
          if isinstance(documented, (set, dict)) else f"docs {documented!r}, source {source!r}")


def assigned(module, name):
    """The value node of the module-level assignment of ``name``."""
    for node in MODULES[module].body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            found = node.value
    return found


def literal_set(node):
    """A set built from literals, names of the module, ``|`` and ``-``."""
    if isinstance(node, ast.Call):
        return literal_set(node.args[0])
    if isinstance(node, ast.BinOp):
        left, right = literal_set(node.left), literal_set(node.right)
        return left | right if isinstance(node.op, ast.BitOr) else left - right
    if isinstance(node, ast.Name):
        return literal_set(assigned("_delegate", node.id))
    return set(ast.literal_eval(node))


def table(page, header):
    """The rows of the table of ``page`` whose first header cell is ``header``."""
    lines = TEXT[page].splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"| {header} |"))
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split(" | ")])
    return rows


def ticks(cell):
    return set(re.findall(r"`([^`]+)`", cell))


# --- the sets of the package ---------------------------------------------
READERS = literal_set(assigned("__init__", "CHRONOLOGIA_LOCALES"))
RES = {p.name: {f.name for f in p.iterdir()} for p in (PKG / "res").iterdir() if p.is_dir()}
DATE_TIME = {code for code, files in RES.items() if "date_time.json" in files}
DATE_WORDS = {code for code, files in RES.items() if "date_words.json" in files}
DATES = {name.removeprefix("dates_") for name in MODULES if name.startswith("dates_")}
# common.py adds "an" by name to the codes that the files give
extra = assigned("common", "_WRITER_LANGS").args[0].right
WRITERS = DATES | DATE_TIME | DATE_WORDS | set(ast.literal_eval(extra))
DELEGATED_NODE = assigned("_delegate", "DELEGATED")
DELEGATED = {key.value: literal_set(value) for key, value in zip(DELEGATED_NODE.keys, DELEGATED_NODE.values)}


def branches(function):
    """The language codes that ``function`` of ``__init__`` compares ``code`` with."""
    node = next(n for n in MODULES["__init__"].body if isinstance(n, ast.FunctionDef) and n.name == function)
    codes = set()
    for compare in ast.walk(node):
        if isinstance(compare, ast.Compare) and getattr(compare.left, "id", None) == "code":
            value = ast.literal_eval(compare.comparators[0])
            codes |= {value} if isinstance(value, str) else set(value)
    return codes


# --- counts ----------------------------------------------------------------
for page, pattern, value in [
        ("README.md", r"reads (\d+) locales", len(READERS)),
        ("README.md", r"writes (\d+) languages", len(WRITERS)),
        ("docs/index.md", r"in (\d+) locales", len(READERS)),
        ("docs/index.md", r"in (\d+) languages", len(WRITERS)),
        ("docs/index.md", r"of the (\d+) writers", len(WRITERS))]:
    same(f"{page} count", [int(n) for n in re.findall(pattern, TEXT[page])], [value])

# --- support table ---------------------------------------------------------
dated = DATE_TIME | branches("nice_date") | {key.split("-")[0] for key in DELEGATED["date"]}
rows = table("docs/languages.md", "Code")
seen = set()
for code, _, reads, writes, spoken in rows:
    base = code.split("-")[0]
    seen.add(base)
    same(f"languages.md reads {code}", reads, "yes" if base in READERS else "closest locale")
    if base not in WRITERS:
        expected = "none"
    elif base not in DATE_WORDS:
        expected = "no duration, no relative time"
    elif base not in dated:
        expected = "no date, no date and time, no year"
    else:
        expected = "all"
    same(f"languages.md writes {code}", writes, expected)
    same(f"languages.md spoken {code}", spoken, "yes" if base in {"nl", "it", "pt"} else "no")
same("languages.md codes", seen, READERS | WRITERS)

NO_NOW = {code for code in DATE_WORDS
          if "now" not in json.loads((PKG / "res" / code / "date_words.json").read_text(encoding="utf-8"))}
line = next(l for l in TEXT["docs/languages.md"].splitlines() if "raises `KeyError`" in l)
same("languages.md KeyError codes", ticks(line.split(" in ", 1)[1].split(". See")[0]), NO_NOW)

# --- writer table ----------------------------------------------------------
rows = table("docs/writers.md", "Code")
same("writers.md codes", {ticks(r[0]).pop() for r in rows}, WRITERS)
for code, _, module, data, functions in rows:
    code = code.strip("`")
    same(f"writers.md module {code}", ticks(module), {f"dates_{code}.py"} if code in DATES else set())
    same(f"writers.md data {code}", ticks(data),
         RES.get(code, set()) & {"date_time.json", "date_words.json"})
    same(f"writers.md functions {code}", ticks(functions),
         {n.name for n in MODULES[f"dates_{code}"].body
          if isinstance(n, ast.FunctionDef) and n.name.startswith("nice_")} if code in DATES else set())

same("adding-a-language.md date_words keys",
     ticks(next(l for l in TEXT["docs/adding-a-language.md"].splitlines() if "with the keys of" in l)
           .split("date_words.json`: ")[1].split(". `nice_duration`")[0]),
     set(json.loads((PKG / "res" / "en" / "date_words.json").read_text(encoding="utf-8"))))

# --- delegated table -------------------------------------------------------
clock = DELEGATED["time_phrase"]
for shape in ("time_24h", "time_24h_hour", "time_period"):
    same(f"DELEGATED {shape} equals time_phrase", DELEGATED[shape], clock)
documented = {"Clock": set(), "time_clock": set(), "date": set(), "year": set()}
for row in table("docs/delegating-writers.md", "Language"):
    for column, cell in zip(documented, row[1:]):
        documented[column] |= ticks(cell)
for column, shape in [("Clock", "time_phrase"), ("time_clock", "time_clock"), ("date", "date"), ("year", "year")]:
    same(f"delegating-writers.md {column}", documented[column], DELEGATED[shape])

# --- API names -------------------------------------------------------------
members = {t.id for n in ast.walk(MODULES["duration"]) if isinstance(n, ast.ClassDef)
           and n.name == "DurationResolution" for a in n.body if isinstance(a, ast.Assign) for t in a.targets}
listed = set()
for row in table("docs/api.md", "`DurationResolution` member"):
    listed |= ticks(row[0])
same("api.md DurationResolution", listed, members)

blocks = re.findall(r"^```text\n(.*?)^```", TEXT["docs/api.md"], re.S | re.M)
for block, name in zip(blocks, ("_DATETIME_READER_LANGS", "_DURATION_READER_LANGS")):
    same(f"api.md {name}", set(block.split()), literal_set(assigned("__init__", name)))
same("api.md reader lists", len(blocks), 2)


def signature(node):
    """The parameters of ``node`` as the docs write them."""
    args = node.args
    defaults = [None] * (len(args.args) - len(args.defaults)) + args.defaults
    out = [a.arg if d is None else f"{a.arg}={ast.unparse(d)}" for a, d in zip(args.args, defaults)]
    if args.kwonlyargs:
        out.append("*")
        out += [a.arg if d is None else f"{a.arg}={ast.unparse(d)}"
                for a, d in zip(args.kwonlyargs, args.kw_defaults)]
    return [part.replace("'", '"') for part in out]


FUNCTIONS = {n.name: n for tree in MODULES.values() for n in tree.body if isinstance(n, ast.FunctionDef)}
# the names that ``__init__`` imports from chronologia and the modules
EXPORTED = {a.asname or a.name for n in MODULES["__init__"].body if isinstance(n, ast.ImportFrom) for a in n.names}
SIGNATURE_PAGES = {"docs/api.md", "docs/helpers.md", "docs/writers.md"}
for page, text in TEXT.items():
    for span in re.findall(r"`([^`\n]+)`", text):
        name = re.match(r"(?:holidays\.)?((?:extract|nice|get|spoken|holiday|convert|load)_\w+)(\(.*\))?$", span)
        if not name:
            continue
        function, params = name.group(1), name.group(2)
        if function.endswith("_"):  # extract_datetime_<code> and the like
            continue
        check("function names", function in FUNCTIONS or function in EXPORTED,
              f"{page}: {function} is not a function of the package")
        is_signature = page in SIGNATURE_PAGES and params and ("=" in params or f"### `{span}`" in text)
        if is_signature and function in FUNCTIONS:
            written = [part.strip().replace("'", '"') for part in params[1:-1].split(",")]
            real = signature(FUNCTIONS[function])
            written = [real[i] if w.endswith("=...") and i < len(real) and real[i].startswith(w[:-3]) else w
                       for i, w in enumerate(written)]
            same(f"{page} signature of {function}", written, real)

# --- example outputs -------------------------------------------------------
EN = "test/format_tests/test_format_en.py"
DEPRECATED = "test/test_deprecated_readers.py"
DURATION = "test/parse_tests/test_parse_en.py"
LINGUATAG = "test/test_writer_lang_linguatag.py"
CA = "test/format_tests/test_format_ca.py"
SPAN = "test/format_tests/test_nice_span.py"
RANGES = "test/test_ranges.py"
HOLIDAYS = "test/test_holidays_chronologia.py"
DT_EN = "datetime.datetime(2017, 1, 31, 13, 22, 3, tzinfo=default_timezone())"
DT_CA = "datetime.datetime(2017, 1, 31, 12, 15, 0, tzinfo=default_timezone())"
TOMORROW = ["ANCHOR = datetime(2017, 6, 27, 13, 4)", '"tomorrow"', "[datetime(2017, 6, 28), \"\"]"]
TWO_HOURS = ['"It will take about 2 hours and 30 minutes", lang="en-us")',
             "timedelta(seconds=9000)", '"It will take about"']
ONE_22 = [DT_EN, 'nice_time(dt, "en"), "one twenty-two")']
ONE_MINUTE = ['nice_duration(61, "en"), "one minute one second")']
CHRISTMAS = ['"how many days until christmas", "en-US", REF)', "english[0] == CHRISTMAS",
             'english[1] == "how many days until"', "REF = datetime(2026, 9, 25, 12, 0, 0)",
             "CHRISTMAS = datetime(2026, 12, 25, 0, 0)"]
DE = ["DT = datetime(2026, 3, 14, 16, 16, 7)"]

PINS = {
    "README.md": [
        ("# 2017-06-28 00:00:00 ''", DEPRECATED, TOMORROW),
        ("# 2:30:00 'It will take about'", DURATION, TWO_HOURS),
        ('"en"))  # one twenty-two', EN, ONE_22),
        ('nice_duration(61, "en"))  # one minute one second', EN, ONE_MINUTE),
    ],
    "docs/getting-started.md": [
        ("# 2017-06-28 00:00:00 ''", DEPRECATED, TOMORROW),
        ("# 2:30:00 'It will take about'", DURATION, TWO_HOURS),
        ('"en"))  # one twenty-two', EN, ONE_22),
        ('nice_duration(61, "en"))  # one minute one second', EN, ONE_MINUTE),
        ("print(when)  # 2017-06-30 13:04:00", "test/test_reader_lang.py",
         ['"om tre dager", "no", anchorDate=ANCHOR)', "found[0] == datetime(2017, 6, 30, 13, 4)"]),
        ('"de"))  # Samstag', LINGUATAG, DE + ['nice_weekday(DT, tag) == "Samstag"']),
    ],
    "docs/api.md": [
        ('datetime(2017, 6, 27, 13, 4))  # [datetime(2017, 6, 28), ""]', DEPRECATED, TOMORROW),
        ('# 2026-12-25, "how many days until"', HOLIDAYS, CHRISTMAS),
        ('# 9000 seconds, "It will take about"', DURATION, TWO_HOURS),
        ('# 5 minutes, "set a timer <d>"', "test/test_chronologia_duration_routing.py",
         ['"set a timer for 5 minutes"', 'replace_token="<d>"', 'timedelta(minutes=5), "set a timer <d>"']),
        ("# ['next friday at 5 pm', 'friday at 5 pm']", "test/test_datetime_spans.py",
         ["ANCHOR = datetime(2026, 3, 11, 10, 0, tzinfo=UTC)", '[("next friday at 5 pm", dt(2026, 3, 13, 17, 0)),']),
        ('nice_time(dt, "en")                                   # \'one twenty-two\'', EN, ONE_22),
        ("# '1:22'", EN, ['nice_time(dt, "en", speech=False), "1:22")']),
        ("# '13:22'", EN, ['nice_time(dt, "en", speech=False, use_24hour=True), "13:22")']),
        ("# 'thirteen twenty-two'", EN, ['use_24hour=True, use_ampm=False), "thirteen twenty-two")']),
        ("# 'les dotze i quinze'", CA, [DT_CA, '"les dotze i quinze")']),
        ("# 'les dotze i quart'", CA, ["variant=TimeVariantCA.SPANISH_LIKE), \"les dotze i quart\")"]),
        ('# "un quart d\'una de la tarda"', CA, ['variant=TimeVariantCA.BELL), "un quart d\'una de la tarda")']),
        ("# 'march twelfth, twenty twenty four'", "test/test_nice_date_region_tag.py",
         ["DT = datetime(2024, 3, 12, 14, 30)", '"march twelfth, twenty twenty four"']),
        ("# 'Donnerstag, achtundzwanzigster März zweitausendvierundzwanzig um halb vier'",
         "test/test_de_chronologia_delegation.py",
         ['nice_date_time(datetime(2024, 3, 28, 15, 30), "de-DE", datetime(2025, 1, 1))', '"um halb vier"']),
        ("# '14 März'", LINGUATAG, DE + ['nice_day(DT, tag) == "14 März"']),
        ("# 'März'", LINGUATAG, ['nice_month(DT, tag) == "März"']),
        ("# 'Samstag'", LINGUATAG, ['nice_weekday(DT, tag) == "Samstag"']),
        ("# 'twenty twenty four'", "test/test_nice_date_region_tag.py",
         ['nice_year(DT, "en-US"), "twenty twenty four")']),
        ("# 'one minute one second'", EN, ONE_MINUTE),
        ("# '1:23:20'", EN, ['nice_duration(5000, "en", speech=False), "1:23:20")']),
        ("# 'dois dias'", LINGUATAG, ["NOW = datetime(2026, 3, 10, 9, 0)", '== "dois dias"']),
        ("# 'July 21st, 2026'", SPAN, ['AstroDate(2026, 7, 21), AstroDate(2026, 7, 22)), "July 21st, 2026"']),
        ("# 'the 19th century'", SPAN, ['AstroDate(1800, 1, 1), AstroDate(1900, 1, 1)), "the 19th century"']),
        ("# {'date_string': '31/10/2022', 'time_string': '13:30 uhr', 'month_string': 'Oktober',",
         "test/format_tests/test_format_de.py",
         ['"date_string": "31/10/2022", "time_string": "13:30 uhr", "month_string": "Oktober",']),
        ("#  'day_string': '31', 'year_string': '2022', 'weekday_string': 'Montag'}",
         "test/format_tests/test_format_de.py",
         ['"day_string": "31", "year_string": "2022", "weekday_string": "Montag"']),
        ("# 'acht uur zeventien'", "test/test_spoken_nl.py", ['((8, 17), {}, "acht uur zeventien")']),
        ("# 'tweeduizend twintig'", "test/test_spoken_nl.py", ['(2020, "tweeduizend twintig")']),
        ("# 'primo maggio'", "test/test_spoken_it.py", ['(dict(day=1, month=5), "primo maggio")']),
        ("# 'doze de março de dois mil e vinte e quatro'", "test/test_spoken_pt.py",
         ['("pt-PT", dict(day=12, month=3, year=2024), "doze de março de dois mil e vinte e quatro")']),
    ],
    "docs/helpers.md": [
        ("# (date(2026, 7, 13), date(2026, 7, 19))", RANGES,
         ["get_week_range(date(2026, 7, 16)), (date(2026, 7, 13), date(2026, 7, 19)))"]),
        ("# (date(2024, 2, 1), date(2024, 2, 29))", RANGES,
         ["get_month_range(date(2024, 2, 10)), (date(2024, 2, 1), date(2024, 2, 29)))"]),
        ("get_week_number(date(2026, 1, 1))    # 1", RANGES, ["get_week_number(date(2026, 1, 1)), 1)"]),
        ("# date(2026, 4, 10)", RANGES,
         ["get_date_ordinal(100, ref, DateTimeResolution.DAY_OF_YEAR), date(2026, 4, 10))"]),
        ("# -43", "test/test_import_side_effects.py",
         ['extract_era_date_en("caesar died in 44 BC")', 'self.probe["era_year"], -43)']),
        ('# (date(2026, 12, 25), "", DateTimeResolution.DAY)', HOLIDAYS,
         ['extract_scoped_date("christmas", load_scoped_vocabulary("en"), REF.date(), lang="en-US")',
          '(date(2026, 12, 25), "", DateTimeResolution.DAY)']),
    ],
    "docs/languages.md": [
        ("# 'huit heures moins vingt'", "test/format_tests/test_format_fr.py",
         ['nice_time(dt, lang="fr-fr"), "huit heures moins vingt")']),
        ("# 'una ora e un quart'", "test/format_tests/test_format_oc.py",
         ['datetime(2023, 6, 5, 13, 15), "oc"), "una ora e un quart")']),
        ("# 'cinc oras e mièja'", "test/format_tests/test_format_oc.py", ['"cinc oras e mièja")']),
        ("# 'opt și un sfert'", "test/format_tests/test_format_ro.py",
         ['datetime(2023, 6, 5, 8, 15), "ro"), "opt și un sfert")']),
        ("# 'les ocho menos cuartu'", "test/format_tests/test_format_ast.py",
         ['datetime(2023, 6, 5, 7, 45), "ast", use_24hour=False), "les ocho menos cuartu")']),
        ("# 'to tusen og tjueen'", "test/test_dates_nb.py",
         ['nice_year(datetime(2021, 1, 1), "nb"), "to tusen og tjueen")']),
        ("# 'nitten hundre og åttifire'", "test/test_dates_nb.py",
         ['nice_year(datetime(1984, 1, 1), "nb"), "nitten hundre og åttifire")']),
    ],
    "docs/writers.md": [
        ("# 'un quart de deu del matí'", "test/test_ca_delegated.py",
         ['(TimeVariantCA.BELL, 9, 15, "un quart de deu del matí")']),
    ],
}


def flat(text):
    """``text`` on one line, so that a wrapped assertion compares."""
    return re.sub(r"([(\[{]) ", r"\1", " ".join(text.split()))


TESTS = {}
for page, text in TEXT.items():
    pins = PINS.get(page, [])
    outputs = [line for block in re.findall(r"^```python\n(.*?)^```", text, re.S | re.M)
               for line in block.splitlines() if "  #" in line or line.startswith("#")]
    for line in outputs:
        check("outputs with a test", any(fragment in line for fragment, _, _ in pins),
              f"{page}: no pin for {line.strip()!r}")
    for fragment, test, expected in pins:
        check("pins on the page", any(fragment in line for line in outputs),
              f"{page}: {fragment!r} is not on the page")
        source = TESTS.setdefault(test, flat((ROOT / test).read_text(encoding="utf-8")))
        for part in expected:
            check("pins in the test", flat(part) in source, f"{test}: {part!r}")

# ---------------------------------------------------------------------------
groups = {}
for label, number in counts.items():
    group = re.sub(r"^(\S+\.md) .*", r"\1", label).split(" equals")[0]
    groups[group] = groups.get(group, 0) + number
for group, number in groups.items():
    print(f"compared {number}: {group}")
for error in errors:
    print(f"DIFFERENCE {error}")
print(f"{sum(counts.values())} comparisons, {len(errors)} differences")
sys.exit(1 if errors else 0)
