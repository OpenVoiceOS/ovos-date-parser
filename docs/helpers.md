# Calendar helpers

<!-- agent-hint
covers: the calendar range functions, the season functions, the era and scoped-date scanners, and the names that chronologia defines
source: ovos_date_parser/ranges.py, ovos_date_parser/eras_scan.py, ovos_date_parser/scoped_scan.py, ovos_date_parser/scoped_en.py, ovos_date_parser/astrodate.py, ovos_date_parser/eras.py, test/test_ranges.py
generated: no
verify: python3 docs/check_examples.py
see: api.md, how-it-works.md, languages.md
-->

This page documents the helpers beside the readers and the writers: calendar ranges, seasons, era phrases, scoped dates and the names that chronologia defines. Import the range names from `ovos_date_parser` or from `ovos_date_parser.ranges`.

## Calendar ranges

Each range function returns an inclusive `(start, end)` pair. A decade, a century and a millennium follow the calendar digits: the 1990s are 1990 to 1999.

```python
from datetime import date
from ovos_date_parser import get_week_range, get_month_range, get_week_number

get_week_range(date(2026, 7, 16))    # (date(2026, 7, 13), date(2026, 7, 19))
get_month_range(date(2024, 2, 10))   # (date(2024, 2, 1), date(2024, 2, 29))
get_week_number(date(2026, 1, 1))    # 1
```

| Function | Answer |
|---|---|
| `get_week_range(ref_date)` | Monday to Sunday |
| `get_weekend_range(ref_date)` | The weekend that holds the date or follows it |
| `get_month_range(ref_date)`, `get_year_range(ref_date)` | The month or the year |
| `get_decade_range(ref_date)`, `get_century_range(ref_date)`, `get_millennium_range(ref_date)` | The longer periods |
| `get_week_number(ref_date=None)` | The ISO 8601 week number, for today without a date |

## Seasons

Seasons are meteorological, so they start on the first day of a month. In the north, spring starts on 1 March. In the south, spring starts on 1 September. The enum `Season` has `SPRING`, `SUMMER`, `FALL` (also `AUTUMN`) and `WINTER`. The enum `Hemisphere` has `NORTH` and `SOUTH`, and `NORTH` is the default.

| Function | Answer |
|---|---|
| `date_to_season(ref_date=None, hemisphere=Hemisphere.NORTH)` | The season of a date |
| `season_to_date(season, year=None, hemisphere=Hemisphere.NORTH)` | The first day of the season in a year |
| `next_season_date(season, ref_date=None, hemisphere=Hemisphere.NORTH)` | The next start of the season |
| `last_season_date(season, ref_date=None, hemisphere=Hemisphere.NORTH)` | The last start of the season |
| `get_season_range(ref_date=None, hemisphere=Hemisphere.NORTH)` | The range of the season of a date |

## The Nth unit of a period

`get_date_ordinal(ordinal, ref_date=None, resolution=DateTimeResolution.DAY_OF_MONTH)` gives the date of "the Nth unit of a period". The `resolution` names the unit and the period. An `ordinal` of -1 is the last one.

```python
from datetime import date
from ovos_date_parser import get_date_ordinal, DateTimeResolution

get_date_ordinal(100, date(2026, 7, 16), DateTimeResolution.DAY_OF_YEAR)   # date(2026, 4, 10)
```

## Era phrases

An era phrase names a year of a calendar era, such as "44 BC". `extract_era_date(text, patterns, normalize=None)` returns `(value, remainder, resolution)`, or `None`. The value is a `date`, or an `AstroDate` when a `date` cannot hold it. A Unix time gives a `datetime` in UTC. `load_era_patterns(lang, locale_dir=...)` builds the patterns of a language from `.voc` phrase files.

Six languages have a ready function: `extract_era_date_en`, `extract_era_date_pt`, `extract_era_date_es`, `extract_era_date_fr`, `extract_era_date_de` and `extract_era_date_it`. Their pattern tables are `ERA_PATTERNS_EN`, `ERA_PATTERNS_PT`, `ERA_PATTERNS_ES`, `ERA_PATTERNS_FR`, `ERA_PATTERNS_DE` and `ERA_PATTERNS_IT`.

```python
from ovos_date_parser import extract_era_date_en

extract_era_date_en("caesar died in 44 BC")[0].year   # -43
```

The year of 44 BC is -43, because astronomical year numbers have a year 0.

## Scoped dates

A scoped phrase names a unit in a larger period, such as "the third week of may". `extract_scoped_date(text, vocab, ref_date=None, hemisphere=Hemisphere.NORTH, lang=None)` reads it with a `ScopedVocabulary`, and returns `(date, remainder, resolution)` or `None`. `load_scoped_vocabulary(lang, locale_dir=...)` builds the vocabulary of a language. A named holiday is read only when you pass `lang`.

```python
from datetime import date
from ovos_date_parser import extract_scoped_date, load_scoped_vocabulary

extract_scoped_date("christmas", load_scoped_vocabulary("en"), date(2026, 9, 25), lang="en-US")
# (date(2026, 12, 25), "", DateTimeResolution.DAY)
```

`extract_scoped_date_en(text, ref_date=None, hemisphere=Hemisphere.NORTH)` is the English form, and `SCOPED_VOCAB_EN` is its vocabulary.

The loaders read `.voc` files from `ovos_date_parser/locale/<code>/` for `de`, `es`, `fr`, `it`, `kab` and `pt`. A file there replaces the chronologia file of the same name. chronologia supplies the other files and the other languages.

## Names that chronologia defines

The package exports these chronologia names, and chronologia documents them.

| Name | What it is |
|---|---|
| `AstroDate` | A date and time without a limit on the year |
| `DateSpan` | A start and an end of `AstroDate` values |
| `DateTimeResolution` | The width of a reading, such as a day or a millennium |
| `Era`, `EraCounting`, `ERAS` | The named eras, their counting modes and their table |
| `resolve_era`, `resolve_bp`, `astro_year_range`, `julian_day_to_date` | Era arithmetic |
| `calibrate_c14` | Radiocarbon calibration |
| `civil_add`, `resolve_wall_clock`, `is_leap_year` | Civil calendar arithmetic, a wall clock with time zone rules, and the leap-year test |
| `extract_timespan`, `explain` | The span reader and its parse trace |
| `DAY_PARTS`, `PERIODS`, `TIMELINES` | Tables of day parts, named periods and timelines |

The modules `ovos_date_parser.astrodate`, `calendars`, `cycles`, `eras`, `regnal` and `roman` import further chronologia names.

`BEFORE_PRESENT_EPOCH` belongs to this package. It is 1 January 1950, the date from which a Before-Present year counts.

---
[← Prev](api.md) · [Home](index.md) · [Next →](languages.md)
