# Move to chronologia

<!-- agent-hint
covers: the chronologia call that replaces each public function of ovos_date_parser, what differs, and the functions with no replacement
source: ovos_date_parser/__init__.py, ovos_date_parser/holidays.py, ovos_date_parser/ranges.py, ovos_date_parser/spoken.py
generated: no
verify: python -m pytest test/test_migration_page.py
see: api.md, helpers.md, ../README.md
-->

This page gives the [chronologia](https://github.com/TigreGotico/chronologia) call for each public function of this package. The package is deprecated: it gets no new languages and no fixes. For numbers, use [numtag](https://github.com/TigreGotico/numtag).

```bash
uv pip install --prerelease=allow "chronologia>=0.87.0a1"
```

The examples on this page run with chronologia 0.87.0a1 and later.

chronologia has two writers. `chronologia.spoken` gives the words that a person says. `chronologia.written` gives digits and names for a screen.

## Each function and its replacement

| This package | chronologia |
|---|---|
| `extract_datetime`, `extract_datetime_<code>` | [`chronologia.extract_timespan`](#read-a-date-or-a-time) |
| `extract_datetime_spans` | [`chronologia.extract_timespans`](#read-each-date-with-its-position) |
| `extract_duration`, `extract_duration_<code>` | [`chronologia.extract_duration`](#read-a-length-of-time) |
| `extract_duration_spans` | [`chronologia.extract_durations`](#read-a-length-of-time) |
| `convert_duration`, `DurationResolution` | arithmetic on the `timedelta`: `length / timedelta(hours=1)` is a number of hours |
| `extract_holiday_date`, `extract_holiday_span` | [`chronologia.extract_candidates`](#read-a-holiday) |
| `holiday_surfaces` | `chronologia.civil_holidays.well_known_surfaces` |
| `extract_era_date`, `extract_era_date_en`, `extract_era_date_pt`, `extract_era_date_es`, `extract_era_date_fr`, `extract_era_date_de`, `extract_era_date_it`, `load_era_patterns` | [`chronologia.extract_timespan`](#read-an-era-or-a-part-of-a-period) |
| `extract_scoped_date`, `extract_scoped_date_en`, `load_scoped_vocabulary` | [`chronologia.extract_timespan`](#read-an-era-or-a-part-of-a-period) |
| `nice_time` | [`chronologia.spoken.spoken_time`](#a-time), and `chronologia.written.written_time` for `speech=False` |
| `nice_date` | [`chronologia.spoken.spoken_date`](#a-date) |
| `nice_date_time` | [`chronologia.spoken.spoken_date_time`](#a-date) |
| `nice_day` | [`chronologia.written.written_date`](#one-part-of-a-date) with `day`, `month` and `width="long"` |
| `nice_weekday`, `nice_month` | [`chronologia.spoken.spoken_date`](#one-part-of-a-date) with `weekday` or `month` |
| `nice_year` | [`chronologia.spoken.spoken_year`](#one-part-of-a-date) |
| `nice_duration` | [`chronologia.spoken.spoken_duration`](#a-length-of-time), and `chronologia.written.written_duration` for `speech=False` |
| `nice_relative_time` | [`chronologia.spoken.spoken_duration`](#a-length-of-time) of the distance |
| `get_date_strings` | [`chronologia.written`](#the-strings-of-a-screen) |
| `spoken_time`, `spoken_date`, `spoken_year` of `ovos_date_parser.spoken` | the functions of the same name in `chronologia.spoken` |
| `AstroDate`, `DateSpan`, `DateTimeResolution`, `Era`, `EraCounting`, `ERAS`, `PERIODS`, `TIMELINES`, `DAY_PARTS`, `resolve_era`, `resolve_bp`, `astro_year_range`, `calibrate_c14`, `civil_add`, `resolve_wall_clock`, `is_leap_year` | the same name in `chronologia` |
| `extract_timespan`, `explain` | the same name in `chronologia` |
| `julian_day_to_date` | the same name in `chronologia.eras` |
| `get_week_range`, `get_weekend_range`, `get_month_range`, `get_year_range`, `get_decade_range`, `get_century_range`, `get_millennium_range`, `get_week_number` | [the standard library](#calendar-ranges) |
| Season functions, `get_date_ordinal`, `nice_span`, `holiday_overrides_engine` | [no replacement](#no-replacement) |

## Read a date or a time

`extract_timespan` returns the span and the text that is left, or `None`.

```python
>>> from datetime import datetime, timedelta
>>> from chronologia import extract_timespan
>>> anchor = datetime(2026, 3, 11, 10, 0)
>>> found = extract_timespan("remind me tomorrow at 5 pm", "en", anchor)
>>> found.span.start_datetime, found.remainder
(datetime.datetime(2026, 3, 12, 17, 0), 'remind me')
>>> extract_timespan("hello", "en", anchor) is None
True

```

- The answer is a span with a start and an exclusive end. "tomorrow" is a whole day, from midnight to midnight. `found.span.start_datetime` is the value that `extract_datetime` gives.
- `start_datetime` is `None` for a year that a `datetime` cannot hold. `found.span.start` has every year.
- Pass the time of the user as the anchor. This package takes the local time of the OpenVoiceOS configuration when a call has no anchor.
- There is no `default_time`. When the span is one day or more, combine its start date with the time that you want.
- A language with no data raises `NotImplementedError`. This package gives the text to dateparser there.
- This package refuses a reading that can have a second sense. chronologia refuses nothing by default. To keep the old behaviour, pass the kinds to refuse:

```python
>>> from chronologia import Reason
>>> found = extract_timespan("remind me tomorrow", "en", anchor, refuse=frozenset(Reason))
>>> found.span.start_datetime
datetime.datetime(2026, 3, 12, 0, 0)

```

## Read each date with its position

```python
>>> from chronologia import extract_timespans
>>> text = "lunch on friday and dinner on monday at 8 pm"
>>> [(m.char_span, m.text, m.span.start_datetime) for m in extract_timespans(text, "en", anchor)]
[((9, 15), 'friday', datetime.datetime(2026, 3, 13, 0, 0)), ((30, 44), 'monday at 8 pm', datetime.datetime(2026, 3, 16, 20, 0))]

```

The mentions do not overlap. `extract_datetime_spans` gives an expression twice, with its framing words and without them ("on friday" and "friday"). A value has the time zone of the anchor, and none when the anchor has none.

## Read a length of time

```python
>>> from chronologia import extract_duration, extract_durations
>>> found = extract_duration("set a timer for 5 minutes", "en")
>>> found.duration, found.remainder
(datetime.timedelta(seconds=300), 'set a timer')
>>> extract_duration("in two months", "en") is None
True
>>> extract_duration("in two months", "en", anchor).duration.days
61
>>> [(m.char_span, m.duration) for m in extract_durations("boil 5 minutes then rest for an hour", "en")]
[((5, 14), datetime.timedelta(seconds=300)), ((29, 36), datetime.timedelta(seconds=3600))]

```

- With no length in the text, the answer is `None`, not a pair with `None`.
- A month and a year have no fixed length. They read only with an anchor, the third argument.
- There is no `replace_token`. Use `char_span` to put a token in the text.
- A language with no data raises `NotImplementedError`.

## Read a holiday

```python
>>> from chronologia import extract_candidates
>>> HOLIDAYS = {"holiday_ref", "holiday_eve", "new_year_ref"}
>>> [c.span.start_datetime.date() for c in extract_candidates("when is christmas", "en", anchor) if c.construction in HOLIDAYS]
[datetime.date(2026, 12, 25)]

```

`extract_timespan` also reads a holiday. Use `chronologia.extract_candidates` when the text must name a holiday and no other date.

## Read an era or a part of a period

`extract_timespan` reads both. It needs no pattern table and no vocabulary.

```python
>>> extract_timespan("44 BC", "en", anchor).span.start.year
-43
>>> week = extract_timespan("the third week of may", "en", anchor).span
>>> week.start_datetime.date(), week.end_datetime.date()
(datetime.date(2026, 5, 18), datetime.date(2026, 5, 25))

```

## A time

```python
>>> from chronologia.spoken import spoken_time
>>> from chronologia.written import written_time
>>> spoken_time("en", 14, 30, clock="12h", style="phrase")
'half past two'
>>> spoken_time("en", 14, 30, clock="12h", style="phrase", period=True)
'half past two in the afternoon'
>>> spoken_time("en", 14, 30, clock="24h")
'fourteen thirty'
>>> written_time("en", 14, 30, clock="24h")
'14:30'
>>> written_time("en", 14, 30, clock="12h")
'2:30 PM'
>>> written_time("en", 14, 30, clock="12h", period=False)
'2:30'

```

| Argument of `nice_time` | Argument in chronologia |
|---|---|
| no argument | `clock="12h", style="phrase"`. For `ca`, `sk`, `hr` and `bg`: `clock="12h"` |
| `use_24hour=True` | `clock="24h"` |
| `use_ampm=True` | `period=True` |
| `speech=False` | `chronologia.written.written_time` with `clock="12h", period=False` |
| `speech=False, use_24hour=True` | `chronologia.written.written_time` with `clock="24h"` |

- Always pass `clock`. The default of `spoken_time` is `"24h"`, and the default of `written_time` is the clock of the language.
- `spoken_time` gives the time with no article: es "dos y media", and this package gives "las dos y media". `standalone=True` gives the form that stands alone, and `at=True` gives the form after "at".

## A date

```python
>>> from chronologia.spoken import spoken_date, spoken_date_time
>>> spoken_date("en", day=12, month=3, year=2024, weekday=1)
'Tuesday March twelfth twenty twenty-four'
>>> spoken_date_time("en", 14, 30, day=12, month=3, year=2024, clock="12h", style="phrase")
'March twelfth twenty twenty-four at half past two'

```

- The functions take numbers, not a `datetime`. `weekday` is `dt.weekday()`, 0 for Monday.
- `spoken_date("en", day=12, month=3, year=2026, now=anchor.date())` gives "tomorrow". The argument `now` gives only the words for yesterday, today and tomorrow. `nice_date` also drops the month and the year that the two dates share. Leave those parts out of the call.
- The letter case and the punctuation differ: `nice_date` gives "tuesday, march twelfth, twenty twenty four".

## One part of a date

```python
>>> from chronologia.spoken import spoken_year
>>> from chronologia.written import written_date
>>> spoken_date("en", weekday=1), spoken_date("en", month=3)
('Tuesday', 'March')
>>> written_date("de", day=12, month=3, width="long")
'12. März'
>>> spoken_year("en", 2024), spoken_year("pt", 44, era="bc")
('twenty twenty-four', 'quarenta e quatro antes de Cristo')

```

`order="DMY"` and `order="MDY"` replace `date_format` in `written_date`. A language with one order for a month name raises `UnsupportedForm` for the other order. Call again without `order`.

## A length of time

```python
>>> from chronologia.spoken import spoken_duration
>>> from chronologia.written import written_duration
>>> spoken_duration("en", 3661)
'one hour one minute one second'
>>> written_duration("en", 5000)
'1:23:20'
>>> spoken_duration("en", 0)
'zero seconds'

```

- `nice_duration` gives an empty string for zero seconds.
- `nice_relative_time` speaks one unit. Round the distance to one unit before the call:

```python
>>> distance = datetime(2026, 3, 13, 10, 20) - anchor
>>> spoken_duration("en", timedelta(days=distance.days))
'two days'

```

## The strings of a screen

| Key of `get_date_strings` | Call |
|---|---|
| `date_string` | `written_date(lang, day=dt.day, month=dt.month, year=dt.year, order="DMY")` |
| `time_string` | `written_time(lang, dt.hour, dt.minute, clock="24h")` |
| `weekday_string` | `written_date(lang, weekday=dt.weekday(), width="long")` |
| `month_string` | `written_date(lang, month=dt.month, width="long")` |
| `day_string`, `year_string` | `str(dt.day)`, `str(dt.year)` |

```python
>>> dt = datetime(2024, 3, 12, 14, 30)
>>> written_date("de", day=dt.day, month=dt.month, year=dt.year, order="DMY"), written_time("de", dt.hour, dt.minute, clock="24h")
('12.03.2024', '14:30')

```

- `chronologia.written` reads no configuration. Pass the date order and the clock of the user.
- The separator and the zero padding are those of the language.

## Calendar ranges

The end of each range here is the last day of the range, as in this package.

```python
>>> from calendar import monthrange
>>> day = anchor.date()
>>> monday = day - timedelta(days=day.weekday())
>>> monday, monday + timedelta(days=6)
(datetime.date(2026, 3, 9), datetime.date(2026, 3, 15))
>>> day.replace(day=1), day.replace(day=monthrange(day.year, day.month)[1])
(datetime.date(2026, 3, 1), datetime.date(2026, 3, 31))
>>> day.isocalendar().week
11
>>> decade = day.year // 10 * 10
>>> decade, decade + 9
(2020, 2029)

```

For a weekend, add 5 and 6 days to the Monday. A century and a millennium follow the decade, with 100 and 1000. For a phrase such as "this week", `extract_timespan` gives the span, with an exclusive end.

## Errors and floors

A language or a form with no data raises `chronologia.spoken.UnsupportedForm`, a `NotImplementedError`. `chronologia.spoken.writes(tag)` tells whether the language has a spoken writer. A caller can fall back to the ISO date:

```python
>>> from chronologia.spoken import UnsupportedForm, writes
>>> def say_date(tag, day):
...     try:
...         return spoken_date(tag, day=day.day, month=day.month, year=day.year)
...     except UnsupportedForm:
...         return day.isoformat()
>>> say_date("en", day), say_date("tlh", day)
('March eleventh twenty twenty-six', '2026-03-11')
>>> writes("en"), writes("tlh")
(True, False)

```

- `chronologia.spoken.spoken_date_time` raises in about half of the languages that this package writes. Then join the date and the time in the sentence of the caller.
- `spoken_time` with `style="phrase"` raises in `uk`. `clock="12h", style="digits", period=True` gives the text of this package.
- Bosnian (`bs`) has a written form and no spoken form.
- `nice_weekday`, `nice_month` and `nice_day` give English names for a language with no data. chronologia raises `UnsupportedForm`.

Pin the alpha that has the function that you call:

| Function | Floor |
|---|---|
| `chronologia.extract_durations` | `chronologia>=0.67.3a1` |
| `chronologia.spoken.spoken_duration` | `chronologia>=0.76.0a1` |
| `chronologia.written` | `chronologia>=0.78.0a1` |
| The examples on this page | `chronologia>=0.87.0a1` |

## No replacement

| Function | What to do |
|---|---|
| `date_to_season`, `season_to_date`, `next_season_date`, `last_season_date`, `get_season_range` | They use the meteorological seasons, which start on the first day of a month. `chronologia.astronomical_season_span` gives the span between an equinox and a solstice |
| `BEFORE_PRESENT_EPOCH` | It is the year 1950. `chronologia.resolve_bp` counts from it |
| `get_date_ordinal` | Count on the `date`. `extract_timespan` reads a phrase such as "the third week of may" |
| `nice_span` | Write the label from the start of the span with `spoken_date` or `spoken_year` |
| `nice_time` with `variant` | `style="phrase"` gives the quarter-hour phrases of `ca`, `sk`, `hr` and `bg`, and `style="digits"` gives the hour and the minutes. The Catalan register `SPANISH_LIKE` has no replacement |
| `holiday_overrides_engine` | It compares two readers of this package. A caller of chronologia has one reader |
| `resolution=DurationResolution.RELATIVEDELTA` | Make a `dateutil.relativedelta` from the `timedelta` |

---
[← Prev](adding-a-language.md) · [Home](index.md)
