# ovos-date-parser

<!-- agent-hint
covers: what the package does, how to install it, a first example, and where the docs are
source: ovos_date_parser/__init__.py, pyproject.toml, test/format_tests/test_format_en.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md, docs/getting-started.md, docs/api.md, docs/languages.md
-->

**This package is deprecated.** Use [chronologia](https://github.com/TigreGotico/chronologia) for dates, times and lengths of time, and [numtag](https://github.com/TigreGotico/numtag) for numbers. This package gets no new languages and no fixes. [Move to chronologia](docs/migration.md) gives the replacement of each function.

This library turns date, time and duration phrases into `datetime` and `timedelta` values. It turns those values back into words. It reads 65 locales through [chronologia](https://github.com/TigreGotico/chronologia) and writes 40 languages with its own `nice_*` functions.

It is a plain Python package, and it needs no running voice assistant. [OpenVoiceOS](https://openvoiceos.org) skills use it.

## Install

```bash
uv pip install --prerelease=allow ovos-date-parser
```

The stable release on PyPI does not read dates through chronologia, so allow prereleases.

## Example

```python
from datetime import datetime
from ovos_date_parser import extract_datetime, extract_duration, nice_time, nice_duration

when, rest = extract_datetime("tomorrow", "en", anchorDate=datetime(2017, 6, 27, 13, 4))
print(when, repr(rest))  # 2017-06-28 00:00:00 ''

delta, rest = extract_duration("It will take about 2 hours and 30 minutes", "en-us")
print(delta, repr(rest))  # 2:30:00 'It will take about'

print(nice_time(datetime(2017, 1, 31, 13, 22), "en"))  # one twenty-two
print(nice_duration(61, "en"))  # one minute one second
```

`anchorDate` is the reference time for relative phrases. Without it, the current local time applies.

## Documentation

| Page | What you get there |
|---|---|
| [Move to chronologia](docs/migration.md) | The chronologia call that replaces each function |
| [Getting started](docs/getting-started.md) | Read a date and a duration, write them as words, and change the language |
| [How it works](docs/how-it-works.md) | The path of a call and the engine behind each function |
| [API reference](docs/api.md) | Each public function, its signature and its defaults |
| [Calendar helpers](docs/helpers.md) | Calendar ranges, seasons, era phrases and scoped dates |
| [Languages](docs/languages.md) | The languages that read, the languages that write, and the limits |
| [Language writers](docs/writers.md) | The module, the data files and the functions of each writer |
| [Delegated writers](docs/delegating-writers.md) | Which writers call chronologia, and the rules with their sources |
| [Adding a language](docs/adding-a-language.md) | The reading path and the writing path for one more language |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/date-parser/) | The date parser in the context of OpenVoiceOS |

Runnable scripts are in [`examples/`](examples/).

## Related projects

- [chronologia](https://github.com/TigreGotico/chronologia) reads the dates, times and durations for this library. `chronologia.spoken` writes many of the spoken forms.
- [ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser) supplies number words to the writers. [numtag](https://github.com/TigreGotico/numtag) replaces it.

## License

Apache 2.0. See [LICENSE](LICENSE).
