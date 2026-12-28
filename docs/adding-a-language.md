# Adding a language

<!-- agent-hint
covers: the two paths for one more language, reading in chronologia and writing in this package, and the tests
source: ovos_date_parser/__init__.py, ovos_date_parser/common.py, ovos_date_parser/_delegate.py, ovos_date_parser/res/en/, test/test_chronologia_routing.py, test/test_lang_parity.py
generated: no
verify: python3 docs/check_examples.py
see: languages.md, writers.md, delegating-writers.md
-->

A language has two independent paths: reading, which chronologia owns, and writing, which this package owns. Look for the language in the [support table](languages.md#support-table), and do the path that it needs.

## Reading

This package has no reader for a chronologia locale, so the language must exist in chronologia first. Follow [the chronologia guide](https://github.com/TigreGotico/chronologia/blob/dev/docs/adding-a-language.md).

When a chronologia release on PyPI reads the language, make two changes here:

1. Raise the floor of `chronologia` in `pyproject.toml` to that release.
2. Add the code to `CHRONOLOGIA_LOCALES` in `ovos_date_parser/__init__.py`.

The entry gives the language both `extract_datetime` and `extract_duration`. `test/test_chronologia_routing.py` runs over `CHRONOLOGIA_LOCALES`, so it covers that code.

Phrase files that this package adds, such as era phrases and scoped-date phrases, are in `ovos_date_parser/locale/<code>/*.voc`. A file there replaces the chronologia file of the same name.

## Writing

The writer set comes from the files of the package: each module `dates_<code>.py`, and each folder `res/<code>/` with `date_time.json` or `date_words.json`.

1. If `chronologia.spoken` writes the language, delegate the writer. Follow [the delegation steps](delegating-writers.md#to-delegate-language-x).

2. If not, write `nice_time_<code>(dt, speech=True, use_24hour=False, use_ampm=False)` in `ovos_date_parser/dates_<code>.py`. With `speech=False`, give the digit clock. Then add a `code == "<code>"` branch to `nice_time` in `__init__.py`. Without the branch, `nice_time` raises `NotImplementedError`.

3. Add the date family in one of two ways:
   - Write `ovos_date_parser/res/<code>/date_time.json`. `DateTimeFormat` reads it for `nice_date`, `nice_date_time`, `nice_day`, `nice_weekday`, `nice_month` and `nice_year`. Copy `res/en/date_time.json` and translate it. The loader needs the keys `decade_format`, `hundreds_format`, `thousand_format` and `year_format`.
   - Or write `nice_date_<code>`, `nice_date_time_<code>`, `nice_day_<code>`, `nice_weekday_<code>`, `nice_month_<code>` and `nice_year_<code>`, and add a branch to each matching function in `__init__.py`, as for `he`.

4. Write `ovos_date_parser/res/<code>/date_words.json` with the keys of `res/en/date_words.json`: `second`, `seconds`, `minute`, `minutes`, `hour`, `hours`, `day`, `days` and `now`. `nice_duration` and `nice_relative_time` read it. Without `now`, `nice_relative_time` raises `KeyError` for an instant at or before the reference.

5. Number words come from [ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser). Add the language there first when it does not have them.

Put the source of each word beside its table, as the Basque clock in `_delegate.py` does.

## Tests

Put writer tests in `test/format_tests/test_format_<code>.py` or `test/test_dates_<code>.py`. Cover:

- `nice_time` for the minutes 00, 15, 30 and 45, with and without `use_24hour` and `use_ampm`
- `nice_date` with a reference date: today, tomorrow and yesterday
- `nice_duration` and `nice_relative_time`, also for a past instant
- a `NotImplementedError` check for each form that the language does not write

Take each expected string from a source, not from the output of the code. A reader test belongs in chronologia.

Add the code to the last `LANGS` list in `test/test_lang_parity.py` when the language writes each function. Then add its row to the tables in [Languages](languages.md) and [Language writers](writers.md), and run `python3 docs/check_examples.py`.

---
[← Prev](delegating-writers.md) · [Home](index.md) · [Next →](migration.md)
