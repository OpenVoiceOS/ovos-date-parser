"""Equal instants give the language's word for "now" through nice_relative_time.

Sources for the words: CLDR 48, dateFields.json, field "second",
"relative-type-0"; for en and pt also the date_words.json they had before.
"""
import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import ovos_date_parser
from ovos_date_parser import nice_relative_time

INSTANT = datetime(2024, 1, 5, 15, 30)
WORDS = sorted((Path(ovos_date_parser.__file__).parent / "res").glob("*/date_words.json"))

NOW = [
    ("ast", "agora"), ("az", "indi"), ("ca", "ara"), ("cs", "nyní"), ("da", "nu"),
    ("de", "jetzt"), ("en", "now"), ("es", "ahora"), ("eu", "orain"), ("fa", "اکنون"),
    ("gl", "agora"), ("hu", "most"), ("it", "ora"), ("nl", "nu"), ("pl", "teraz"),
    ("pt", "agora"), ("ru", "сейчас"), ("sl", "zdaj"), ("sv", "nu"), ("uk", "зараз"),
]


@pytest.mark.parametrize("lang,now", NOW)
def test_equal_instants_are_now(lang, now):
    assert nice_relative_time(INSTANT, INSTANT, lang) == now


@pytest.mark.parametrize("lang,now", NOW)
def test_a_past_instant_is_now(lang, now):
    assert nice_relative_time(INSTANT - timedelta(hours=1), INSTANT, lang) == now


@pytest.mark.parametrize("path", WORDS, ids=lambda p: p.parent.name)
def test_every_language_has_a_word_for_now(path):
    assert json.loads(path.read_text(encoding="utf-8")).get("now")
