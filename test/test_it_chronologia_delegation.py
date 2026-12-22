"""The it spoken writers answer from chronologia.spoken, except the 12-hour
phrase, which chronologia reads differently on the hours 0 and 12.

The date and the year of nice_date, nice_date_time and nice_year answer from
chronologia too. An Italian year is one word, and no comma stands before it
(Accademia della Crusca, consulenza 86, Serianni: "l'undici ottobre
millenovecentoottantanove", "il primo febbraio duemilatré"). nice_time answers
from chronologia too."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import (AstroDate, _delegate, nice_date, nice_date_time,
                              nice_time, nice_year)
from ovos_date_parser import spoken

TIMES = [(0, 0), (0, 15), (1, 5), (2, 30), (6, 45), (9, 59), (11, 55),
         (12, 0), (12, 30), (13, 1), (14, 20), (15, 35), (17, 40), (18, 50),
         (19, 15), (21, 45), (22, 5), (23, 55), (23, 59), (7, 10)]


@pytest.mark.parametrize("hour,minute", TIMES)
@pytest.mark.parametrize("lang", ["it", "it-IT", "it-CH", "it-SM"])
def test_spoken_time_digits_equals_chronologia(lang, hour, minute):
    written = "it" if lang == "it-SM" else lang
    expected = chronologia_spoken.spoken_time(written, hour, minute,
                                              clock="24h", style="digits")
    assert spoken.spoken_time(lang, hour, minute) == expected


@pytest.mark.parametrize("lang", ["it", "it-IT", "it-CH", "it-SM"])
def test_writers_call_chronologia(monkeypatch, lang):
    # writes() calls the writers, so fix its answer before stubbing them
    writes = {tag: chronologia_spoken.writes(tag)
              for tag in ("it", "it-IT", "it-CH", "it-SM")}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    for name in ("spoken_time", "spoken_date", "spoken_year"):
        monkeypatch.setattr(spoken._chronologia_spoken, name,
                            lambda *args, **kwargs: "from chronologia")
    try:
        assert spoken.spoken_time(lang, 14, 30) == "from chronologia"
        assert spoken.spoken_date(lang, day=1, month=5) == "from chronologia"
        assert spoken.spoken_year(lang, 2024) == "from chronologia"
    finally:
        monkeypatch.undo()
        _delegate.chronologia_tag.cache_clear()


def test_delegated_text_is_the_expected_words():
    assert spoken.spoken_time("it-IT", 14, 30) == "quattordici e trenta"
    assert spoken.spoken_time("it-IT", 21, 0) == "ventuno"
    assert spoken.spoken_year("it-IT", 1984) == "millenovecentottantaquattro"
    assert spoken.spoken_date("it-IT", day=1, month=5, year=2024, weekday=2) \
        == "mercoledì primo maggio duemilaventiquattro"


def test_12h_phrase_stays_legacy():
    # chronologia says "mezzanotte" without a day period
    assert spoken.spoken_time("it-IT", 0, 15, clock="12h",
                              style="phrase") == "dodici e un quarto"
    assert spoken.spoken_time("it-IT", 0, 15, clock="12h", style="phrase",
                              period=True) == "mezzanotte e un quarto"


def test_nice_time_24h():
    # Treccani "mezzogiorno": "delle ore dodici"; the minutes 1 to 9 keep "zero"
    assert nice_time(datetime(2024, 5, 6, 17, 0), "it-IT",
                     use_24hour=True) == "diciassette"
    assert nice_time(datetime(2024, 5, 6, 9, 5), "it-IT",
                     use_24hour=True) == "nove e zero cinque"


@pytest.mark.parametrize("lang", ["it", "it-IT", "it-CH"])
@pytest.mark.parametrize("year,words", [
    (1988, "millenovecentottantotto"),
    (2024, "duemilaventiquattro"),
    (2003, "duemilatré"),
    (1999, "millenovecentonovantanove"),
    (2100, "duemilacento"),
])
def test_nice_year_is_one_word(lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words


@pytest.mark.parametrize("lang", ["it", "it-IT", "it-CH"])
@pytest.mark.parametrize("when,expected", [
    (datetime(2024, 3, 28), "giovedì, ventotto marzo duemilaventiquattro"),
    (datetime(2003, 2, 1), "sabato, primo febbraio duemilatré"),
    (datetime(1989, 10, 11), "mercoledì, undici ottobre millenovecentottantanove"),
])
def test_nice_date_has_no_comma_before_the_year(lang, when, expected):
    assert nice_date(when, lang) == expected


def test_nice_date_without_weekday():
    assert nice_date(datetime(1989, 10, 11), "it-IT",
                     include_weekday=False) == \
        "undici ottobre millenovecentottantanove"


def test_nice_date_with_a_reference_date():
    now = datetime(2020, 1, 1)
    assert nice_date(datetime(2024, 3, 28), "it-IT", now) == \
        "giovedì, ventotto marzo duemilaventiquattro"
    # same year: no year; a later day of the same month: no month
    assert nice_date(datetime(2020, 3, 28), "it-IT", now) == \
        "sabato, ventotto marzo"
    assert nice_date(datetime(2020, 1, 28), "it-IT", now) == \
        "martedì, ventotto"
    # a day of the reference month on or before the reference day keeps the month
    assert nice_date(datetime(2020, 3, 5), "it-IT", datetime(2020, 3, 20)) == \
        "giovedì, cinque marzo"


def test_relative_day_words_stay_legacy():
    now = datetime(2024, 3, 28)
    assert nice_date(now, "it-IT", now) == "oggi"
    assert nice_date(datetime(2024, 3, 29), "it-IT", now) == "domani"
    assert nice_date(datetime(2024, 3, 27), "it-IT", now) == "ieri"


def test_nice_date_time_joins_the_date_and_the_legacy_time():
    assert nice_date_time(datetime(2024, 3, 28, 17, 5), "it-IT",
                          datetime(2020, 1, 1)) == \
        "giovedì, ventotto marzo duemilaventiquattro alle cinque e zero cinque"


@pytest.mark.parametrize("call", [
    lambda: nice_year(datetime(1984, 1, 1), "it-IT", bc=True),
    lambda: nice_year(AstroDate(-299, 3, 5), "it-IT"),
    lambda: nice_date(AstroDate(10000, 3, 5), "it-IT"),
])
def test_bc_and_astro_years_stay_legacy(monkeypatch, call):
    def refuse(*args, **kwargs):
        raise AssertionError("chronologia must not write this shape")
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_year", refuse)
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_date", refuse)
    call()


def test_years_1001_to_1099_stay_legacy():
    # legacy "mille e sessantasei"; chronologia drops the "e"
    assert nice_year(datetime(1066, 1, 1), "it-IT") == "mille e sessantasei"
    assert nice_date(datetime(1066, 3, 28), "it-IT") == \
        "mercoledì, ventotto marzo, mille e sessantasei"


@pytest.mark.parametrize("lang", ["it-IT", "it-SM"])
def test_nice_writers_call_chronologia(monkeypatch, lang):
    writes = {tag: chronologia_spoken.writes(tag)
              for tag in ("it", "it-IT", "it-SM")}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_year",
                        lambda *args, **kwargs: "anno stub")
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_date",
                        lambda *args, **kwargs: "data stub")
    try:
        assert nice_year(datetime(1988, 1, 1), lang) == "anno stub"
        assert nice_date(datetime(2024, 3, 28), lang) == "data stub, data stub"
        assert nice_date_time(datetime(2024, 3, 28, 17, 5), lang,
                              datetime(2020, 1, 1)) == \
            "data stub, data stub alle cinque e zero cinque"
    finally:
        monkeypatch.undo()
        _delegate.chronologia_tag.cache_clear()


def test_tag_without_chronologia_writer_has_no_writer(monkeypatch):
    monkeypatch.setattr(_delegate.spoken, "writes", lambda tag: False)
    _delegate.chronologia_tag.cache_clear()
    try:
        assert _delegate.chronologia_tag("time_clock", "it-IT") is None
        with pytest.raises(NotImplementedError):
            nice_time(datetime(2024, 5, 6, 14, 30), "it-IT", use_ampm=True)
    finally:
        monkeypatch.undo()
        _delegate.chronologia_tag.cache_clear()


def test_unsupported_form_is_the_package_error(monkeypatch):
    def unsupported(tag, *args, **kwargs):
        raise chronologia_spoken.UnsupportedForm(tag, "time", "test")

    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_time",
                        unsupported)
    try:
        with pytest.raises(spoken.UnsupportedForm):
            spoken.spoken_time("it-IT", 14, 30)
    finally:
        # writes() calls the stub, so the cached tags are wrong
        monkeypatch.undo()
        _delegate.chronologia_tag.cache_clear()


@pytest.mark.parametrize("lang", ["it-SM", "it-VA", "pt-AO", "pt-MZ"])
def test_a_region_with_no_table_row_takes_the_language_reading(lang):
    language = lang.split("-")[0]
    assert spoken.spoken_date(lang, day=3, month=5) == spoken.spoken_date(language, day=3, month=5)
    assert spoken.spoken_time(lang, 8, 30) == spoken.spoken_time(language, 8, 30)
    assert spoken.spoken_year(lang, 2026) == spoken.spoken_year(language, 2026)


def test_a_region_with_no_table_row_reads_like_the_language():
    assert spoken.spoken_date("it-SM", month=5) == "maggio"
    assert nice_date(datetime(2024, 3, 28), lang="it-SM") == \
        "giovedì, ventotto marzo duemilaventiquattro"


def test_a_listed_region_with_a_legacy_difference_stays_legacy():
    assert nice_date(datetime(2024, 3, 28), lang="fr-CH") == \
        "jeudi vingt-huit mars deux-mille-vingt-quatre"
