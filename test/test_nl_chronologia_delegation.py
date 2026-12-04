"""The nl date and year of nice_date, nice_date_time and nice_year answer from
chronologia.spoken. No comma stands before the year in a date. The years that
legacy reads in pairs ("negentien vierentachtig") or with "een" for one stay
legacy, with the comma. nice_time and ovos_date_parser.spoken stay legacy."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import (_delegate, nice_date, nice_date_time, nice_time,
                              nice_year)
from ovos_date_parser import spoken


@pytest.fixture
def stubbed(monkeypatch):
    tags = ("nl", "nl-NL", "nl-BE", "nl-SR")
    writes = {tag: chronologia_spoken.writes(tag) for tag in tags}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_year",
                        lambda *args, **kwargs: "jaar stub")
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_date",
                        lambda *args, **kwargs: "datum stub")
    yield
    monkeypatch.undo()
    _delegate.chronologia_tag.cache_clear()


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_writers_call_chronologia(stubbed, lang):
    assert nice_year(datetime(2024, 1, 1), lang) == "jaar stub"
    assert nice_date(datetime(2024, 3, 28), lang) == "datum stub, datum stub"
    assert nice_date_time(datetime(2024, 3, 28, 13, 22), lang,
                          datetime(2020, 1, 1), use_24hour=True) == \
        "datum stub, datum stub om dertien uur tweeëntwintig"


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_paired_years_stay_legacy(stubbed, lang):
    assert nice_year(datetime(1984, 1, 1), lang) == "negentien vierentachtig"
    assert nice_year(datetime(2001, 1, 1), lang) == "tweeduizend een"
    assert nice_date(datetime(1984, 3, 28), lang) == \
        "woensdag, achtentwintig maart, negentien vierentachtig"


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
@pytest.mark.parametrize("when,expected", [
    (datetime(2024, 3, 28), "donderdag, achtentwintig maart tweeduizend vierentwintig"),
    (datetime(2026, 1, 1), "donderdag, één januari tweeduizend zesentwintig"),
    (datetime(1066, 10, 14), "zondag, veertien oktober duizend zesenzestig"),
])
def test_nice_date_has_no_comma_before_the_year(lang, when, expected):
    assert nice_date(when, lang) == expected


def test_nice_date_with_a_reference_date():
    # every day names its month
    assert nice_date(datetime(2024, 3, 28), "nl", datetime(2024, 3, 1)) == \
        "donderdag, achtentwintig maart"
    assert nice_date(datetime(2024, 3, 5), "nl", datetime(2024, 3, 20)) == \
        "dinsdag, vijf maart"
    assert nice_date(datetime(2024, 3, 28), "nl", datetime(2024, 3, 29)) == \
        "gisteren"


@pytest.mark.parametrize("year,words", [(2024, "tweeduizend vierentwintig"),
                                        (2000, "tweeduizend"),
                                        (1000, "duizend")])
def test_nice_year_words(year, words):
    assert nice_year(datetime(year, 1, 1), "nl-NL") == words


def test_time_and_spoken_api_stay_legacy():
    assert nice_time(datetime(2024, 1, 1, 15, 40), "nl") == \
        "twintig voor vier"
    # chronologia says "tweeduizend één"
    assert spoken.spoken_year("nl", 2001) == "tweeduizend een"
