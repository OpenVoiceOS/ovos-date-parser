# ovos-date-parser: agent guide

`ovos-date-parser` reads date, time and duration phrases through [chronologia](https://github.com/TigreGotico/chronologia) and writes values back as words. Read [docs/index.md](docs/index.md) for the pages.

## Repository map

| Path | Holds |
|---|---|
| `ovos_date_parser/__init__.py` | The public functions, `CHRONOLOGIA_LOCALES`, the dispatch of each `nice_*` function and the deprecated reader names |
| `ovos_date_parser/_delegate.py` | The `DELEGATED` table, the calls to `chronologia.spoken`, and the Catalan, Arabic and Basque clocks |
| `ovos_date_parser/common.py` | The writer set, `writer_lang` and the shared duration and relative-time writers |
| `ovos_date_parser/duration.py` | `DurationResolution` and `convert_duration` |
| `ovos_date_parser/spoken.py` | `spoken_time`, `spoken_date` and `spoken_year` for nl, it and pt |
| `ovos_date_parser/holidays.py` | Named holidays through chronologia |
| `ovos_date_parser/dates_<code>.py` | The writer functions of one language |
| `ovos_date_parser/res/` | The data of the shared writers and the display strings |
| `ovos_date_parser/locale/<code>/*.voc` | Phrase files that replace chronologia's, file by file |
| `test/` | The tests. Writer tests are in `test/format_tests/` and `test/test_dates_*.py` |
| `docs/` | The documentation and `check_examples.py` |
| `examples/` | Runnable scripts |

## Setup and tests

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest pytest-timeout pytest-cov
.venv/bin/python -m pytest test
.venv/bin/python -m pytest test --cov=ovos_date_parser
python3 docs/check_examples.py
```

- `.github/workflows/build_tests.yml` runs `test/` and the OpenVoiceOS docs check.
- `.github/workflows/coverage.yml` runs `test/` with coverage of `ovos_date_parser`.
- No workflow runs `docs/check_examples.py`. Run it after a change to the code or the docs.

## Rules that a test or a workflow enforces

1. An import of the package writes nothing to `HOME`, does not import `ovos_config` and builds no phrase table (`test/test_import_side_effects.py`).
2. The version block of `version.py` holds four integer literals, and each `res/` JSON file is package data (`test/test_packaging.py`). Each imported distribution is a declared dependency.
3. Each locale of `CHRONOLOGIA_LOCALES` reads through chronologia (`test/test_chronologia_routing.py`). A reading defect belongs in chronologia.
4. Each language of the last `LANGS` list in `test/test_lang_parity.py` writes each function of that test.
5. The deprecated reader names warn and name the next major version (`test/test_deprecated_readers.py`).
6. The release workflow `.github/workflows/release_workflow.yml` sets `version.py`. Do not edit it by hand.

## Rules of the docs

- A writer takes each word from a source. Put the source beside the table, and in [docs/delegating-writers.md](docs/delegating-writers.md) for a delegated language.
- Take each expected string of a test from a source, not from the output of the code.
- An example output in the docs is a value that a test asserts. Add the pair to `PINS` in `docs/check_examples.py`.
- To add a language, follow [docs/adding-a-language.md](docs/adding-a-language.md).
