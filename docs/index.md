# Documentation index

<!-- agent-hint
covers: the list of each page under docs/ in reading order
source: ovos_date_parser/__init__.py, ovos_date_parser/common.py, docs/check_examples.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, ../AGENTS.md
-->

The package is deprecated. [Move to chronologia](migration.md) gives the replacement of each function.

`ovos-date-parser` reads date, time and duration phrases in 65 locales and writes values as words in 40 languages.

The [README](../README.md) holds the install command and a first example. The pages below are in reading order.

| Page | What you get there |
|---|---|
| [Move to chronologia](migration.md) | The chronologia call that replaces each public function, and what differs |
| [Getting started](getting-started.md) | Five steps from the install to a date in a second language |
| [How it works](how-it-works.md) | The path of a call and the engine behind each function |
| [API reference](api.md) | Each public function, its signature, its defaults and its errors |
| [Calendar helpers](helpers.md) | Calendar ranges, seasons, era phrases, scoped dates and the chronologia names |
| [Languages](languages.md) | One table of the languages that read and write, the tag rules and the limits |
| [Language writers](writers.md) | The module, the data files and the functions of each of the 40 writers |
| [Delegated writers](delegating-writers.md) | Which writers call chronologia, and the rules of each language with their sources |
| [Adding a language](adding-a-language.md) | The reading path, the writing path and the tests |

The script [`check_examples.py`](check_examples.py) compares the tables and the example outputs of these pages with the source and the tests. It needs Python only:

```bash
python3 docs/check_examples.py
```
