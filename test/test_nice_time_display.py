"""nice_time(speech=False) of the moved languages equals the legacy writers.

``data/nice_time_display.json.gz`` holds, per language, the legacy output for
every minute of the day and each (use_24hour, use_ampm) pair; see
``data/gen_nice_time_display.py``.
"""
import gzip
import json
from datetime import datetime
from pathlib import Path

import pytest

import ovos_date_parser as odp
from ovos_date_parser.common import _display_data

with gzip.open(Path(__file__).parent / "data" / "nice_time_display.json.gz",
               "rt", encoding="utf-8") as f:
    FROZEN = json.load(f)
COMBOS = [(False, False), (False, True), (True, False), (True, True)]
#: day-period words and the like: no generic format
KEEP_LEGACY = {"az"}


def test_moved_languages_are_the_generic_ones():
    assert set(_display_data()) == set(FROZEN) - KEEP_LEGACY


@pytest.mark.parametrize("code", sorted(set(FROZEN) - KEEP_LEGACY))
def test_display_equals_legacy(code):
    for (h24, ampm), rows in zip(COMBOS, FROZEN[code]):
        got = [odp.display_time(
            datetime(2024, 1, 1, m // 60, m % 60), code, h24, ampm)
            for m in range(1440)]
        assert got == rows


@pytest.mark.parametrize("code", sorted(KEEP_LEGACY))
def test_legacy_languages_have_no_generic_path(code):
    assert odp.display_time(datetime(2024, 1, 1, 9, 5), code, False, True) is None


@pytest.mark.parametrize("tag,code", [("pt-BR", "pt"), ("es-MX", "es"),
                                      ("en-US", "en"), ("no", "nb"),
                                      ("fr-CH", "fr"), ("ca-ES", "ca")])
def test_region_tags_follow_their_language(tag, code):
    for (h24, ampm), rows in zip(COMBOS, FROZEN[code]):
        for m in (0, 65, 725, 905, 1439):
            dt = datetime(2024, 1, 1, m // 60, m % 60)
            assert odp.nice_time(dt, tag, speech=False, use_24hour=h24,
                                 use_ampm=ampm) == rows[m]


def test_nice_time_display_hits_the_table():
    dt = datetime(2024, 1, 1, 15, 30)
    assert odp.nice_time(dt, "sv", speech=False, use_ampm=True) == "03:30 PM"
    assert odp.nice_time(dt, "en", speech=False, use_ampm=True) == "3:30 PM"
    assert odp.nice_time(dt, "pl", speech=False) == "15:30"
