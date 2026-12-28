# Delegated writers

<!-- agent-hint
covers: how nice_time, nice_date, nice_date_time and nice_year give a language to chronologia.spoken, the argument mapping, the rules of each language with their sources, and the steps to delegate one more language
source: ovos_date_parser/_delegate.py, ovos_date_parser/__init__.py, ovos_date_parser/spoken.py, test/test_pt_chronologia_delegation.py
generated: no
verify: python3 docs/check_examples.py
see: how-it-works.md, writers.md, adding-a-language.md, languages.md
-->

This page says which writers call `chronologia.spoken`, and it gives the rules of each language with their sources. The module `ovos_date_parser/_delegate.py` holds the `DELEGATED` table and the mapping. A language calls chronologia where the chronologia text is the legacy text, or where a cited rule sets the chronologia text. The legacy writer answers each other case.

## How a call is routed

`nice_time` (with `speech=True`), `nice_date` and `nice_year` call `delegated_writer` first for each language.

`chronologia_tag(shape, lang)` gives the tag for chronologia, or `None`. It answers `None` when no chronologia writer serves the tag, and when the region is in the table for another shape but not for this shape. A region that is in no row of the table, such as `pt-AO`, takes the reading of its language.

`delegated_writer(shape, lang, dt, ...)` turns the arguments into a `chronologia.spoken` call. It answers `None` when the call raises `UnsupportedForm`. For a date or a year, it also answers `None` outside the years 1 to 9999 and for a BC year. The caller then runs the legacy writer.

## Mapping of the arguments

| Legacy call | chronologia call | Shape |
|---|---|---|
| `nice_time(dt, lang, use_24hour=True)`, minute not 0 | `spoken_time(tag, hour, minute)` | `time_24h` |
| `nice_time(dt, lang, use_24hour=True)`, minute 0 | `spoken_time(tag, hour, 0)` | `time_24h_hour` |
| `nice_time(dt, lang)` | `spoken_time(tag, hour, minute, clock="12h", style="phrase")` | `time_phrase` |
| `nice_time(dt, lang, use_ampm=True)` | `spoken_time(tag, hour, minute, clock="12h", style="phrase", period=True)` | `time_period` |
| `nice_time` for Kabyle (`_TWELVE_HOUR_ONLY`) | the 12-hour phrase for each clock, with "d " before it (`_CLOCK_PREFIX`) | `time_phrase`, `time_period` |
| `nice_time` for a region in `_TIME_STYLES` (English, German, Indonesian, Malay, Turkish) | `style="digits"`; for English and German, `"phrase"` at the minutes 15, 30 and 45. For English, the writer adds "a.m." or "p.m." (`_AMPM_MARKS`) | the time shapes |
| `nice_time(dt, lang, ...)` for a region in `_STANDALONE_TIMES` (Spanish) | the time call above with `standalone=True`: chronologia puts "la" before "una", "las" before the other hours, and no article when the time names the hour after an article ("diez para las doce") | the time shapes |
| `nice_time(dt, lang)` at a clock time in `_LEGACY_TEXT` (Dutch 00:00, Danish, Swedish and others) | none: the fixed text | not delegated |
| `nice_time(dt, lang, speech=False)` | none: display text | not delegated |
| `nice_year(dt, lang)` | `spoken_year(tag, dt.year)` | `year` |
| `nice_year(dt, lang, bc=True)`, or a year outside 1 to 9999 | none | not delegated |
| `nice_date(dt, lang)` | `spoken_date(tag, weekday=w)`, then `", "`, then `spoken_date(tag, day=d, month=m, year=y)` | `date` |
| `nice_date_time(dt, lang, <reference date>, ...)` for a language that has no own branch (Italian) | the date part as `nice_date`, the time part as `nice_time`; the language template joins them ("alle") | `date`, then the time shapes |
| `nice_date(dt, lang, <reference date>)` | the same call with fewer fields: always the day, the month when the month or year differs, the year when the year differs. A language in `_PAST_NAMES_MONTH` (Italian, German, French, Basque) also names the month for a day on or before the reference day in the same month. A language in `_ALWAYS_NAMES_MONTH` (Dutch) names the month of every day | `date` |
| `nice_date(dt, lang)` for a region in `_STANDALONE_DATES` (German, French) | one call `spoken_date(tag, day=d, month=m, year=y, weekday=w, standalone=True)`: the German day takes the strong ordinal, and the French weekday takes no comma after it | `date` |
| `nice_date(..., include_weekday=False)` | the date part only | `date` |
| `nice_date(dt, lang, <reference date>)` with `dt` one day or less from it | none: the words of the table `_RELATIVE_DAYS` ("ontem", "hoje", "amanhã"; "ayer", "hoy", "mañana"), or the legacy writer for the other languages. Aragonese has no such words, so it keeps the weekday and the day, the month when the month or year differs, and the year when the year differs | not delegated, except `date` for Aragonese |
| `nice_date_time(dt, lang, <reference date>, ...)` | `nice_date` and `nice_time` as above, joined with the word of the language: the article of the hour (`_at_pt` in `__init__.py`) for Portuguese, "a" for Spanish and Asturian, "á" or "ás" for Galician, "la ora" for Romanian, "a las" for Occitan, a comma (12-hour clock) or "a las" (24-hour clock) for Aragonese, the inessive case of the time for Basque, and the `date_time` template of `res/<lang>/date_time.json` for the other delegated languages that have this file (for example "um" in German, "om" in Dutch, no word in French). For Russian, the time is the legacy clock text (`legacy_time_ru`), not the text of `nice_time` | built from the shapes above |
| `spoken.spoken_time(lang, ...)`, style `digits` or `units` | `spoken_time` with the same arguments | `time_clock`; `time_phrase` for Dutch, which refuses `units` with `UnsupportedForm` |
| `spoken.spoken_time(lang, ...)`, style `phrase` | `spoken_time` with the same arguments; for Portuguese, `delegated_writer` as for `nice_time` | `time_phrase` (`time_period` for Portuguese with `period=True`); `time_clock` for Italian |
| `spoken.spoken_date`, `spoken.spoken_year` | the same call; for Dutch, the year is a separate `spoken_year` call, and the years 1110 to 1999 with last two digits of 10 or more join two `spoken_year` calls with "honderd" | `date`, `year` |

The checks of `ovos_date_parser.spoken` (range, weekday, refused case) run
before the call, so the error type and text do not change. `UnsupportedForm`
of this package stays a `NotImplementedError`; the chronologia error is
turned into it.

## Delegated shapes by language

A cell gives the regions that `DELEGATED` routes to chronologia for the shape. "Clock" covers the shapes `time_24h`, `time_24h_hour`, `time_phrase` and `time_period`. A language section below can keep the legacy text for some cases of a routed shape.

| Language | Clock | `time_clock` | `date` | `year` |
|---|---|---|---|---|
| Portuguese | `pt-BR`, `pt-PT` | `pt-BR`, `pt-PT` | `pt-BR`, `pt-PT` | `pt-BR`, `pt-PT` |
| Spanish | `es-AR`, `es-ES`, `es-MX` | no | `es-AR`, `es-ES`, `es-MX` | `es-AR`, `es-ES`, `es-MX` |
| French | `fr-BE`, `fr-CA`, `fr-CH`, `fr-FR` | no | `fr-BE`, `fr-CA`, `fr-FR` | `fr-BE`, `fr-CA`, `fr-FR` |
| Italian | `it-CH`, `it-IT` | `it-CH`, `it-IT` | `it-CH`, `it-IT` | `it-CH`, `it-IT` |
| German | `de-AT`, `de-CH`, `de-DE` | no | `de-AT`, `de-CH`, `de-DE` | `de-AT`, `de-CH`, `de-DE` |
| Dutch | `nl-BE`, `nl-NL` | no | `nl-BE`, `nl-NL` | `nl-BE`, `nl-NL` |
| Danish | `da-DK` | no | no | no |
| Kabyle | `kab-DZ` | no | no | no |
| Aragonese | `an-ES` | no | `an-ES` | `an-ES` |
| Asturian | `ast-ES` | no | `ast-ES` | `ast-ES` |
| Czech | `cs-CZ` | no | no | `cs-CZ` |
| English | `en-AU`, `en-CA`, `en-GB`, `en-IE`, `en-IN`, `en-NZ`, `en-US`, `en-ZA` | no | no | no |
| Basque | no | no | `eu-ES` | `eu-ES` |
| Galician | `gl-ES` | no | `gl-ES` | `gl-ES` |
| Indonesian | `id-ID` | no | no | no |
| Malay | `ms-MY` | no | no | no |
| Norwegian Bokmål | `nb-NO` | no | no | no |
| Norwegian Nynorsk | `nn-NO` | no | no | no |
| Occitan | `oc-FR` | no | `oc-FR` | `oc-FR` |
| Polish | `pl-PL` | no | no | `pl-PL` |
| Romanian | `ro-MD`, `ro-RO` | no | `ro-MD`, `ro-RO` | `ro-MD`, `ro-RO` |
| Russian | `ru-RU` | no | no | no |
| Swedish | `sv-FI`, `sv-SE` | no | no | `sv-FI`, `sv-SE` |
| Turkish | `tr-TR` | no | no | no |
| Ukrainian | `uk-UA` | no | no | no |

The Catalan, Arabic and Basque clocks are functions of `_delegate.py` (`time_ca`, `time_ar`, `time_eu`). They call chronologia for parts of the text, and `DELEGATED` has no clock entry for them. For Basque, `time_eu` takes the 24-hour clock from chronologia, except the hours 0 and 2.

`ovos_date_parser.spoken` writes Dutch, Italian and Portuguese only. The sections below give the rules of the languages that have them. For each other language of the table, `_delegate.py` holds the rules and their sources.

## Portuguese

The spoken clock, the date and the year of Portuguese come from chronologia,
except for the cases that name another source below. A tag with the region
`BR` reads as `pt-BR`; every other Portuguese tag (`pt`, `pt-AO`, `pt-MZ`)
reads as `pt-PT`. These rules set the text:

- 24-hour speech on a whole hour takes the noun: "treze horas", "uma hora"
  (Cunha & Cintra via Ciberdúvidas 32700, "às seis horas do dia primeiro de
  maio"). Hour 0 is "zero horas" in `pt-PT` (Dicio, "Em Portugal, o zero é
  encarado como plural") and "zero hora" in `pt-BR` (FLiP DID 1881, "à zero
  hora").
- `nice_date_time` joins the date and the time with "a" and the article of
  the hour: "à uma", "às duas", "à meia-noite", "ao meio-dia", and "à zero
  hora" in `pt-BR`.
- The 12-hour phrase of `pt-BR` keeps the shape of `pt-PT` at the minutes 0,
  15, 30, 35, 40, 45, 50 and 55 ("meia-noite e um quarto", "uma menos
  vinte", "três em ponto"). The table `_PHRASE_REGION` takes the `pt-PT`
  reading there. No saved source rules the minutes 15, 35, 40, 45, 50 and
  55 for Brazil. For 45, Said Ali 1966 p. 49 has the example "às duas horas
  e três quartos". "Em ponto" is Brazilian too (Caldas Aulete, "ponto":
  "Chegou às dez horas em ponto"). At 12:30 the sources disagree: Cunha &
  Cintra 2017 p. 385 gives "meio-dia e meio" for Brazil, and the Senado
  Federal "Manual de Comunicação" says "Use meio-dia e meia (e não meio-dia e
  meio)". The text stays "meio-dia e meia".
- A phrase that names the next hour takes the day period of that hour in
  `pt-PT` ("sete menos um quarto da noite" at 18:45, the rule of chronologia
  `pt`). `pt-BR` keeps the period of the moment ("sete menos um quarto da
  tarde"): the table `_HOUR_PERIOD_TEXT` sets it for the hours 5 and 18.
- `nice_weekday`, `nice_month` and the day of `nice_date` read the names of
  chronologia (lowercase, Acordo Ortográfico de 1990, Base XIX 1.º b)).
  `nice_day` writes "5 de março" or "março 5" (CLDR pt, `MMMMd`).
- The words "ontem", "hoje" and "amanhã" are in the table `_RELATIVE_DAYS`.
- A BC year and a year outside 1 to 9999 take the cardinal of
  ovos-number-parser, with "a.C." after a BC year. A date with such a year
  joins the chronologia day and month to that year.
- `speech=False` reads `res/display_time.json`.

## The Italian date and year

An Italian year is one word. Accademia della Crusca, consulenza 86
(Serianni): "l'undici ottobre millenovecentoottantanove", "il primo febbraio
duemilatré". The chronologia reading ("millenovecentottantotto",
"duemilaventiquattro") is the text of `nice_year` and `nice_date`. A date has
no comma before the year: "giovedì, ventotto marzo duemilaventiquattro". The day 1 stays "primo".

## The Italian clock

`nice_time` reads chronologia `it`. These rules set the text:

- The 24-hour clock reads the cardinal hour: "zero e trenta" (Crusca 48, "le
  ore zero e trenta minuti"), "tre e trenta", and a whole hour alone,
  "diciassette" (Treccani "mezzogiorno", "delle ore dodici").
- The 12-hour whole hour has no "in punto": "una". Treccani "mezzanotte" puts
  the bare form first: "è m., m. in punto".
- The minutes 1 to 9 keep "zero": "una e zero cinque", "nove e zero cinque".
  No source reads these minutes either way (`_ZERO_MINUTES`).
- The 12-hour phrase keeps "e trenta" and "e tre quarti" (`_MINUTE_TEXT`).
  Crusca 24272 quotes Zingarelli, "sono le nove e tre quarti, o le dieci meno
  un quarto", with "e tre quarti" first. For the half hour, Crusca 48 has
  both "le tre e mezza" and "alle tre e trenta", and no source ranks them.
- The hour 12 after noon without a day period keeps "dodici" ("dodici e un
  quarto", `_HOUR_TWELVE_TEXT`): Crusca 2968, "alle dodici e mezza (12.30)".
  With a day period it reads "mezzogiorno e un quarto" (Treccani
  "mezzogiorno", "è m. e un quarto").
- The day periods follow the CLDR `it` bands: "di notte" before 06:00, then
  "della mattina", "del pomeriggio" from 12:00 and "di sera" from 18:00. The
  word "della mattina" stays (`_PERIOD_TEXT`): Treccani "mattina", "alle
  dieci della (o di) m.". Treccani "notte" gives "le due di (letter. della)
  n." and Treccani "ora" "alle nove di sera".
- In `ovos_date_parser.spoken`, the 12-hour phrase without a day period reads
  "dodici" for the hours 0 and 12, and a phrase with "meno un quarto" keeps
  the period of the moment ("sei meno un quarto di notte" at 05:45).

These shapes keep the legacy text:

- The years 1001 to 1099, in `nice_year` and in a date. Legacy says "mille e
  sessantasei", chronologia "millesessantasei". No source rules the dropped
  "e", so these years wait for a source and the legacy text stays, with the
  spaces and the comma.
- A BC year, a year outside 1 to 9999, and the words "oggi", "domani" and
  "ieri".
- `speech=False` reads `res/display_time.json`.

## Spanish

The year, the date and the time of `es-ES`, `es-MX` and `es-AR` answer from
chronologia. These rules set the text:

- The day 1 is "primero" for `es-MX` and `es-AR` ("miércoles, primero de
  mayo") and "uno" for `es-ES` (DPD, "primero" 3, and "fecha"). Each other
  tag, such as `es-CO`, takes the reading of `es-ES`.
- The minutes before the hour: "las doce menos diez" in Spain, "diez para las
  doce" in `es-MX` (DPD, "hora" 2.1.1). `es-AR` says "menos", as chronologia
  writes it.
- The hour agrees with the feminine "horas": "las veintiuna cuarenta" (DPD,
  "uno" 2.3).
- A whole hour on the 24-hour clock says "horas": "las veintiuna horas", "las
  cero horas" (DPD, "hora" 3.d, "a las diecinueve horas"). The hour 1 says
  "la una" with no noun (DPD, "hora" 5.4).
- The time takes the article of the hour (DPD, "hora"): "la" before "una",
  "las" before the other hours. The table `_STANDALONE_TIMES` gives
  `standalone=True` to `spoken_time`, and chronologia writes the article. A
  time that names the hour after "para las" takes no article.
- `nice_date_time` joins the date and the time with "a": "jueves, siete de
  marzo a la una y cuarto", "miércoles, primero de mayo a veinte para las
  diez".
- The 12-hour time with a day period (`use_ampm=True`) takes the bands of
  Unicode CLDR es: "de la madrugada" from 00:01 to 05:59, "de la mañana" to
  11:59, "de la tarde" to 19:59, "de la noche" from 20:00. A phrase that names
  the next hour takes the period of that hour: "las ocho menos veinte de la
  noche" at 19:40. At 00:00 the text is "las doce de la madrugada", from the
  table `_LEGACY_TEXT` (CLDR es, morning1 from 00:00; DPD, "hora" 2.1, "de la
  madrugada (desde la medianoche hasta que amanece)"). DPD "hora" 2.2 has
  "las doce de la noche" only as a gloss of the number 0.
- The spoken hour 12 keeps "de la mañana", as the legacy writer does (DPD,
  "hora" 2.1: "doce de la mañana, del día o del mediodía"; "mediodía": "doce
  de la mañana"). The table `_PERIOD_TEXT` replaces the "del mediodía" of
  chronologia. No source rules "del mediodía" for 12:01 to 12:59 or for "las
  doce menos veinte".
- `nice_weekday` and `nice_month` read the names from `spoken_date(weekday=)`
  and `spoken_date(month=)` of chronologia (lowercase, DPD "fecha" 2.a).
- `nice_day` writes "5 de marzo" or "marzo 5" (CLDR es, `MMMMd`, the day
  unpadded). The table `_DAY_MONTH` in `__init__.py` holds the patterns.

These shapes stay legacy:

- The words "ayer", "hoy" and "mañana" (the table `_RELATIVE_DAYS`).
- A BC year and a year outside 1 to 9999: the cardinal of ovos-number-parser,
  with "a.C." after a BC year.

## German

The date, the year and the spoken `nice_time` of `de-DE`, `de-AT` and
`de-CH` answer from chronologia. These rules set the text:

- No article stands before the ordinal day, so the day takes the strong
  declension: "Dienstag, einundzwanzigster Mai". The table `_STANDALONE_DATES`
  gives `standalone=True` to `spoken_date`, which selects the strong form. Without it,
  chronologia writes the weak form that follows an article ("einundzwanzigste").
- No comma stands before the year (Amtliches Regelwerk, § 54: "Donnerstag,
  16. Februar 2023"): "Donnerstag, achtundzwanzigster März
  zweitausendvierundzwanzig". The comma after the weekday stays.
- The year has no "ein" before "hundert" and "tausend": "hundertsieben",
  "tausendvierzig".
- `de-AT` says "Jänner" for January, the Austrian standard form (DWDS,
  "Jänner").
- `de-CH` writes "ss" for "ß", the Swiss spelling (Amtliches Regelwerk, § 25
  E2), in the date, the year and the time: "dreissigster",
  "neunzehnhundertdreissig", "dreizehn Uhr dreissig".
- The 24-hour time writes "Uhr" with a capital U and has no day period
  (Duden, "Uhr"): "dreizehn Uhr zwei".
- With a reference date, the date drops the year in the same year and the
  month in the same month. As in Italian, it names the month of a day on or
  before the reference day in the same month.
- The 12-hour time reads the hour, "Uhr" and the minutes, as the legacy
  writer does ("zehn Uhr fünf"; Duden, "Uhr": "elf Uhr sieben").
- The quarter and the half hour read as phrases: "viertel elf" at 10:15,
  "halb elf" at 10:30 and "Viertel vor elf" at 10:45 (DWDS, "halb"; DWDS,
  "Uhr": "(ein) Viertel vor sechs"). `de-AT` says "dreiviertel elf" at 10:45
  (openthesaurus, "dreiviertel (eins)": "österr., süddt."). The table
  `_TIME_STYLES` sets the phrase style, and the table `_QUARTER_WORDS` holds
  "viertel" and "dreiviertel". openthesaurus marks both "viertel nach
  (zwölf)" and "viertel (eins)" as regional, so the text at the first quarter
  is the legacy one.
- 00:00 is "Mitternacht" (Duden, "Mitternacht"). The other minutes of the
  hour 0 read "null Uhr" ("null Uhr elf"; Duden, "Mitternacht": "null Uhr,
  vierundzwanzig Uhr, zwölf Uhr nachts"), and the table `_HOUR_ZERO_TEXT`
  holds the hour word. 12:00 is "zwölf Uhr", and the other minutes of the
  hour 12 start with "zwölf Uhr" (DWDS, "Uhr": "Punkt zwölf Uhr mittags").
  The quarter and half-hour phrases replace both forms at 15, 30 and 45.
- The day period takes the bands of Unicode CLDR de: "nachts" to 04:59,
  "morgens" to 09:59, "vormittags" to 11:59, "mittags" to 12:59,
  "nachmittags" to 17:59, "abends" from 18:00. The hours 22 and 23 keep
  "nachts" (Gottschewski, "Uhrzeiten": "nachts" from 22:00 to 6:00). The
  table `_HOUR_PERIOD_TEXT` holds them.
- The display form (`speech=False`) is "HH:MM uhr", with the day period
  after it when `use_ampm` is set. `res/display_time.json` holds the suffix
  and the period bands of the display.

These shapes stay legacy:

- A BC year and the words "heute", "morgen" and "gestern".

## Dutch

The date, the year and the time of `nl-NL` and `nl-BE` answer from
chronologia. These rules set the text:

- No comma stands before the year in a date, as in Italian: "donderdag,
  achtentwintig maart tweeduizend vierentwintig". A date in the year 2100,
  3100 up to 9100 keeps the legacy comma: "zondag, achtentwintig maart,
  eenentwintighonderd". The date names the month of every day, as the legacy
  date does.
- `ovos_date_parser.spoken` reads the years 1110 to 1999 with "honderd" in one
  word, "negentienhonderdveertien" (Taaladvies, "Uitspraak 2020"). `nice_year`
  and `nice_date` read them as two words when the last two digits are 10 or
  more, "negentien veertien". They read them as one word when the last two
  digits are 00 to 09, "negentienhonderdnegen".
- `nice_year` and `nice_date` keep the legacy text for 2100, 3100 up to 9100:
  "eenentwintighonderd" (e-ANS, 7.1.1.1.2). The spoken functions write "tweeduizend
  honderd".
- The minutes 16 to 44 count from the half hour (e-ANS, 7.1.3.1; Taaladvies,
  "Kloktijden", gives both readings): "tien voor halfvier" at 15:20, "tien over
  halfvier" at 15:40.
- "halfvier" and "half vier" are both correct (Taaladvies, "half zes of
  halfzes"). The text is chronologia's: "halfvier", "halfeen".
- `nice_date_time` joins the date and the time with "om": "donderdag, zeven
  maart om tien voor halfvier".

These shapes stay legacy:

- 00:00 on the 12-hour clock without a day period, by the table
  `_LEGACY_TEXT`. Legacy says "Middernacht", chronologia "twaalf uur". No
  source rules midnight without a period. With a day period the text is
  chronologia's "middernacht" (CLDR nl dayPeriods).
- A BC year and the words "vandaag", "morgen" and "gisteren".

The years 1101 to 1109 and the like, 2101 to 2999 and the like, and the years
1, 1001, 2001 and so on answer from chronologia: "elfhonderdeen" (e-ANS
7.1.1.1.2, "negentienhonderddrie"), "tweeduizend honderdvijftig" (Taaladvies,
"Uitspraak 2020": the cardinal reading outside the hundreds) and "tweeduizend
één" (Onze Taal, "Hoe spreek je het jaartal 2026 uit?").

## French

The date and the year of `fr-FR`, `fr-CA` and `fr-BE`, and the time of these
regions and `fr-CH`, answer from chronologia. These rules set the text:

- The numbers take the traditional spelling, with hyphens only below one
  hundred: "deux mille vingt-quatre", "vingt et un". The 1990 spelling with a
  hyphen in every compound is also correct (Journal officiel, 6 December 1990,
  "Les rectifications de l'orthographe", II.1; Académie française, "Questions
  de langue"; Banque de dépannage linguistique, 23163).
- No comma follows the weekday (Banque de dépannage linguistique, 21242: "le
  samedi 9 septembre 2023"): "jeudi sept mars deux mille vingt-quatre". The
  table `_STANDALONE_DATES` gives `standalone=True` to `spoken_date`, which
  puts the space.
- `fr-BE` says "septante" and "nonante" (Dictionnaire de l'Académie
  française, 9th edition): "mille neuf cent septante et un".
- The minute 1, 21, 31, 41 and 51 is feminine, as "minute" is (TLFi, "un"
  I.A.3, "il est une heure une"): "treize heures vingt et une".
- "et demie" after "heure", "midi et demi" and "minuit et demi" (Dictionnaire
  de l'Académie française, "demi"): "deux heures et demie", "midi et demi".
- "minuit" and "midi" name the hours 0 and 12 on the 12-hour clock
  (Dictionnaire de l'Académie française, "midi"): "minuit moins le quart".
- With a reference date, the date names the month of a day on or before the
  reference day in the same month, as the legacy date does.
- The day period follows the clock time, with the bands of Unicode CLDR fr:
  "du matin" until 12:00, "de l'après-midi" until 18:00, "du soir" after
  (TLFi, "heure": "15 heures se dit 3 heures de l'après-midi; 20 heures, 8
  heures du soir"). A "moins" time takes the period of the clock time, so
  17:35 is "six heures moins vingt-cinq de l'après-midi". "midi" and "minuit"
  take no period, at 11:35 ("midi moins vingt-cinq") and at 23:35 ("minuit
  moins vingt-cinq") too.
- `nice_date_time` joins the date and the time with no word, as the legacy
  template does: "jeudi sept mars une heure vingt et une".

These shapes stay legacy:

- The date and the year of `fr-CH`. chronologia `fr-CH` says "huitante" for 80
  ("mille neuf cent huitante"). "huitante" is the form of Vaud, Fribourg and
  Valais only (Dictionnaire de l'Académie française, 9th edition), so the
  legacy text stays ("mille-neuf-cent-quatre-vingt").
- A BC year and the words "aujourd'hui", "demain" and "hier".

## Galician

A tag of the language `gl` reads as `gl-ES`. These rules set the text:

- The year has no "e" after the hundreds or after "mil": "cento un", "dous
  mil vinte e cinco", "mil novecentos oitenta e catro". RAG and ILG, Normas
  ortográficas e morfolóxicas do idioma galego, 16.1: "cento un, cento unha
  etc."; 16.4: "(7/345) sete trescentos corenta e cincoavos"; RAG Dicionario
  "cento": "Na parroquia somos cento dezasete veciños"; DOG 2020, Decreto
  13/2020: "dez de febreiro de dous mil vinte"; Decreto 45/2001: "dia un de
  febreiro de dous mil un". The rule applies to `nice_year`, a BC year
  ("cento un a.C.") and the year of a date.
- The hour word is feminine, as "hora" (RAG Dicionario "hora", "substantivo
  feminino"): "as dúas", "as vinte e unha", "as vinte e dúas" (Normas 16.1,
  "dous/dúas", "vinte e un / vinte e unha").
- A whole hour on the 24-hour clock says "horas": "as dezaoito horas", "as
  cero horas" (EGAP, "a sesión abriuse ás dezaoito horas"). 01:00 keeps "a
  unha cero cero": chronologia writes "unha" with no source.
- `nice_day` writes "5 de xuño" or "xuño 5" (Universidade de Vigo, "En galego
  sen dúbida", "do 15 de xaneiro"), and "5" without the month.

These shapes keep the legacy text:

- The article of the hour, "a unha" and "as dúas". `nice_date_time` joins it
  with "a" as "á unha" and "ás dúas" (Normas 2.7.1).
- The 12-hour phrase off the quarter grid: "as dúas e cinco", "as tres menos
  vinte e cinco", "as tres menos cuarto". chronologia writes the digits ("dúas
  cero cinco") for these minutes, and no saved source reads them either way.
  Only the hour word comes from chronologia (`_galician_clock`).
- The day periods: "da madrugada" before 06:00, "da mañá" to 12:59, "da
  tarde" from 13:00, "da noite" from 21:00, for the hour that the phrase
  names. No source sets the bounds; chronologia starts "da tarde" at 12:00.
- The words "onte", "hoxe" and "mañá" (`_RELATIVE_DAYS`), and a year outside
  1 to 9999.
- `speech=False` reads `res/display_time.json`.

## Asturian

A tag of the language `ast` reads as `ast-ES`. These rules set the text. The
page numbers are those of Academia de la Llingua Asturiana, Gramática de la
Llingua Asturiana, 3rd edition, 2001.

- The year has no "y" after the hundreds or after "mil", and 101 to 199 take
  "cientu": "cientu un", "mil un", "dos mil venticuatro", "mil novecientos
  ochenta y cuatro". Gramática p. 128: "101 cientu un", "1.001 mil un",
  "1.020 mil venti"; p. 129: "pa los númberos del 101 al 199 emplégase cientu
  + el númberu correspondiente", "473 coches cuatrocientos setenta y tres
  coches", "507 selmanes quinientes siete selmanes". The rule applies to
  `nice_year`, a BC year ("cientu un a.C.") and the year of a date.
- The weekday and the month are lowercase: "llunes", "xineru". Gramática I.3
  (pp. 21 to 22) puts a capital letter only at the start of a text, after a
  full stop, after "?" or "!", after the colon of a letter, and on proper
  names; p. 131: "el seis de xineru, l'ocho de setiembre".
- A whole hour on the 12-hour clock is the bare hour: "les dos", "la una".
  Gramática p. 157: "nun sé qué hora ye, pero guapamente son les siete"; p.
  179: "son les dos y por eso salgo del trabayu".
- A whole hour on the 24-hour clock says "hores": "les diecisiete hores", "les
  cero hores" (ast.wikipedia "Arahal", oldid 4853426: "dende les 17 hores").
  01:00 keeps "la una cero cero": chronologia writes "una" with no source.
- `nice_day` writes "5 de xunu", "5 d'abril" or "xunu 5" (Unicode CLDR ast,
  MMMMd "d MMMM" with the format months "de xunu", "d’abril"), and "5" without
  the month.

These shapes keep the legacy text:

- The article of the hour, "la una" and "les dos", and "a" before it in
  `nice_date_time`.
- The 12-hour phrase off the quarter grid: "les dos y cinco", "les tres menos
  venticinco". chronologia writes the digits ("dos cero cinco") for these
  minutes, and no saved source reads them either way. "y cuartu", "y media"
  and "menos cuartu" are equal in both. Only the hour word comes from
  chronologia (`_asturian_clock`).
- The day periods: "de la madrugada" before 06:00, "de la mañana" to 12:59,
  "de la tarde" from 13:00, "de la nueche" from 21:00, for the hour that the
  phrase names. No source sets the bounds; chronologia starts "de la tarde" at
  12:00 and takes the period of the hour before "menos".
- The words "ayeri", "güei" and "mañana" (`_RELATIVE_DAYS`), and a year
  outside 1 to 9999.

## Aragonese

A tag of the language `an` reads as `an-ES`. These rules set the text:

- The 12-hour clock reads the whole hour and the minutes 10, 15, 30, 40 and
  45 as the phrases of Gobierno de Aragón, "El aragonés en el aula 1", p. 67:
  "As tres oradas", "Diez d'as cuatro", "O cuarto d'as seis", "(A) meya ta
  las nueu", "Vente ta as seis", "O cuarto ta las zinco". The text is "as
  tres oradas", "diez d'as cuatro", "o cuarto d'as seis", "meya ta as nueu",
  "vinte ta as seis", "o cuarto ta as cinco".
- The weekday and month names are lowercase (Ortografía de l'aragonés 9.6
  a): "mierques, abril"). December is "aviento" (Biquipedia "Mes", Unicode
  CLDR an).
- The year has no "y" after the hundreds (Ortografía 7.4, "ciento diez") or
  after "mil" ("dos mil vinte", which `test/test_an_delegated.py` pins). 14 is
  "catorce" (Omniglot, "Numbers in Aragonese").
- `nice_day` writes "5 de chunyo", "15 d'agosto" or "chunyo 5" (Ortografía
  2.6, "l'11 d'agosto"; 8.2, "a 30 de chinero de 2021"), and "5" without the
  month.

These shapes keep the legacy text:

- The 12-hour clock at the other minutes ("Son las cuatro y cinco", "Son las
  cinco menos diez") and every phrase that names the hour 1 ("Ye la una",
  "Ye la meya pa las una"). No source reads them. chronologia writes "una
  orada", "d'a una" and "ta a una" with no source.
- No day period: `use_ampm` gives the 12-hour text. No source sets the bounds
  of "d'a maitinada", "d'o maitín", "d'a tarde" and "d'a nueit".
- The 24-hour whole hour says "en punto": "trece en punto".
- The number words "un", "cuatre", "siet", "cuatrecientos" and "vintiún"
  (`_AN_WORDS`): the sources disagree and none ranks the forms.
- `nice_date` within one day of `now` gives the shortened date ("martes,
  cinco"), with no word for today. `nice_date_time` joins the date and the
  12-hour time with a comma and the 24-hour time with "a las". A year outside
  1 to 9999 takes the number words of ovos-number-parser.
- `speech=False` reads `res/display_time.json`.

## Occitan

A tag of the language `oc` reads as `oc-FR`. These rules set the text:

- The 12-hour clock follows oc.wikipedia "Lengadocian" (oldid 2493718),
  "Expression de l'ora": "Xh15: es/son X ora(s) (passada(s) d'/e) un quart",
  "entre Xh31 e Xh59: es/son X+1 oras mens/manca + nombre de minutas [ex:
  10h50: Son onze oras mens/manca dètz]". The text is "una ora e un quart"
  and "onze oras manca dètz"; the minutes 31 to 59 name the next hour.
- The afternoon is "de l'après-miègjorn", from the same page.
- The year has no "e" after the hundreds: Alibèrt (IEAA 2019, "Principis
  gramaticals de l'occitan", p. 36), "cent, cent un, etc.". The text is
  "mila cent un".
- The weekday and month names are lowercase (Unicode CLDR oc).
- "ièr", "uèi" and "deman" name the day before, the same day and the day
  after the reference date (Carrera 2010, "Elements bàsics de llengua
  occitana", p. 17).

These shapes keep the legacy text:

- "e quart" at 00:15 and 12:15 ("mièjanuèch e quart"). No source reads the
  quarter after midnight or noon.
- The day period of the moment, with none in the hours 0 and 12, and the
  bounds 12, 19 and 22: "miègjorn manca un quart del matin" at 11:45, "una
  ora manca un quart" at 12:45. No source sets the bounds.
- The 24-hour reading of the hours 0 and 12 ("mièjanuèch e onze",
  "miègjorn e mièg") and of a whole hour ("cinc oras zèro zèro").
- `nice_date_time` joins the date and the time with "a las". A BC year takes
  "a.C.", and a year outside 1 to 9999 takes the number words of
  ovos-number-parser.
- `speech=False` reads `res/display_time.json`.

## Romanian

A tag of the language `ro` reads as `ro-RO`; `ro-MD` writes the same text.
These rules set the text.

- The minutes 35 to 58, except 39, say "fără" and the next hour on the 12-hour
  clock, also off the 5-minute grid: "trei fără douăzeci și trei" at 2:37, "șase fără
  două" at 5:58. Krieb-Stoian 2026, Limba română pentru străini. Gramatica de
  bază, p. 292: "Este ora trei fără douăzeci şi trei de minute", "Este ora
  şase fără două minute"; Dafinoiu et al. 2020 p. 42: "Este zece fără douăzeci
  și cinci". The reading "și" with the same hour is also in print (Ankara
  University, Exprimarea timpului, p. 2: "Este zece şi patruzeci"), but the
  course books give "fără" first.
- The weekday and the month are lowercase: "luni", "ianuarie". Krieb-Stoian
  2026 p. 19: "numele [...] zilelor săptămânii şi ale lunilor anului nu se
  scriu cu literă mare".
- The date has no comma before the year: "luni, întâi ianuarie două mii
  douăzeci și patru". Dafinoiu et al. 2020 p. 33: "Azi este sâmbătă, 3
  octombrie 2020"; Jebelean 2023 p. 94: "Timișoara, 27 octombrie 2024".
- `nice_day` writes "5 iunie", "iunie 5", and "5" without the month.

These shapes keep the legacy text:

- The minutes 31 to 34, 39 and 59 say "și" and the same hour: "cinci și
  treizeci și una", "cinci și cincizeci și nouă" (`_RO_LEGACY_MINUTES`). The
  sources print "fără" only up to 25 minutes, and no source prints "fără
  una" or "fără douăzeci și una".
- The day period of a phrase with "fără" is that of the hour it names: "șase
  fără un sfert dimineața" at 05:45, "douăsprezece fără două după-amiaza" at
  11:58 (`_romanian_clock`). No source sets the bounds of the periods.
- The words "ieri", "azi" and "mâine" (`_RELATIVE_DAYS`), "î.Hr." after a BC
  year, and a year outside 1 to 9999.
- `nice_date_time` joins the date and the time with "la ora".
- `speech=False` reads `res/display_time.json`.

## Polish

A tag of the language `pl` reads as `pl-PL`. These rules set the text:

- The 12-hour clock reads the quarter hours as phrases: "kwadrans po
  pierwszej" at 1:15, "wpół do drugiej" at 1:30, "za kwadrans druga" at 1:45.
  en.wikipedia "Date and time notation in Poland": "In a speech hours are
  usually divided in quarters", "Quarters, halves and "to"/"past" notation
  are used exclusively in speech and exclusively with 12-hour times, such
  that 13:16 might be read as [...] kwadrans po pierwszej"; elon.io "Telling
  exact time": "wpół do ósmej", "kwadrans po trzeciej", "za kwadrans piąta".
- A whole hour is the bare ordinal: "ósma" at 8:00, "piętnasta" at 15:00
  on both clocks. PWN Poradnia 19038 reads "o 8.00" as "o ósmej";
  en.wikipedia: "24-hour interpretation prevails, such that dwunasta
  ("twelve o'clock") refers to noon". The clock has no day period, so the
  hours 13 to 23 keep the 24-hour ordinal.
- Midnight is "dwunasta w nocy" on both clocks. en.wikipedia: "midnight is
  expressed as dwunasta w nocy".
- The year is the ordinal of chronologia: "dwa tysiące dwudziesty czwarty";
  in a date the genitive, without "roku". PWN Poradnia 22882: "trzydziesty
  czerwca dwa tysiące dwudziestego trzeciego roku", and "roku" is read only
  when it is written.
- `nice_duration` uses the Polish [cardinal rules](https://github.com/unicode-org/cldr/blob/release-49/common/supplemental/plurals.xml#L163-L168)
  and [long unit forms](https://github.com/unicode-org/cldr/blob/release-49/common/main/pl.xml#L9587-L9732)
  from Unicode CLDR 49. Only 1 takes the singular. Counts ending in 2–4
  except 12–14 take the `few` form. All remaining whole counts, including
  20 and 21, take `many`. Hours, minutes and seconds use the
  [feminine numerals](https://github.com/unicode-org/cldr/blob/release-49/common/rbnf/pl.xml#L81-L104)
  "jedna" for 1 and "dwie" for 2, including the final 2 in 22.

These shapes keep the legacy text:

- The other minutes read as the 24-hour digits on both clocks: "trzynasta
  szesnaście" at 13:16. en.wikipedia: "it may only be pronounced trzynasta
  szesnaście". No saved source prints the 12-hour digits ("pierwsza
  szesnaście").
- The hour 0 says "po północy" after the minutes ("jedenaście po północy"),
  and 23:30 and 23:45 read as digits. The sources read "dwunasta" as noon.
- The 12-hour clock has no day period. No source sets the bounds.
- The date reads the day as the nominative ordinal ("pierwszy marca"), with
  "dziś", "jutro" and "wczoraj". PWN Poradnia 22882 gives the nominative day
  for "Który dziś jest?" and the genitive for "Kiedy?", and ranks neither.
- "p.n.e." after a BC year. A year outside 1 to 9999 takes the ordinal of
  ovos-number-parser.
- `speech=False` reads `res/display_time.json`.

## Russian

A tag of the language `ru` reads as `ru-RU`. These rules set the text:

- The 12-hour clock reads the minutes as phrases with the next hour:
  "четверть второго" at 1:15, "половина второго" at 1:30, "пять минут
  второго" at 1:05, "без двадцати пяти минут два" at 1:35, "без четверти
  два" at 1:45. Gramota.ru вопрос № 243028: "Время можно передать словами
  половина девятого утра / вечера"; ruslanguage.ru "How to tell the time in
  Russian": "Сейчас четверть десятого", "Сейчас пять минут второго",
  "Сейчас без двадцати пяти минут пять"; masterrussian.com "How To Tell Time
  In Russian": "без пяти минут два (1:55)".
- The next hour after "без" is "час" for the hour 1: "без четверти час" at
  12:45, "без одной минуты час" at 12:59 and "без двадцати одной минуты час"
  at 0:39. ruslanguage.ru: "Сейчас без четверти час"; masterrussian.com:
  "say the word час for 1 hour".

These shapes keep the legacy text:

- The whole hours: "час", "девять часов", "девять утра", "полночь",
  "полдень".
- The 24-hour clock: "ноль девять ровно", "тринадцать ноль два". The digits
  of chronologia ("девять ноль-ноль") have no saved source.
- The day period bounds: "ночи" before 4, "утра" before 12, "дня" before
  18, "вечера" after. chronologia has the same bounds.
- The date and the year: `res/ru/date_time.json`.
- `nice_date_time` keeps the legacy clock text after "в" ("в девять
  двадцать один"). The phrases do not take the case that "в" asks for: the
  half hour is "в половине седьмого" (Кузнецов, "половина": "Прийти в
  половине восьмого"). No saved source gives the counted minutes ("пять
  минут десятого") after "в".
- A phrase that names the next hour takes the day period of the clock time:
  "без одной минуты двенадцать утра" at 11:59.
- `nice_duration` reads `duration_plural_rule`, `duration_plural_forms`,
  `duration_feminine_units` and `duration_rounding` of
  `res/ru/date_words.json`: "одна минута", "две секунды", "двадцать один
  день".
- `speech=False` reads `res/display_time.json`.

## Ukrainian

A tag of the language `uk` reads as `uk-UA`. These rules set the text:

- The hour is the feminine ordinal and the minutes are the cardinal, on the
  12-hour and the 24-hour clock: "сьома п'ятнадцять", "сьома тридцять",
  "сьома сорок п'ять", "дев'ятнадцята тридцять", "двадцять перша сорок".
  Batiuk, "Уживання числівників для позначення часу і дат" (zno.if.ua, citing
  СУМ-20 and Правопис): "Офіційний — як на електронному табло: годину
  називаємо порядковим числівником, хвилини — кількісним (сьома сорок
  п'ять)"; "У розкладах, на квитках і в оголошеннях години лічимо від 0 до
  24: о сімнадцятій тридцять".
- A whole hour takes "година", and the minutes 1 to 9 take the noun of the
  minutes: "сьома година", "сьома година п'ять хвилин". The same page: "7:00
  офіційно так само: сьома година", "7:05 офіційно: сьома година п'ять
  хвилин".
- The minutes take the feminine: "двадцять одна", "двадцять дві". The page
  quotes "двадцять одна хвилина".
- The day period follows the clock: "перша двадцять дві дня", "сьома
  тридцять ранку". The bounds are CLDR uk: "ночі" before 4, "ранку" before
  12, "дня" before 18, "вечора" after.
- The apostrophe is U+0027, as in ovos-number-parser.

These shapes keep the legacy text:

- The whole hours 0 and 12 of the 12-hour clock: "опівночі" and "опівдні".
  "дванадцята година" does not tell them apart.
- The hour 0 of the 24-hour clock: "нуль нуль рівно", "нуль нуль двадцять
  один". The page gives no reading of it.
- The date and the year: `res/uk/date_time.json`.
- `nice_duration` reads `plural_rule`, `plural_forms`, `feminine_units`,
  `feminine_numerals` and `duration_rounding` of `res/uk/date_words.json`:
  "одна хвилина", "дві години", "два дні", "двадцять один день". CLDR uk
  gives "{0} дні" for 2 to 4 days.
- `speech=False` reads `res/display_time.json`.

## Arabic

Every tag of the language `ar` (`ar-EG`, `ar-MA`, `arz`) gets the same text.
The function `time_ar` in `_delegate.py` writes the spoken clock. These rules
set the text:

- The hour name comes from chronologia: "الساعة الثالثة".
- The 12-hour clock reads the minutes 15, 20, 30, 35, 50, 55, 56 and 57 as
  chronologia does, with the next hour after "إلا" for 35 and up: "الساعة
  الثامنة إلا خمس وعشرين دقيقة" at 7:35, "الساعة الواحدة إلا ثلاث دقائق" at
  12:57. Arabic Without Walls, chapter 9, Chart 2: "6:35 ... السابعة إلا خمس
  وعشرين دقيقة", "6:50 ... السابعة إلا عشر دقائق", "10:57 ... الحادية عشرة إلا
  ثلاث دقائق", "11:56 ... الثانية عشرة إلا أربع دقائق".
- The day period: "ظهراً" from 12:00 to 12:59 and "بعد الظهر" from 13:00
  to 17:59. Unicode CLDR ar dayPeriods: afternoon1 12:00 to 13:00 "ظهرًا" (the
  tanween before the alif; the writer puts the alif first, as in every other
  period word), afternoon2 13:00 to 18:00 "بعد الظهر".

These shapes keep the legacy text:

- The other minutes: "الساعة الثامنة واثنتان وثلاثون دقيقة". The count is
  nominative, as a time said alone takes. chronologia writes the oblique
  count ("واثنتين وثلاثين"), which its source prints only after "على".
- "إلا ثلثاً" and "إلا ربعاً" (the alif before the tanween).
- "منتصف الليل" at 00:00, "الظهر" at 12:00 and "الساعة الثانية عشرة ظهراً"
  at 12:00 with a day period.
- "صباحاً" from 00:01 to 11:59, "مساءً" from 18:00. Arabic Without Walls,
  Chart 1: "In the morning (approx. 3am until 11:59 am) في الصَّباح/صَباحاً".
  Before 03:00 the sources disagree: CLDR night2 has "ليلاً" from 01:00, and
  Arabic Without Walls has "مساءً" until 2am.
- The 24-hour clock: "ثمانية واثنتان وثلاثون دقيقة". No source gives the
  24-hour reading.
- The date, the year and the names: `res/ar/date_time.json`.
- `nice_date_time` puts the clock text after the date with no preposition.
- `nice_duration` reads `duration_plural_rule`, `duration_plural_forms`,
  `duration_unspoken_counts`, `duration_feminine_units`, `feminine_numerals`
  and `duration_joiner` of `res/ar/date_words.json`: "دقيقتان وثلاث وأربعون
  ثانية". The numbers are Modern Standard Arabic for every tag.
- `speech=False` reads `res/display_time.json`.

## To delegate language X

1. Check that `chronologia.spoken.writes("X")` is true, and for each region
   that the package serves (`X-REGION`).
2. Write a dump script that calls the public functions (`nice_time`,
   `nice_date`, `nice_date_time`, `nice_year`, `ovos_date_parser.spoken`) for
   every language tag of X. Cover every minute of the day with `use_24hour`
   and `use_ampm`, every day of two years with and without a reference date, the years 1
   to 2100, and the `spoken` call shapes. Run it on `origin/dev`, and write one
   JSON line for each call with the text or the error.
3. Add X to the sets of `DELEGATED` in `_delegate.py`. `nice_time`,
   `nice_date` and `nice_year` then call chronologia for X. Add a branch in
   `__init__.py` only for the cases that chronologia does not write, as the
   Portuguese branches of `nice_date`, `nice_year` and `nice_date_time` do.
   Run the dump again and compare the files.
4. A difference is allowed only when the legacy text breaks a cited rule. Write
   the rule and its source on this page. For any other difference, remove the region from
   that shape in `DELEGATED`. The legacy function keeps that shape.
5. Delete from `dates_X.py` the functions that no remaining shape calls. Keep
   every name that `ovos_date_parser` exports.
6. Add `test/test_X_chronologia_delegation.py` with the same kinds of test as
   `test/test_pt_chronologia_delegation.py`: a list of times equal to
   `spoken_time`, one stub that proves chronologia is called, and one test for
   each shape that stays legacy.

## References

- Academia Aragonesa de la Lengua. Ortografía de l'aragonés. <https://www.academiaaragonesadelalengua.org/sites/default/files/ficheros-pdf/ortografia-aragones.pdf>
- Academia de la Llingua Asturiana. 2001. Gramática de la Llingua Asturiana, 3rd edition. <https://alladixital.org/wp-content/uploads/2022/08/Gramatica-de-la-Llingua-Asturiana.pdf>
- Académie française. Dictionnaire de l'Académie française, 9th edition. <https://www.dictionnaire-academie.fr/>
- Académie française. Questions de langue: Nombres (écriture, accord). <https://www.academie-francaise.fr/questions-de-langue>
- Accademia della Crusca. Consulenza linguistica 86, L'articolo con le date e le cifre (Serianni). <https://accademiadellacrusca.it/it/consulenza/x/86>
- Accademia della Crusca. Items 48, 24272 (quotes Zingarelli and GDLI) and 2968. <https://accademiadellacrusca.it/>
- Acordo Ortográfico da Língua Portuguesa. 1990. Portal da Língua Portuguesa.
- Alibèrt. 2019. Principis gramaticals de l'occitan. IEAA.
- Ankara Üniversitesi. Act de vorbire: Exprimarea timpului. <https://acikders.ankara.edu.tr/pluginfile.php/151630/mod_resource/content/1/Exprimarea%20timpului.%20Ceasul.pdf>
- Arabic Without Walls (UC Davis). Chapter 9, grammar note "What time is it?". <https://arabicwithoutwalls.ucdavis.edu/chapter9/grammar_note9.html>
- Batiuk. Уживання числівників для позначення часу і дат. <https://zno.if.ua/?p=3551>
- Biquipedia. Mes. <https://an.wikipedia.org/wiki/Mes>
- Carrera, A. 2010. Elements bàsics de llengua occitana. Generalitat de Catalunya. <https://llengua.gencat.cat/web/.content/documents/publicacions/altres/arxius/elementsbasicslloccitana.pdf>
- Ciberdúvidas. Answer 32700, Numerais em datas. <https://ciberduvidas.iscte-iul.pt/consultorio/perguntas/numerais-em-datas/32700>
- Conseil supérieur de la langue française. 1990. Les rectifications de l'orthographe. Journal officiel, Documents administratifs 100. <https://www.academie-francaise.fr/sites/academie-francaise.fr/files/rectifications_1990.pdf>
- Cunha, C. and Cintra, L. 2017. Nova Gramática do Português Contemporâneo. Edições João Sá da Costa.
- Dafinoiu, C., Nedelcu, V., Pascale, L. and Opreanu, L. 2020. Limba română pentru străini: nivel A1-A2. <https://dri.univ-ovidius.ro/en/images/2022-2023/Handbook%20-%20Romanian%20Language%20for%20Foreign%20Citizens%2C%20level%20A1-A2.pdf>
- Dicio, Dicionário Online de Português. Entry on "zero". <https://www.dicio.com.br/>
- Dicionário Caldas Aulete digital. Entry "ponto".
- Digitales Wörterbuch der deutschen Sprache (DWDS). Entries "dreiviertel" (with the openthesaurus synonym line), "halb", "Jänner", "Uhr" and "Viertel". <https://www.dwds.de/wb/dreiviertel>, <https://www.dwds.de/wb/halb>, <https://www.dwds.de/wb/Uhr>, <https://www.dwds.de/wb/Viertel>
- Duden online. Entries "Mitternacht" and "Uhr". <https://www.duden.de/rechtschreibung/Uhr>
- e-ANS, Algemene Nederlandse Spraakkunst. Sections 7.1.1.1.2, <https://e-ans.ivdnt.org/topics/pid/topic-16981467104435191>, and 7.1.3.1, <https://e-ans.ivdnt.org/>
- EGAP. A calidade da redacción administrativa. <https://egap.xunta.gal/recursos/pdf/[1_1334658193]A_CALIDADE_DA_REDACCION_ADMINISTRATIVA_PERSOAL_ADMON_LOCAL.pdf>
- elon.io. Telling exact time (wpół do, za, po). <https://elon.io/learn-polish/lesson/telling-exact-time-(wp%C3%B3%C5%82-do-za-po)>
- FLiP, Dúvidas Linguísticas. DID 1881, concordâncias com unidades (II). <https://www.flip.pt/Duvidas-Linguisticas/Duvida-Linguistica/DID/1881/>
- Gobierno de Aragón. El aragonés en el aula 1. <https://lenguasdearagon.org/wp-content/uploads/2017/01/El-aragonés-en-el-aula-1.pdf>
- Gottschewski. Die Uhrzeit (teaching sheet, University of Tokyo). <https://deutsch.c.u-tokyo.ac.jp/~Gottschewski/audimelius/Uhrzeiten.pdf>
- Gramota.ru. Question 243028.
- Jebelean, E. 2023. RLSdent: Manual de Limba română pentru studenții străini de la Medicină Dentară. <https://www.umft.ro/wp-content/uploads/2023/10/RLSdent-final-EBOOK_Manual-de-Limba-romana-pentru-studentii-straini-de-la-Medicina-Dentara.pdf>
- Krieb-Stoian, S. 2026. Limba română pentru străini: Gramatica de bază. <https://ebooks.unitbv.ro/wp-content/uploads/woocommerce_uploads/2026/04/978-606-19-1823-2-work-sv7t6q.pdf>
- Кузнецов, С. А. Большой толковый словарь русского языка. Entry "половина". <https://gramota.ru/poisk?query=половина&mode=slovari>
- masterrussian.com. How To Tell Time In Russian.
- oc.wikipedia. Lengadocian, revision 2493718. <https://oc.wikipedia.org/w/index.php?oldid=2493718>
- Office québécois de la langue française. Banque de dépannage linguistique, pages 21242 and 23163. <https://vitrinelinguistique.oqlf.gouv.qc.ca/21242/>, <https://vitrinelinguistique.oqlf.gouv.qc.ca/23163/>
- Omniglot. Numbers in Aragonese. <https://www.omniglot.com/language/numbers/aragonese.htm>
- Onze Taal. Hoe spreek je 2026 uit? <https://onzetaal.nl/taalloket/hoe-spreek-je-jaartal-uit>
- PWN, Poradnia językowa. Answers 19038 and 22882. <https://sjp.pwn.pl/poradnia>
- RAE and ASALE. Diccionario panhispánico de dudas. Entries "fecha", "hora", "mediodía", "primero" and "uno". <https://www.rae.es/dpd/fecha>, <https://www.rae.es/dpd/hora>, <https://www.rae.es/dpd/uno>
- RAG and ILG. 2012. Normas ortográficas e morfolóxicas do idioma galego, 23rd edition. <https://publicacions.academia.gal/index.php/rag/catalog/book/252>
- Rat für deutsche Rechtschreibung. Amtliches Regelwerk der deutschen Rechtschreibung.
- Real Academia Galega. Dicionario. Entries "cento" and "hora". <https://academia.gal/dicionario>
- ruslanguage.ru. How to tell the time in Russian. <https://ruslanguage.ru/blog/how-to-tell-the-time-in-russian/>
- Said Ali, M. 1966. Gramática Elementar da Língua Portuguêsa, 9th edition. Melhoramentos.
- Senado Federal. Manual de Comunicação, Hora. <https://www12.senado.leg.br/manualdecomunicacao/estilos/hora>
- Taaladvies.net (Nederlandse Taalunie). Half zes / halfzes. <https://taaladvies.net/half-zes-of-halfzes/>
- Taaladvies.net (Nederlandse Taalunie). Kloktijden. <https://taaladvies.net/kloktijden-acht-uur-zeventien-of-zeventien-over-acht-of-dertien-voor-halfnegen/>
- Taaladvies.net (Nederlandse Taalunie). Uitspraak 2020. <https://taaladvies.net/uitspraak-2020-twintig-twintig-of-tweeduizend-twintig/>
- TLFi, Trésor de la langue française informatisé. Entries "heure" and "un". <https://www.cnrtl.fr/definition/heure>, <https://www.cnrtl.fr/definition/un>
- Treccani. Entries "mattina", "mezzanotte", "mezzogiorno", "notte" and "ora". <https://www.treccani.it/>
- Unicode Consortium. Unicode Common Locale Data Repository (CLDR). <https://cldr.unicode.org/>
- Universidade de Vigo. 2013. En galego sen dúbida. ISBN 978-84-8158-645-9.
- Wikipedia (ast). Arahal, revision 4853426. <https://ast.wikipedia.org/w/index.php?oldid=4853426>
- Wikipedia (en). Date and time notation in Poland. <https://en.wikipedia.org/wiki/Date_and_time_notation_in_Poland>
- Xunta de Galicia. 2001. Decreto 45/2001. <https://www.cultura.gal/sites/default/files/documents/normativa/decreto_45_2001_decreto_do_camino_de_santiago.pdf>
- Xunta de Galicia. 2020. Decreto 13/2020, Diario Oficial de Galicia 28. <https://www.xunta.gal/dog/Publicados/2020/20200211/AnuncioG0244-100220-2_gl.html>

---
[← Prev](writers.md) · [Home](index.md) · [Next →](adding-a-language.md)
