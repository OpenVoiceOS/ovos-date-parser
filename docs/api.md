# API reference

<!-- agent-hint
covers: each public function with its signature, defaults, errors and the engine that answers it
source: ovos_date_parser/__init__.py, ovos_date_parser/holidays.py, ovos_date_parser/spoken.py, ovos_date_parser/duration.py, ovos_date_parser/common.py
generated: no
verify: python3 docs/check_examples.py
see: how-it-works.md, languages.md, writers.md, helpers.md
-->

This page lists the public functions that turn text into values and values into words. Each function takes a language code in `lang`. [Languages](languages.md#language-tags) says how a code resolves.

| Functions | Answered by |
|---|---|
| `extract_datetime`, `extract_duration`, the two span scans | [chronologia](https://github.com/TigreGotico/chronologia), for the locales in `CHRONOLOGIA_LOCALES` |
| `holidays.*` | The holiday rules of chronologia |
| `extract_datetime` for any other locale | [dateparser](https://dateparser.readthedocs.io) |
| `nice_*`, `spoken_*`, `get_date_strings` | The writers of this package, some of which call `chronologia.spoken` |

The examples use values that the tests in `test/` assert.

## Reading

### `extract_datetime(text, lang, anchorDate=None, default_time=None)`

Read a date or a time from a phrase. The answer is a pair of the `datetime` and the text that is left, or `None`.

```python
from datetime import datetime
from ovos_date_parser import extract_datetime

extract_datetime("tomorrow", "en", anchorDate=datetime(2017, 6, 27, 13, 4))  # [datetime(2017, 6, 28), ""]
extract_datetime("how many days until christmas", "en-US", datetime(2026, 9, 25, 12, 0))  # 2026-12-25, "how many days until"
```

- `anchorDate` is the reference instant for relative phrases. The default is the current local time.
- `default_time` is the time of day for a phrase that names a day and no time.
- The pair is a list or a tuple. Unpack it, and do not test its type.
- An empty text gives `None`.

For a locale outside `CHRONOLOGIA_LOCALES`, dateparser reads the text and logs a warning. It takes the time zone and `date_format` from the OpenVoiceOS configuration, and it does not use `default_time`.

A named holiday, such as "christmas" or "next easter", is a date too. The French text "noel", without its accent, gives the same date as "noël". When the reader finds no date, this package asks chronologia for a holiday. The holiday phrase leaves the text, and the other words stay.

chronologia marks a reading that can have a second sense with a `chronologia.Reason` kind. `extract_datetime` and the holiday functions pass `refuse=ovos_date_parser.common.REFUSED_REASONS`, which holds each kind. So such a reading stays unread. The re-exported `extract_timespan` refuses nothing by default.

A range that opens at the anchor, such as "until easter", answers the date that it reaches, and the opening word stays in the text: Easter and "until".

### `extract_duration(text, lang, *, resolution=DurationResolution.TIMEDELTA, replace_token="")`

Read a duration from a phrase. The answer is `(duration, remaining_text)`. The duration is `None` when the text holds none, and for a locale outside `CHRONOLOGIA_LOCALES`.

```python
from ovos_date_parser import extract_duration

extract_duration("It will take about 2 hours and 30 minutes", "en-us")  # 9000 seconds, "It will take about"
extract_duration("set a timer for 5 minutes", "en", replace_token="<d>")  # 5 minutes, "set a timer <d>"
```

- A month or a year is a calendar length that starts on the day of the call.
- `replace_token` takes the place of each duration in the remaining text.
- `resolution` selects the return type. Import `DurationResolution` from `ovos_date_parser.duration`.

| `DurationResolution` member | Return type |
|---|---|
| `TIMEDELTA` | `datetime.timedelta` |
| `RELATIVEDELTA`, `RELATIVEDELTA_STRICT`, `RELATIVEDELTA_FALLBACK`, `RELATIVEDELTA_APPROXIMATE` | `dateutil.relativedelta` of the same length, in days and smaller units |
| `TOTAL_SECONDS`, `TOTAL_MICROSECONDS`, `TOTAL_MILLISECONDS`, `TOTAL_MINUTES`, `TOTAL_HOURS`, `TOTAL_DAYS`, `TOTAL_WEEKS`, `TOTAL_MONTHS`, `TOTAL_YEARS`, `TOTAL_DECADES`, `TOTAL_CENTURIES`, `TOTAL_MILLENNIUMS` | `float` count of that unit |

`RELATIVEDELTA_STRICT` is another name for `RELATIVEDELTA`.

### `convert_duration(length, resolution)`

Express a `timedelta` in a `DurationResolution`. A value that is not a member raises `ValueError`.

### `extract_datetime_spans(text, lang, anchor_date=None, default_time=None)`

Find each date or time expression in a text, with its position. The answer is a list of frozen `DateTimeSpan` objects with `start`, `end`, `surface` and `value`, sorted by `start`. `text[start:end]` equals `surface`.

```python
from datetime import datetime, timezone
from ovos_date_parser import extract_datetime_spans

anchor = datetime(2026, 3, 11, 10, 0, tzinfo=timezone.utc)
[s.surface for s in extract_datetime_spans("next friday at 5 pm", "en", anchor_date=anchor)]
# ['next friday at 5 pm', 'friday at 5 pm']
```

- An expression with framing words comes back twice: as written and as its core. The two entries have the same value.
- A range such as "monday to friday" is one expression.
- An expression holds at most 20 words.
- A value without a time zone gets the zone of the anchor, or the local zone when the anchor has none.

The scan calls the reader on many windows of the text, so its cost grows with the length of the text.

### `extract_duration_spans(text, lang)`

The same scan for durations. Each `DurationSpan` has a `timedelta` in `value`.

### Holidays

Import these names from `ovos_date_parser.holidays`.

| Function | Answer |
|---|---|
| `extract_holiday_span(text, lang, anchorDate=None)` | `(datetime, remainder)` for the holiday that the text names, or `None` |
| `extract_holiday_date(text, lang, ref_date=None)` | The same answer with a `date` |
| `holiday_surfaces(lang)` | A map from each holiday name of the language to the chronologia key. A language without data gives an empty map. |
| `holiday_overrides_engine(text, lang, engine_date, engine_remainder="", anchorDate=None)` | `True` when a reader took its date from the holiday name itself, such as "friday" in "good friday" |

The next occurrence answers, unless the phrase says which one, such as "last christmas" or "christmas eve". A counted offset before the holiday, such as "two days after christmas", moves the date. The rules and the names belong to chronologia.

## Deprecated reader names

The names `extract_datetime_<code>` and `extract_duration_<code>` call the two reading functions. The lookup of a name gives a `DeprecationWarning`, and the next major version removes the names. Call `extract_datetime(text, lang)` or `extract_duration(text, lang)`.

`extract_datetime_<code>` exists for these codes:

```text
an ar ast az bg ca cs da de el en es et eu fa fi fr fy gl he hr hu id it kab ms nb nl nn oc pl pt ro ru sk sl sv tr uk
```

`extract_duration_<code>` exists for these codes:

```text
an ar ast az bg ca cs da de el en es et eu fa fi fr fy gl he hr hu it kab nb nl nn pl pt ro ru sk sl sv uk
```

A date reader takes `anchorDate` and `default_time`. A duration reader takes `resolution` and `replace_token`.

## Formatting

A writer raises `NotImplementedError` for a language that it does not write, with the exceptions that [Languages](languages.md#limits) lists. The datetime writers also accept a chronologia `AstroDate`.

### `nice_time(dt, lang, speech=True, use_24hour=False, use_ampm=False, variant=None)`

Write a time as words, or as a clock string.

```python
from datetime import datetime
from ovos_date_parser import nice_time

dt = datetime(2017, 1, 31, 13, 22, 3)
nice_time(dt, "en")                                   # 'one twenty-two'
nice_time(dt, "en", speech=False)                     # '1:22'
nice_time(dt, "en", speech=False, use_24hour=True)    # '13:22'
nice_time(dt, "en", use_24hour=True)                  # 'thirteen twenty-two'
```

- `speech=False` gives digits.
- `use_24hour` selects the 24-hour clock.
- `use_ampm` adds the day period in 12-hour mode. It has no effect on the spoken clocks of `an` and `pl`, or on the Catalan registers `BELL`, `FULL_BELL` and `SPANISH_LIKE`.
- `variant` selects a register for `ca`, `sk`, `hr`, `bs` and `bg`. Other languages ignore it.

For Catalan, `variant` takes a `TimeVariantCA` member (`DEFAULT`, `BELL`, `FULL_BELL`, `SPANISH_LIKE`), its name, or an alias such as `"standard"`, `"central"` or `"quarts"`. An unknown value reads as `DEFAULT`. For `sk`, `hr`, `bs` and `bg`, `"traditional"` or `"analog"` reads the quarter hours as phrases on the 12-hour clock.

```python
from datetime import datetime
from ovos_date_parser import TimeVariantCA, nice_time

dt = datetime(2017, 1, 31, 12, 15)
nice_time(dt, "ca", use_24hour=True)                                       # 'les dotze i quinze'
nice_time(dt, "ca", use_24hour=True, variant=TimeVariantCA.SPANISH_LIKE)   # 'les dotze i quart'
nice_time(dt, "ca", use_24hour=True, variant=TimeVariantCA.BELL)           # "un quart d'una de la tarda"
```

### `nice_date(dt, lang, now=None, include_weekday=True)`

Write a date as words. `now` is a reference date. With it, the text can drop the month and the year when the two dates share them. Yesterday, today and tomorrow also get their own words, except in `an` and `fy`. `include_weekday=False` drops the weekday.

```python
from datetime import datetime
from ovos_date_parser import nice_date

nice_date(datetime(2024, 3, 12, 14, 30), "en-US", include_weekday=False)  # 'march twelfth, twenty twenty four'
```

### `nice_date_time(dt, lang, now=None, use_24hour=False, use_ampm=False)`

Write the date and the time together.

```python
from datetime import datetime
from ovos_date_parser import nice_date_time

nice_date_time(datetime(2024, 3, 28, 15, 30), "de-DE", datetime(2025, 1, 1))
# 'Donnerstag, achtundzwanzigster März zweitausendvierundzwanzig um halb vier'
```

For `pt`, `es`, `ast`, `gl`, `ro`, `el` and `he`, a call without `now` uses the current date as the reference.

### `nice_day(dt, lang, date_format='DMY', include_month=True)`

Write the day, with the month when `include_month` is true. `date_format="MDY"` puts the month first. Each other value puts the day first.

```python
from datetime import datetime
from ovos_date_parser import nice_day, nice_month, nice_weekday

dt = datetime(2026, 3, 14)
nice_day(dt, "de")       # '14 März'
nice_month(dt, "de")     # 'März'
nice_weekday(dt, "de")   # 'Samstag'
```

### `nice_weekday(dt, lang)`

Write the name of the weekday.

### `nice_month(dt, lang, date_format='MDY')`

Write the name of the month.

### `nice_year(dt, lang, bc=False, ad=False)`

Write a year as words. `bc=True` adds the marker for the years before the Christian era. Kabyle has no marker in its data, so its text does not change. `ad=True` adds the marker for the Christian era in a language whose data has an `ad` entry, such as Danish. When both are set, `bc` wins. An `AstroDate` before the year 1 with `bc=True` reads as its era year.

```python
from datetime import datetime
from ovos_date_parser import nice_year

nice_year(datetime(2024, 3, 12), "en-US")   # 'twenty twenty four'
```

### `nice_duration(duration, lang, speech=True)`

Write a length of time. `duration` is a number of seconds or a `timedelta`.

```python
from ovos_date_parser import nice_duration

nice_duration(61, "en")                   # 'one minute one second'
nice_duration(5000, "en", speech=False)   # '1:23:20'
```

With `speech=True`, a length that rounds to zero seconds gives an empty string.

### `nice_relative_time(when, relative_to=None, lang="en-us")`

Describe the distance from `relative_to` (default: the current time) to `when`, in one unit: seconds, minutes, hours or days.

```python
from datetime import datetime
from ovos_date_parser import nice_relative_time

nice_relative_time(datetime(2026, 3, 12, 9, 0), datetime(2026, 3, 10, 9, 0), "pt")   # 'dois dias'
```

An instant less than one second after `relative_to`, and each instant before it, gets the word of the key `now` in `date_words.json`. [Languages](languages.md#limits) lists the languages that raise `KeyError` there.

### `nice_span(span, lang="en-us")`

Label a chronologia `DateSpan` by its width: a day, a week, a month, a year, and so on.

```python
from ovos_date_parser import AstroDate, DateSpan, nice_span

nice_span(DateSpan(AstroDate(2026, 7, 21), AstroDate(2026, 7, 22)), "en")     # 'July 21st, 2026'
nice_span(DateSpan(AstroDate(1800, 1, 1), AstroDate(1900, 1, 1)), "en")       # 'the 19th century'
```

English labels each width. Other languages label the time, day, week, month and year widths. Arabic and Hebrew also label the decades from the 1920s to the 1990s. Each other width raises `NotImplementedError`. An argument that is not a `DateSpan` raises `TypeError`. In `en`, `extract_timespan` reads the label of one calendar day, week, month, year, decade, century or millennium back to the same span, for years from 1000 AD and for BC years. A BC week and the decade "the 0s BC" do not read back. A week starts on Sunday in `en-US`. The label comes from the width only, so a span of another length gets the label of the next larger unit: a quarter reads as its year.

### `get_date_strings(dt, lang, date_format=None, time_format="full")`

Return a dictionary of display strings with the keys `date_string`, `time_string`, `month_string`, `day_string`, `year_string` and `weekday_string`. `date_format` is `"DMY"`, `"MDY"` or `"YMD"`. The default is the `date_format` value of the OpenVoiceOS configuration, or `"DMY"`. Another value raises `ValueError`. `time_format="full"` selects the 24-hour clock.

```python
from datetime import datetime
from ovos_date_parser import get_date_strings

get_date_strings(datetime(2022, 10, 31, 13, 30), "de", date_format="DMY")
# {'date_string': '31/10/2022', 'time_string': '13:30 uhr', 'month_string': 'Oktober',
#  'day_string': '31', 'year_string': '2022', 'weekday_string': 'Montag'}
```

## Spoken forms

`ovos_date_parser.spoken` writes Dutch, Italian and Portuguese from the fields that a text holds. It reads no clock. A language, field, style or case without a reading raises `UnsupportedForm`, a subclass of `NotImplementedError`. A value out of range raises `ValueError`.

```python
from ovos_date_parser.spoken import spoken_date, spoken_time, spoken_year

spoken_time("nl", 8, 17)                        # 'acht uur zeventien'
spoken_year("nl-NL", 2020)                      # 'tweeduizend twintig'
spoken_date("it", day=1, month=5)               # 'primo maggio'
spoken_date("pt-PT", day=12, month=3, year=2024)
# 'doze de março de dois mil e vinte e quatro'
```

### `spoken_time(lang, hour, minute=0, second=None, *, clock="24h", style="digits", period=False, case=None)`

`clock` is `"24h"` or `"12h"`. `style` is `"digits"`, `"units"` or `"phrase"`. `period=True` adds the day period to a 12-hour reading.

### `spoken_date(lang, *, day=None, month=None, year=None, weekday=None, case=None, declension=None)`

Pass a day, a month or a year. `weekday` counts from 0 for Monday.

### `spoken_year(lang, year, *, ordinal=False, case=None, declension=None)`

The year is from 1 to 9999.

---
[← Prev](how-it-works.md) · [Home](index.md) · [Next →](helpers.md)
