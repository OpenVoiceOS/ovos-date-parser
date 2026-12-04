# Delegating a writer to chronologia

<!-- agent-hint
covers: how nice_time, nice_date, nice_date_time and nice_year hand a language to chronologia.spoken, the argument mapping, the shapes that stay legacy, and the steps to delegate one more language
source: ovos_date_parser/_delegate.py, ovos_date_parser/__init__.py (DateTimeFormat), ovos_date_parser/spoken.py, ovos_date_parser/__init__.py, test/test_pt_chronologia_delegation.py, test/test_it_chronologia_delegation.py, test/test_es_chronologia_delegation.py, test/test_de_chronologia_delegation.py, test/test_nl_chronologia_delegation.py
generated: no
verify: .venv/bin/python -I -c "from ovos_date_parser._delegate import DELEGATED, _DECLENSION; assert DELEGATED['year'] == {'pt-PT', 'pt-BR', 'it-IT', 'it-CH', 'nl-NL', 'nl-BE', 'es-ES', 'es-MX', 'es-AR', 'de-DE', 'de-AT', 'de-CH'}; assert _DECLENSION['de-DE'] == 'strong'"
see: how-it-works.md, writers.md, adding-a-language.md
-->

Portuguese, Italian, Spanish, German and Dutch write through
`chronologia.spoken` where its text equals the legacy text, or where a rule
sets the chronologia text (the Italian date and year, the Dutch date, the
German date and the `de-CH` year). French
has no delegated shape. The module `ovos_date_parser/_delegate.py` holds the mapping. The `dates_pt.py` writers
stay as the answer for every shape that chronologia does not write the same way.
This page explains the mapping and the steps to delegate another language.

## How a call is routed

`nice_time` (with `speech=True`), `nice_date` and `nice_year` ask
`delegated_writer` first for every language. The table decides which
language and region it answers for.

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
| `nice_date_time(dt, lang, <reference date>, ...)` for a language that has no own branch (Italian) | the date part as `nice_date`; the time part stays the legacy `nice_time`; the language template joins them ("alle") | `date`, then the time shapes |
| `nice_date(dt, lang, <reference date>)` | the same call with the fields of the date that differ from the reference date: always the day, the month when the month or year differs, the year when the year differs. A language in `_PAST_NAMES_MONTH` (Italian, German) also names the month for a day on or before the reference day in the same month. A language in `_ALWAYS_NAMES_MONTH` (Dutch) names the month of every day | `date` |
| `nice_date(dt, lang)` for a language in `_DECLENSION` (German) | the date call also gets `declension=` the value of the table (`"strong"`) | `date` |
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

| Shape | Portuguese | Italian | Spanish | German | Dutch |
|---|---|---|---|---|---|
| `time_24h`, minute not 0 | `pt-PT`, `pt-BR` | legacy | legacy | legacy | legacy |
| `time_24h_hour` | legacy | legacy | legacy | legacy | legacy |
| `time_clock` (`spoken.spoken_time`, style `digits` or `units`) | `pt-PT`, `pt-BR` | `it-IT`, `it-CH` | legacy | legacy | legacy |
| `time_phrase` | `pt-PT` | legacy | legacy | legacy | legacy |
| `date` (`nice_date`, the date part of `nice_date_time`, `spoken.spoken_date`) | `pt-PT`, `pt-BR` | `it-IT`, `it-CH` | `es-ES` (`nice_date` only) | `de-DE`, `de-AT`, `de-CH` (`nice_date`, `nice_date_time`) | `nl-NL`, `nl-BE` (`nice_date`, `nice_date_time`) |
| `year` (`nice_year`, `spoken.spoken_year`) | `pt-PT`, `pt-BR` | `it-IT`, `it-CH` | `es-ES`, `es-MX`, `es-AR` (`nice_year` only) | `de-DE`, `de-AT`, `de-CH` (`nice_year` only) | `nl-NL`, `nl-BE` (`nice_year` only) |

For Spanish, German and Dutch, `ovos_date_parser.spoken` stays on the legacy
path. It refuses Spanish and German, and its Dutch year says "een" where
chronologia says "één" ("tweeduizend een").

For Italian, `ovos_date_parser.spoken`, `nice_date`, `nice_year` and the date
part of `nice_date_time` route to chronologia. `nice_time` and the time part of
`nice_date_time` stay on the legacy writer. A tag that chronologia does not write (`it-SM`) takes the language
reading.

## Shapes that stay legacy for Portuguese

- 24-hour speech on a whole hour. The legacy text is "treze". chronologia says
  "treze horas". Existing tests pin "treze".
- The 12-hour phrase for `pt-BR`. The legacy text says "meia-noite e um
  quarto" and "uma menos vinte". chronologia `pt-BR` says "meia-noite e
  quinze" and has no "em ponto".
- `speech=False`, a BC year, a year outside 1 to 9999, and the words for
  yesterday, today and tomorrow.

## The Italian date and year

An Italian year is one word. Accademia della Crusca, consulenza 86
(Serianni): "l'undici ottobre millenovecentoottantanove", "il primo febbraio
duemilatré". The chronologia reading ("millenovecentottantotto",
"duemilaventiquattro") is the text of `nice_year` and `nice_date`. The comma
that stood before the year in a date does not remain: "giovedì, ventotto
marzo duemilaventiquattro". The day 1 stays "primo".

## Shapes that stay legacy for Italian

- `nice_time` and the time part of `nice_date_time`. The legacy text differs
  from chronologia in the minutes ("zero cinque" and "cinque"), in the whole
  hour ("diciassette e zerozero" and "diciassette"), and in the day period
  ("della mattina" and "di mattina"). The reading of these shapes is open for a
  native reviewer (TigreGotico/chronologia#1735).
- The 12-hour phrase without a day period. Legacy says "dodici e un quarto" at
  00:15. chronologia says "mezzanotte e un quarto".
- The years 1001 to 1099, in `nice_year` and in a date. Legacy says "mille e
  sessantasei", chronologia "millesessantasei". No source rules the dropped
  "e", so these years wait for a source and the legacy text stays, with the
  spaces and the comma.
- A BC year, a year outside 1 to 9999, `speech=False`, and the words "oggi",
  "domani" and "ieri".

## Spanish

The year and the `es-ES` date are the legacy text, character for character.
`nice_date_time` keeps its legacy writer, which gives the same date text.
These shapes stay legacy:

- The date of `es-MX` and `es-AR`. Legacy says "uno de mayo", chronologia
  "primero de mayo".
- `nice_time`. Legacy puts the article before the hour ("las cuatro menos
  veinte"); chronologia does not. They also differ in the minutes before the
  hour ("menos cinco" and "cinco para"), the hour 21 ("veintiuno" and
  "veintiuna"), the whole hour on the 24-hour clock ("cero cero" and "horas"),
  and the limits of the day periods.
- `ovos_date_parser.spoken`, a BC year and the words "hoy", "mañana" and
  "ayer".

## German

The date and the year of `de-DE`, `de-AT` and `de-CH` answer from
chronologia. These rules set the text:

- No article stands before the ordinal day, so the day takes the strong
  declension: "Dienstag, einundzwanzigster Mai". The table `_DECLENSION` gives
  `declension="strong"` to `spoken_date`. Without it, chronologia writes the
  weak form that follows an article ("einundzwanzigste").
- No comma stands before the year, as in Italian and Dutch: "Donnerstag,
  achtundzwanzigster März zweitausendvierundzwanzig". The comma after the
  weekday stays.
- `de-AT` says "Jänner" for January, the Austrian standard form.
- `de-CH` writes "ss" for "ß", the Swiss spelling, in the date and in the year:
  "dreissigster", "neunzehnhundertdreissig".
- With a reference date, the date drops the year in the same year and the
  month in the same month. As in Italian, it names the month of a day on or
  before the reference day in the same month.

These shapes stay legacy:

- The years 100 to 199 and 1000 to 1099, in `nice_year` and in a date. Legacy
  says "hundertsieben" and "tausendsechsundsechzig", chronologia
  "einhundertsieben" and "eintausendsechsundsechzig". A date in these years
  keeps the legacy text, with the comma.
- `nice_time` and the time part of `nice_date_time`. Legacy writes "uhr" in
  lower case, says "null uhr" for midnight on the 12-hour clock, and adds the
  day period on the 24-hour clock.
- `ovos_date_parser.spoken`, a BC year and the words "heute", "morgen" and
  "gestern".

## Dutch

The date and the year of `nl-NL` and `nl-BE` answer from chronologia. No comma
stands before the year in a date, as in Italian: "donderdag, achtentwintig
maart tweeduizend vierentwintig". The date names the month of every day, as
the legacy date does. These shapes stay legacy:

- The years that legacy reads in pairs: 1100 to 1999 and 2100 to 9999 (legacy
  "negentien vierentachtig", chronologia "negentienhonderdvierentachtig"). The
  years 1, 1001 and 2001: legacy "een", chronologia "één". A date in these
  years keeps the legacy text, with the comma.
- `nice_time` and the time part of `nice_date_time`. Legacy counts the minutes
  16 to 44 from the whole hour ("twintig voor vier"), chronologia from the half
  hour ("tien over halfvier"). Legacy writes "half vier" and "Middernacht",
  chronologia "halfvier" and "twaalf uur".
- `ovos_date_parser.spoken`, a BC year and the words "vandaag", "morgen" and
  "gisteren".

## French

No shape is delegated. Legacy writes every compound number with hyphens
("deux-mille-vingt-quatre", "vingt-et-un"), chronologia only in the numbers
below one hundred ("deux mille vingt-quatre", "vingt et un"). They also differ
in the comma after the weekday, the feminine minute ("une" for "un"), "et
demie", "minuit", and the limits of the day periods.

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
6. Add `test/test_X_chronologia_delegation.py` with the same tests as
   `test/test_pt_chronologia_delegation.py`:
   20 times equal to `spoken_time`, one stub that proves chronologia is
   called, and one test for each shape that stays legacy.

---
[← Language writers](writers.md) · [Home](../README.md)
