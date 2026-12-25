# Getting started

<!-- agent-hint
covers: the path from the install to a date read from text and a time written as words, in five steps
source: ovos_date_parser/__init__.py, test/test_deprecated_readers.py, test/parse_tests/test_parse_en.py, test/format_tests/test_format_en.py, test/test_writer_lang_linguatag.py, test/test_reader_lang.py
generated: no
verify: python3 docs/check_examples.py
see: api.md, languages.md, how-it-works.md
-->

This page takes you from the install to your first date read from text and your first time written as words. Each comment after a `print` shows the value that a test in `test/` asserts.

## Step 1: Install

Make an environment and install the package:

```bash
uv venv
uv pip install --prerelease=allow ovos-date-parser
```

Run each snippet of this page with `.venv/bin/python`.

## Step 2: Read a date from text

`extract_datetime` gives the `datetime` that a phrase names and the words that are left. A phrase such as "tomorrow" counts from `anchorDate`. Pass a fixed anchor to get the same answer on each run.

```python
from datetime import datetime
from ovos_date_parser import extract_datetime

anchor = datetime(2017, 6, 27, 13, 4)
when, rest = extract_datetime("tomorrow", "en", anchorDate=anchor)
print(when, repr(rest))  # 2017-06-28 00:00:00 ''
```

The answer is `None` when the text holds no date or time.

## Step 3: Read a duration from text

`extract_duration` gives a `timedelta` and the words that are left.

```python
from ovos_date_parser import extract_duration

delta, rest = extract_duration("It will take about 2 hours and 30 minutes", "en-us")
print(delta, repr(rest))  # 2:30:00 'It will take about'
```

## Step 4: Write a time and a duration as words

```python
from datetime import datetime
from ovos_date_parser import nice_time, nice_duration

print(nice_time(datetime(2017, 1, 31, 13, 22), "en"))  # one twenty-two
print(nice_duration(61, "en"))  # one minute one second
```

`nice_date`, `nice_date_time` and `nice_year` work the same way. `nice_relative_time` takes the reference time as its second argument and the language as its third argument, `lang`. See the [API reference](api.md#formatting).

## Step 5: Change the language

Each call in the snippets of this page takes a language code as its second argument. The languages that read and the languages that write are two different sets. [Languages](languages.md) lists both.

```python
from datetime import datetime
from ovos_date_parser import extract_datetime, nice_weekday

when, rest = extract_datetime("om tre dager", "no", anchorDate=datetime(2017, 6, 27, 13, 4))
print(when)  # 2017-06-30 13:04:00
print(nice_weekday(datetime(2026, 3, 14), "de"))  # Samstag
```

---
[Home](index.md) · [Next →](how-it-works.md)
