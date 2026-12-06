"""The nl date and year of nice_date, nice_date_time and nice_year answer from
chronologia.spoken. No comma stands before the year in a date. The years where
legacy and chronologia differ ("elf een" and "elfhonderdeen", "een" and "één")
stay legacy, with the comma. nice_time answers from chronologia: the minutes 16 to
44 count from the half hour ("tien voor halfvier"). Midnight and
ovos_date_parser.spoken stay legacy."""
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
    assert nice_year(datetime(1101, 1, 1), lang) == "elf een"
    assert nice_year(datetime(2150, 1, 1), lang) == "eenentwintig vijftig"
    assert nice_year(datetime(2001, 1, 1), lang) == "tweeduizend een"
    assert nice_year(datetime(5001, 1, 1), lang) == "vijfduizend een"
    assert nice_date(datetime(2150, 3, 28), lang) == \
        "zaterdag, achtentwintig maart, eenentwintig vijftig"


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
@pytest.mark.parametrize("year,words", [
    (1984, "negentien vierentachtig"),
    (1110, "elf tien"),
    (1500, "vijftienhonderd"),
    (2050, "tweeduizend vijftig"),
    (3050, "drieduizend vijftig"),
])
def test_years_equal_to_legacy_answer_from_chronologia(lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words
    assert chronologia_spoken.spoken_year(lang, year) == words


def test_date_in_paired_year_has_no_comma():
    assert nice_date(datetime(1984, 3, 28), "nl-NL") == \
        "woensdag, achtentwintig maart negentien vierentachtig"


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


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_nice_time_calls_chronologia(monkeypatch, lang):
    monkeypatch.setattr(_delegate.spoken, "spoken_time",
                        lambda *args, **kwargs: "tijd stub")
    assert nice_time(datetime(2024, 1, 1, 15, 40), lang) == "tijd stub"
    assert nice_time(datetime(2024, 1, 1, 15, 40), lang,
                     use_ampm=True) == "tijd stub"


@pytest.mark.parametrize("dt,ampm,text", [
    # e-ANS 7.1.3.1: the minutes 16 to 44 count from the half hour
    (datetime(2024, 1, 1, 15, 20), False, "tien voor halfvier"),
    (datetime(2024, 1, 1, 15, 40), True, "tien over halfvier 's middags"),
    (datetime(2024, 1, 1, 13, 22), False, "acht voor halftwee"),
    # Taaladvies: "halfvier" and "half vier" are both correct
    (datetime(2024, 1, 1, 15, 30), False, "halfvier"),
    (datetime(2024, 1, 1, 0, 30), False, "halfeen"),
    (datetime(2024, 1, 1, 15, 10), False, "tien over drie"),
])
def test_nice_time_words(dt, ampm, text):
    assert nice_time(dt, "nl-NL", use_ampm=ampm) == text


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_midnight_stays_legacy(monkeypatch, lang):
    monkeypatch.setattr(_delegate.spoken, "spoken_time",
                        lambda *args, **kwargs: "tijd stub")
    assert nice_time(datetime(2024, 1, 1, 0, 0), lang) == "Middernacht"
    assert nice_time(datetime(2024, 1, 1, 0, 0), lang,
                     use_24hour=True) == "nul uur"


def test_date_time_joins_the_delegated_time():
    assert nice_date_time(datetime(2024, 3, 7, 15, 20), "nl",
                          datetime(2024, 1, 1)) == \
        "donderdag, zeven maart om tien voor halfvier"
    assert nice_date_time(datetime(2024, 3, 7, 0, 0), "nl",
                          datetime(2024, 1, 1)) == \
        "donderdag, zeven maart om Middernacht"


def test_spoken_api_stays_legacy():
    # chronologia says "tweeduizend één"
    assert spoken.spoken_year("nl", 2001) == "tweeduizend een"
