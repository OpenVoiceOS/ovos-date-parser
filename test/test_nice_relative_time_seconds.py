"""Whole seconds read as a whole number in nice_relative_time."""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import nice_relative_time

REF = datetime(2024, 1, 5, 15, 30)


@pytest.mark.parametrize("lang,seconds,expected", [
    ("it", 60, "sessanta secondi"),
    ("fr", 60, "soixante secondes"),
    ("pt", 60, "sessenta segundos"),
    ("es", 60, "sesenta segundos"),
    ("ca", 60, "seixanta segons"),
    ("gl", 60, "sesenta segundos"),
])
def test_whole_seconds(lang, seconds, expected):
    assert nice_relative_time(REF + timedelta(seconds=seconds), REF, lang) == expected

