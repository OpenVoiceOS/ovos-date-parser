# -*- coding: utf-8 -*-
"""bn and mwr are read by chronologia.

The anchor is Wednesday 2026-06-10 10:00. Expected values are worked out by
hand from it.
"""
from datetime import datetime

import pytest

from ovos_date_parser import CHRONOLOGIA_LOCALES, extract_datetime

ANCHOR = datetime(2026, 6, 10, 10, 0)


@pytest.mark.parametrize("lang", ["bn", "mwr"])
def test_the_locale_is_routed(lang):
    assert lang in CHRONOLOGIA_LOCALES


@pytest.mark.parametrize("text,lang,expected", [
    ("আগামীকাল", "bn", datetime(2026, 6, 11, 0, 0)),
    ("আজ সকাল নয়টায় দুধওয়ালা আসবে।", "bn", datetime(2026, 6, 10, 9, 0)),
    ("म्हैं आज बजार जासूं", "mwr", datetime(2026, 6, 10, 0, 0)),
    ("2 दिन पछै", "mwr", datetime(2026, 6, 12, 10, 0)),
])
def test_extract_datetime_reads_the_locale(text, lang, expected):
    got = extract_datetime(text, lang, anchorDate=ANCHOR)
    assert got is not None, text
    assert got[0] == expected


def test_a_sentence_leaves_the_words_around_the_date():
    got = extract_datetime("আজ সকাল নয়টায় দুধওয়ালা আসবে।", "bn",
                           anchorDate=ANCHOR)
    assert got[1] == "দুধওয়ালা আসবে"
