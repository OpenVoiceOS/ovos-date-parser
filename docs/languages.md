# Languages

<!-- agent-hint
covers: the languages that read and write, how a language tag resolves, the limits, and notes on single writers
source: ovos_date_parser/__init__.py, ovos_date_parser/common.py, ovos_date_parser/res/, ovos_date_parser/spoken.py
generated: no
verify: python3 docs/check_examples.py
see: api.md, writers.md, adding-a-language.md
-->

This page lists the languages that the package reads and writes, the rules for a language tag and the limits.

## Support table

"Reads" means that `extract_datetime` and `extract_duration` use chronologia. "Writes" covers the `nice_*` functions. "Spoken" covers the `spoken_*` functions. A tag whose language is not in the table takes a close language of the table when linguatag finds one: `gsw` and `lb` take German. Otherwise, dateparser reads the dates, no duration is read and no writer exists.

Twelve priority rows come first. The other rows follow in code order.

| Code | Language | Reads | Writes | Spoken |
|---|---|---|---|---|
| pt-PT | Portuguese (Portugal) | yes | all | yes |
| pt-BR | Portuguese (Brazil) | yes | all | yes |
| es-CO | Spanish (Colombia) | yes | all | no |
| fr-FR | French | yes | all | no |
| it-IT | Italian | yes | all | yes |
| de-DE | German | yes | all | no |
| nl-NL | Dutch | yes | all | yes |
| da-DK | Danish | yes | all | no |
| kab | Kabyle | yes | all | no |
| hi-IN | Hindi | yes | none | no |
| bn-IN | Bengali | yes | none | no |
| mwr | Marwari | yes | none | no |
| an | Aragonese | yes | no duration, no relative time | no |
| ar | Arabic | yes | all | no |
| ast | Asturian | yes | all | no |
| az | Azerbaijani | yes | all | no |
| be | Belarusian | yes | none | no |
| bg | Bulgarian | yes | all | no |
| bs | Bosnian | closest locale | all | no |
| ca | Catalan | yes | all | no |
| cs | Czech | yes | all | no |
| cy | Welsh | yes | none | no |
| el | Greek | yes | all | no |
| en | English | yes | all | no |
| eo | Esperanto | yes | none | no |
| et | Estonian | yes | all | no |
| eu | Basque | yes | all | no |
| fa | Persian | yes | all | no |
| fi | Finnish | yes | all | no |
| fil | Filipino | yes | none | no |
| fy | Western Frisian | yes | no duration, no relative time | no |
| ga | Irish | yes | none | no |
| gl | Galician | yes | all | no |
| ha | Hausa | yes | none | no |
| he | Hebrew | yes | all | no |
| hr | Croatian | yes | all | no |
| hu | Hungarian | yes | all | no |
| hy | Armenian | yes | none | no |
| id | Indonesian | yes | no date, no date and time, no year | no |
| is | Icelandic | yes | none | no |
| ja | Japanese | yes | none | no |
| ka | Georgian | yes | none | no |
| ko | Korean | yes | none | no |
| lt | Lithuanian | yes | none | no |
| lv | Latvian | yes | none | no |
| mk | Macedonian | yes | none | no |
| ms | Malay | yes | no date, no date and time, no year | no |
| mt | Maltese | yes | none | no |
| mwl | Mirandese | yes | none | no |
| nb | Norwegian Bokmål | yes | all | no |
| nn | Norwegian Nynorsk | yes | all | no |
| oc | Occitan | yes | all | no |
| pl | Polish | yes | all | no |
| ro | Romanian | yes | all | no |
| ru | Russian | yes | all | no |
| sk | Slovak | yes | all | no |
| sl | Slovenian | yes | all | no |
| sq | Albanian | yes | none | no |
| sr | Serbian | yes | none | no |
| sv | Swedish | yes | all | no |
| sw | Swahili | yes | none | no |
| ta | Tamil | yes | none | no |
| th | Thai | yes | none | no |
| tr | Turkish | yes | all | no |
| uk | Ukrainian | yes | all | no |
| vi | Vietnamese | yes | none | no |
| zh | Chinese | yes | none | no |

The reading set is `CHRONOLOGIA_LOCALES` in `ovos_date_parser/__init__.py`. The writer set is `_WRITER_LANGS` in `ovos_date_parser/common.py`, which the package builds from its module and data files.

## Language tags

[linguatag](https://github.com/TigreGotico/linguatag) reads each tag. A tag reads the same in any letter case, with `_` or `-`, and with white space around it.

A reader standardizes the tag, and then replaces its language with the closest locale of `CHRONOLOGIA_LOCALES`, when linguatag finds one. So `deu` reads as `de`, `iw` as `he`, and `no` as `nb`. `CHRONOLOGIA_LOCALES` has no `bs`, so a Bosnian tag reads as the closest locale of the set.

A writer picks the closest language of the writer set with `writer_lang`. So `PT_BR` reaches Portuguese, `no` and `nob` reach Bokmål, `arz` reaches Arabic and `lb` reaches German. Bosnian has its own writer data, and its clock follows the Croatian writer. A tag that no writer language is close to, such as `fil` or `nbl`, has no writer.

The Portuguese writers use the Brazilian forms when the region of the tag is `BR`. A bare `pt` reads as `pt-PT`.

## Limits

- A language with `none` in "Writes" raises `NotImplementedError` in `nice_time`, `nice_date`, `nice_year`, `nice_duration` and `nice_relative_time`. `nice_weekday`, `nice_month` and `nice_day` do not raise: they give the names of the process locale. `nice_duration` with `speech=False` gives digits for every tag.
- `an` and `fy` raise `NotImplementedError` in `nice_duration` and `nice_relative_time`, and `id` and `ms` raise it in `nice_date`, `nice_date_time` and `nice_year`. See [issue 702](https://github.com/OpenVoiceOS/ovos-date-parser/issues/702).
- `id` and `ms` have no weekday or month names. `nice_weekday`, `nice_month` and `nice_day` give the names of the process locale.
- `nice_relative_time` raises `KeyError` for an instant at or before the reference in `ast`, `az`, `ca`, `cs`, `da`, `de`, `es`, `eu`, `fa`, `gl`, `hu`, `it`, `nl`, `pl`, `ru`, `sl`, `sv` and `uk`. See [issue 684](https://github.com/OpenVoiceOS/ovos-date-parser/issues/684).
- `nice_duration` writes a wrong noun or number form after some numbers in some languages. See [issue 836](https://github.com/OpenVoiceOS/ovos-date-parser/issues/836) and, for Polish, [issue 790](https://github.com/OpenVoiceOS/ovos-date-parser/issues/790).
- `nice_relative_time` says a whole number of seconds as a decimal in `pt`, `es`, `gl` and `ca`. See [issue 804](https://github.com/OpenVoiceOS/ovos-date-parser/issues/804).
- Danish writes "minuter" and "en og tredivte". See [issue 749](https://github.com/OpenVoiceOS/ovos-date-parser/issues/749).
- Italian `nice_date_time` writes "alle mezzanotte" at 00:00. See [issue 778](https://github.com/OpenVoiceOS/ovos-date-parser/issues/778).
- `nice_span` has no decade, century or millennium label outside English, except the Arabic and Hebrew decades from the 1920s to the 1990s.

## Notes on single writers

French reads the 12-hour clock by default.

```python
from datetime import datetime
from ovos_date_parser import nice_time

nice_time(datetime(2017, 1, 31, 19, 40), "fr-fr")   # 'huit heures moins vingt'
```

Occitan says "e un quart" and "e mièja" after the hour, and names the next hour with "manca" from 31 minutes on.

```python
from datetime import datetime
from ovos_date_parser import nice_time

nice_time(datetime(2023, 6, 5, 13, 15), "oc")   # 'una ora e un quart'
nice_time(datetime(2023, 6, 5, 17, 30), "oc")   # 'cinc oras e mièja'
```

Romanian and Asturian say the quarter hours as phrases.

```python
from datetime import datetime
from ovos_date_parser import nice_time

nice_time(datetime(2023, 6, 5, 8, 15), "ro")                      # 'opt și un sfert'
nice_time(datetime(2023, 6, 5, 7, 45), "ast", use_24hour=False)   # 'les ocho menos cuartu'
```

Norwegian Bokmål uses the tens-first number forms.

```python
from datetime import datetime
from ovos_date_parser import nice_year

nice_year(datetime(2021, 1, 1), "nb")   # 'to tusen og tjueen'
nice_year(datetime(1984, 1, 1), "nb")   # 'nitten hundre og åttifire'
```

[Delegated writers](delegating-writers.md) gives the rules of the languages that write through chronologia, with their sources.

---
[← Prev](helpers.md) · [Home](index.md) · [Next →](writers.md)
