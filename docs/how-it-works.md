# How it works

<!-- agent-hint
covers: which calls pass to chronologia, which code writes each language, and the path of a call through the package
source: ovos_date_parser/__init__.py, ovos_date_parser/common.py, ovos_date_parser/holidays.py, ovos_date_parser/_delegate.py
generated: no
verify: python3 docs/check_examples.py
see: api.md, writers.md, languages.md, delegating-writers.md
-->

This page shows what happens in the package when you call a public function: which calls pass to chronologia, and which code writes each language.

## Two halves

The reading half turns text into values. It is a layer over [chronologia](https://github.com/TigreGotico/chronologia). `extract_datetime` and `extract_duration` normalize the language tag and call chronologia for each locale in `CHRONOLOGIA_LOCALES`. The layer adds the `datetime` shape of the answer, the leftover text, named holidays, the `default_time`, `resolution` and `replace_token` options, and the two span scans.

A locale outside the set has two different answers. `extract_datetime` goes to [dateparser](https://dateparser.readthedocs.io). `extract_duration` answers `(None, text)`.

The writing half turns values into words. A writer call takes one of these sources:

- `chronologia.spoken`, for the languages and shapes in the `DELEGATED` table of `_delegate.py`. See [Delegated writers](delegating-writers.md).
- A function in a module `dates_<code>.py`, in `_delegate.py` or in `__init__.py`.
- A shared writer that reads `res/<code>/date_time.json` or `res/<code>/date_words.json`.

The number words of most writers come from [ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser). The shared date writer takes its number words from the `number` section of `date_time.json`.

## The path of a call

```mermaid
flowchart TD
    X["extract_datetime"] --> L["closest locale<br/>of the tag"]
    L --> C{"locale in<br/>CHRONOLOGIA_LOCALES?"}
    C -- yes --> CH["chronologia.extract_timespan"]
    C -- no --> DP["dateparser"]
    CH --> R{"date found?"}
    DP --> R
    R -- no --> H["holiday layer"]
    R -- yes --> O{"locale outside the set and<br/>date taken from a<br/>holiday name?"}
    O -- yes --> H
    O -- no --> A["datetime and leftover text"]
    H --> A2["holiday answer, the first<br/>answer, or None"]
    DU["extract_duration"] --> C2{"locale in<br/>CHRONOLOGIA_LOCALES?"}
    C2 -- yes --> CHD["chronologia.extract_duration<br/>then convert_duration"]
    C2 -- no --> NONE["None and the text"]
    N["nice_time, nice_date, nice_year"] --> D{"delegated shape?"}
    D -- yes --> S["chronologia.spoken"]
    D -- no --> W["writer_lang picks<br/>the legacy writer"]
```

`nice_time` asks the delegation table only when `speech` is true. With `speech=False`, `res/display_time.json` gives the clock string for the languages that it lists.

## Which calls pass to chronologia

| Call | Path | Outside `CHRONOLOGIA_LOCALES` |
|---|---|---|
| `extract_datetime` | chronologia | dateparser, then the holiday layer |
| `extract_duration` | chronologia | `(None, text)` |
| `extract_datetime_spans`, `extract_duration_spans` | repeated calls of the two functions above | the same answers |
| `holidays.extract_holiday_span`, `holidays.extract_holiday_date` | chronologia holiday rules | the holiday names that chronologia has for the language |
| `extract_timespan`, `explain` | names that chronologia defines | chronologia decides |
| `extract_datetime_<code>`, `extract_duration_<code>` | deprecated names over the two reading functions | not defined |

## Which code writes each language

[Language writers](writers.md) lists the module and the data files of each of the 40 writers. [Languages](languages.md#support-table) says which functions a language does not write.

---
[← Prev](getting-started.md) · [Home](index.md) · [Next →](api.md)
