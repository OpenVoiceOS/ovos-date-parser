# Delegating a writer to chronologia

<!-- agent-hint
covers: how nice_time, nice_date and nice_year hand a language to chronologia.spoken, the argument mapping, the shapes that stay legacy, and the steps to delegate one more language
source: ovos_date_parser/_delegate.py, ovos_date_parser/spoken.py, ovos_date_parser/__init__.py, test/test_pt_chronologia_delegation.py, test/test_it_chronologia_delegation.py
generated: no
verify: .venv/bin/python -I -c "from ovos_date_parser._delegate import DELEGATED; assert DELEGATED['year'] == {'pt-PT', 'pt-BR', 'it-IT', 'it-CH'}"
see: how-it-works.md, writers.md, adding-a-language.md
-->

Portuguese and Italian write through `chronologia.spoken` where its text equals
the legacy text. The module `ovos_date_parser/_delegate.py` holds the mapping. The `dates_pt.py` writers
stay as the answer for every shape that chronologia does not write the same way.
This page explains the mapping and the steps to delegate another language.

## How a call is routed

`chronologia_tag(shape, lang)` returns the tag to give chronologia, or None.
It returns None when no tag of the language has a chronologia writer, and when
the language and region are not in `DELEGATED[shape]`. A region that
chronologia does not write (`pt-AO`) takes the language reading, as the
legacy writers do.

`delegated_writer(shape, lang, dt, ...)` turns the legacy arguments into one
`chronologia.spoken` call. It returns None when the call raises
`UnsupportedForm`. The caller then runs the legacy function. The text of a
delegated shape is the same as the legacy text, character for character.

## Mapping of the arguments

| Legacy call | chronologia call | Shape |
|---|---|---|
| `nice_time(dt, lang, use_24hour=True)`, minute not 0 | `spoken_time(tag, hour, minute)` | `time_24h` |
| `nice_time(dt, lang, use_24hour=True)`, minute 0 | none | `time_24h_hour` |
| `nice_time(dt, lang, use_ampm=p)` | `spoken_time(tag, hour, minute, clock="12h", style="phrase", period=p)` | `time_phrase` |
| `nice_time(dt, lang, speech=False)` | none: display text | not delegated |
| `nice_year(dt, lang)` | `spoken_year(tag, dt.year)` | `year` |
| `nice_year(dt, lang, bc=True)`, or a year outside 1 to 9999 | none | not delegated |
| `nice_date(dt, lang)` | `spoken_date(tag, weekday=w)`, then `", "`, then `spoken_date(tag, day=d, month=m, year=y)` | `date` |
| `nice_date(dt, lang, <reference date>)` | the same call with the fields of the date that differ from the reference date: always the day, the month when the month or year differs, the year when the year differs | `date` |
| `nice_date(..., include_weekday=False)` | the date part only | `date` |
| `nice_date(dt, lang, <reference date>)` with `dt` one day or less from it | none: "hoje", "amanhã", "ontem" are legacy words | not delegated |
| `nice_date_time(dt, lang, <reference date>, ...)` | `nice_date` and `nice_time` as above, joined with the article of the hour (`at_pt`) | built from the shapes above |
| `spoken.spoken_time(lang, ...)`, style `digits` or `units` | `spoken_time` with the same arguments | `time_clock` |
| `spoken.spoken_time(lang, ...)`, style `phrase` | `spoken_time` with the same arguments | `time_phrase` |
| `spoken.spoken_date`, `spoken.spoken_year` | the same call | `date`, `year` |

The checks of `ovos_date_parser.spoken` (range, weekday, refused case) run
before the call, so the error type and text do not change. `UnsupportedForm`
of this package stays a `NotImplementedError`; the chronologia error is
turned into it.

## Delegated shapes by language

| Shape | Portuguese | Italian |
|---|---|---|
| `time_24h`, minute not 0 | `pt-PT`, `pt-BR` | legacy |
| `time_24h_hour` | legacy | legacy |
| `time_clock` (`spoken.spoken_time`, style `digits` or `units`) | `pt-PT`, `pt-BR` | `it-IT`, `it-CH` |
| `time_phrase` | `pt-PT` | legacy |
| `date` | `pt-PT`, `pt-BR` | `it-IT`, `it-CH` |
| `year` | `pt-PT`, `pt-BR` | `it-IT`, `it-CH` |

For Italian, only `ovos_date_parser.spoken` routes to chronologia.
`nice_time`, `nice_date`, `nice_date_time` and `nice_year` stay on the legacy
writers. A tag that chronologia does not write (`it-SM`) takes the language
reading.

## Shapes that stay legacy for Portuguese

- 24-hour speech on a whole hour. The legacy text is "treze". chronologia says
  "treze horas". Existing tests pin "treze".
- The 12-hour phrase for `pt-BR`. The legacy text says "meia-noite e um
  quarto" and "uma menos vinte". chronologia `pt-BR` says "meia-noite e
  quinze" and has no "em ponto".
- `speech=False`, a BC year, a year outside 1 to 9999, and the words for
  yesterday, today and tomorrow.

## Shapes that stay legacy for Italian

- `nice_time`, `nice_date`, `nice_date_time` and `nice_year`. The legacy text
  differs from chronologia in the digits of the year ("mille novecento
  ottantotto" and "millenovecentottantotto"), in the minutes ("zero cinque" and
  "cinque"), in the whole hour ("diciassette e zerozero" and "diciassette"),
  and in the day period ("della mattina" and "di mattina").
- The 12-hour phrase without a day period. Legacy says "dodici e un quarto" at
  00:15. chronologia says "mezzanotte e un quarto".

## To delegate language X

1. Check that `chronologia.spoken.writes("X")` is true, and for each region
   that the package serves (`X-REGION`).
2. Write a dump script that calls the public functions (`nice_time`,
   `nice_date`, `nice_date_time`, `nice_year`, `ovos_date_parser.spoken`) for
   every language tag of X. Cover every minute of the day with `use_24hour`
   and `use_ampm`, every day of two years with and without a reference date, the years 1
   to 2100, and the `spoken` call shapes. Run it on `origin/dev`, and write one
   JSON line for each call with the text or the error.
3. Add X to the sets of `DELEGATED` in `_delegate.py`, and make the
   branch of `nice_time`, `nice_date`, `nice_year` and `nice_date_time` in
   `__init__.py` for X like the one for Portuguese. Run the dump again and
   compare the files.
4. A difference is allowed only when the legacy text breaks a cited rule. Write
   the rule in the commit. For any other difference, remove the region from
   that shape in `DELEGATED`. The legacy function keeps that shape.
5. Delete from `dates_X.py` the functions that no remaining shape calls. Keep
   every name that `ovos_date_parser` exports.
6. Add to `test/test_pt_chronologia_delegation.py` the same tests for X:
   20 times equal to `spoken_time`, one stub that proves chronologia is
   called, and one test for each shape that stays legacy.

---
[← Language writers](writers.md) · [Home](../README.md)
