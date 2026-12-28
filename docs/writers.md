# Language writers

<!-- agent-hint
covers: the module, the data files and the functions of each of the 40 writers, the shared writers and the format of the res/ files
source: ovos_date_parser/__init__.py, ovos_date_parser/common.py, ovos_date_parser/dates_az.py, ovos_date_parser/dates_fy.py, ovos_date_parser/_delegate.py, ovos_date_parser/res/
generated: no
verify: python3 docs/check_examples.py
see: how-it-works.md, api.md, languages.md, delegating-writers.md
-->

This page names the code and the data that write each language. Read it when you need the writer of one language or the format of a `res/` data file.

The top-level `nice_*` functions choose the writer. [Delegated writers](delegating-writers.md) says which calls chronologia answers before the code below.

## The writer of each language

A language can have a module `dates_<code>.py`, a folder `res/<code>/` of data, or both. `an` has neither: chronologia, `_delegate.py` and `__init__.py` write it.

The priority languages come first. Hindi, Bengali and Marwari have no writer.

| Code | Language | Module | Data in `res/` | Functions of the module |
|---|---|---|---|---|
| `pt` | Portuguese | none | `date_words.json` | none |
| `es` | Spanish | none | `date_words.json` | none |
| `fr` | French | none | `date_time.json`, `date_words.json` | none |
| `it` | Italian | none | `date_time.json`, `date_words.json` | none |
| `de` | German | none | `date_time.json`, `date_words.json` | none |
| `nl` | Dutch | none | `date_time.json`, `date_words.json` | none |
| `da` | Danish | none | `date_time.json`, `date_words.json` | none |
| `kab` | Kabyle | none | `date_time.json`, `date_words.json` | none |
| `an` | Aragonese | none | none | none |
| `ar` | Arabic | none | `date_time.json`, `date_words.json` | none |
| `ast` | Asturian | none | `date_words.json` | none |
| `az` | Azerbaijani | `dates_az.py` | `date_time.json`, `date_words.json` | `nice_duration_az`, `nice_time_az` |
| `bg` | Bulgarian | `dates_bg.py` | `date_time.json`, `date_words.json` | `nice_time_bg` |
| `bs` | Bosnian | none | `date_time.json`, `date_words.json` | none |
| `ca` | Catalan | none | `date_time.json`, `date_words.json` | none |
| `cs` | Czech | none | `date_time.json`, `date_words.json` | none |
| `el` | Greek | `dates_el.py` | `date_words.json` | `nice_date_el`, `nice_date_time_el`, `nice_day_el`, `nice_month_el`, `nice_time_el`, `nice_weekday_el`, `nice_year_el` |
| `en` | English | none | `date_time.json`, `date_words.json` | none |
| `et` | Estonian | `dates_et.py` | `date_time.json`, `date_words.json` | `nice_time_et`, `nice_year_et` |
| `eu` | Basque | none | `date_time.json`, `date_words.json` | none |
| `fa` | Persian | `dates_fa.py` | `date_time.json`, `date_words.json` | `nice_time_fa` |
| `fi` | Finnish | `dates_fi.py` | `date_time.json`, `date_words.json` | `nice_time_fi`, `nice_year_fi` |
| `fy` | Western Frisian | `dates_fy.py` | none | `nice_date_fy`, `nice_date_time_fy`, `nice_day_fy`, `nice_month_fy`, `nice_part_of_day_fy`, `nice_time_fy`, `nice_weekday_fy`, `nice_year_fy` |
| `gl` | Galician | none | `date_words.json` | none |
| `he` | Hebrew | `dates_he.py` | `date_words.json` | `nice_date_he`, `nice_date_time_he`, `nice_day_he`, `nice_month_he`, `nice_time_he`, `nice_weekday_he`, `nice_year_he` |
| `hr` | Croatian | `dates_hr.py` | `date_time.json`, `date_words.json` | `nice_time_hr` |
| `hu` | Hungarian | `dates_hu.py` | `date_time.json`, `date_words.json` | `nice_time_hu` |
| `id` | Indonesian | none | `date_words.json` | none |
| `ms` | Malay | none | `date_words.json` | none |
| `nb` | Norwegian Bokmål | none | `date_time.json`, `date_words.json` | none |
| `nn` | Norwegian Nynorsk | none | `date_time.json`, `date_words.json` | none |
| `oc` | Occitan | none | `date_words.json` | none |
| `pl` | Polish | none | `date_time.json`, `date_words.json` | none |
| `ro` | Romanian | none | `date_time.json`, `date_words.json` | none |
| `ru` | Russian | none | `date_time.json`, `date_words.json` | none |
| `sk` | Slovak | `dates_sk.py` | `date_time.json`, `date_words.json` | `nice_time_sk` |
| `sl` | Slovenian | `dates_sl.py` | `date_time.json`, `date_words.json` | `nice_time_sl` |
| `sv` | Swedish | none | `date_time.json`, `date_words.json` | none |
| `tr` | Turkish | none | `date_time.json`, `date_words.json` | none |
| `uk` | Ukrainian | none | `date_time.json`, `date_words.json` | none |

## Module functions

A function of a language module takes no language code. `nice_time_<code>(dt, speech=True, use_24hour=False, use_ampm=False)` writes a time. The functions of `bg`, `hr` and `sk` also take `variant`. In `nice_time_bg` and `nice_time_sk`, the default of `use_24hour` is `True`. The top-level `nice_time` passes `False` unless you say otherwise.

The other functions of the module families are `nice_date_<code>`, `nice_date_time_<code>`, `nice_day_<code>`, `nice_weekday_<code>`, `nice_month_<code>` and `nice_year_<code>`. `el`, `fy` and `he` have each of them. `nice_duration_az` writes Azerbaijani durations. `nice_part_of_day_fy` gives the Western Frisian word for the part of the day, with a space before it.

Catalan and Basque clocks are in `_delegate.py`. The default Catalan register takes chronologia for the 12-hour minutes 1 to 14, except with a day period in the hours 13, 14, 21 and 22. The other cases and the other registers keep their own rules.

```python
from datetime import datetime
from ovos_date_parser import TimeVariantCA, nice_time

nice_time(datetime(2024, 3, 5, 9, 15), "ca", variant=TimeVariantCA.BELL)   # 'un quart de deu del matí'
```

Basque takes from chronologia the year, the date with a year from 1 to 9999, and the 24-hour clock except the hours 0 and 2. `nice_date_time` gives the time in the inessive case.

## The shared writers

- `nice_duration_generic(lang, duration, speech=True)` writes a duration from number words and the unit words in `res/<code>/date_words.json`.
- `nice_relative_time_generic(lang, when, relative_to)` writes a relative time from the same file.
- `date_time_format`, an instance of `DateTimeFormat`, writes the date, the date and time, and the year from `res/<code>/date_time.json`. Call `date_time_format.cache(lang)` for a language before you use its methods.

`writer_lang(lang)` gives the writer language of a tag, or `None`. `primary_language(lang)` gives the language subtag in canonical form. The package exports both.

## The data files

`res/<code>/date_time.json` holds these sections.

| Section | Holds |
|---|---|
| `number` | Number words, keyed by the number as a string |
| `weekday` | The weekday names, keyed `"0"` for Monday to `"6"` |
| `month` | The month names, keyed `"1"` to `"12"` |
| `date` | The day-of-month words, keyed `"1"` to `"31"` |
| `decade_format`, `hundreds_format`, `thousand_format` | Numbered rules, each with a `match` regular expression and a `format` template, and a `default` template |
| `year_format` | The same rules for a whole year, with a `bc` marker and, in some languages, an `ad` marker |
| `date_format` | The templates for a full date, a shorter date, today, tomorrow and yesterday |
| `date_time_format` | The template `date_time` that joins a date and a time |

The first rule whose `match` fits the number wins. `cs` and `pl` add `month_format`, the month form inside a date. `nl` also has a `time_format` section.

`res/<code>/date_words.json` holds the unit words of the duration and relative-time writers, and in some languages a word for the present moment under the key `now`. It can also hold plural and agreement rules.

`res/display_time.json` holds the format of the digit clock of `nice_time` with `speech=False`: the hour padding, the AM and PM marks or the day-period words, and a suffix. `null` means the 24-hour clock only. `az` has no entry, and `nice_time_az` writes its digits.

`res/<code>/date_time_test.json` holds cases that tests in `test/` read. Each case gives `datetime_param` and the expected text `assertEqual`.

---
[← Prev](languages.md) · [Home](index.md) · [Next →](delegating-writers.md)
