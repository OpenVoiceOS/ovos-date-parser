"""The German date and year answer from chronologia.spoken. The ordinal day
takes the strong declension, no comma stands before the year, de-AT says
"Jänner" and de-CH writes "ss" for "ß". nice_time on the 24-hour clock answers
from chronologia: "Uhr", no day period. The 12-hour nice_time stays
legacy."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import (_delegate, nice_date, nice_date_time, nice_time,
                              nice_year)
from ovos_date_parser import spoken


@pytest.fixture
def stubbed(monkeypatch):
    tags = ("de", "de-DE", "de-AT", "de-CH")
    writes = {tag: chronologia_spoken.writes(tag) for tag in tags}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    calls = []

    def spoken_date(tag, **kwargs):
        calls.append((tag, kwargs))
        return "Datum stub"

    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_year",
                        lambda *args, **kwargs: "Jahr stub")
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_date",
                        spoken_date)
    yield calls
    monkeypatch.undo()
    _delegate.chronologia_tag.cache_clear()


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT", "de-CH"])
def test_nice_year_calls_chronologia(stubbed, lang):
    assert nice_year(datetime(1984, 1, 1), lang) == "Jahr stub"


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT", "de-CH"])
def test_nice_date_calls_chronologia_standalone(stubbed, lang):
    assert nice_date(datetime(2024, 3, 28), lang) == "Datum stub"
    assert stubbed == [(stubbed[0][0], {"day": 28, "month": 3, "year": 2024,
                                        "weekday": 3, "standalone": True})]


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT"])
@pytest.mark.parametrize("year,words", [(107, "hundertsieben"),
                                        (150, "hundertfünfzig"),
                                        (199, "hundertneunundneunzig"),
                                        (1000, "tausend"),
                                        (1040, "tausendvierzig"),
                                        (1066, "tausendsechsundsechzig")])
def test_hundred_and_thousand_years(lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words
    assert chronologia_spoken.spoken_year(lang, year) == words


def test_swiss_hundred_years_ss():
    assert nice_year(datetime(130, 1, 1), "de-CH") == "hundertdreissig"


def test_austrian_january_in_year_1050():
    assert nice_date(datetime(1050, 1, 21), "de-AT") == \
        "Montag, einundzwanzigster Jänner tausendfünfzig"


@pytest.mark.parametrize("day,words", [
    (datetime(1050, 5, 30), "Donnerstag, dreissigster Mai tausendfünfzig"),
    (datetime(1050, 1, 31),
     "Donnerstag, einunddreissigster Januar tausendfünfzig"),
])
def test_swiss_day_ss_in_year_1050(day, words):
    assert nice_date(day, "de-CH") == words


def test_date_in_year_1050_has_no_comma_before_year():
    assert nice_date(datetime(1050, 3, 28), "de-DE") == \
        "Donnerstag, achtundzwanzigster März tausendfünfzig"


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT", "de-CH"])
def test_date_words(lang):
    assert nice_date(datetime(2024, 3, 28), lang) == \
        "Donnerstag, achtundzwanzigster März zweitausendvierundzwanzig"


def test_first_of_month():
    assert nice_date(datetime(2024, 5, 1), "de-DE") == \
        "Mittwoch, erster Mai zweitausendvierundzwanzig"


def test_date_without_weekday():
    assert nice_date(datetime(2024, 3, 28), "de-DE",
                     include_weekday=False) == \
        "achtundzwanzigster März zweitausendvierundzwanzig"


def test_austrian_january():
    assert nice_date(datetime(2025, 1, 21), "de-AT") == \
        "Dienstag, einundzwanzigster Jänner zweitausendfünfundzwanzig"
    assert nice_date(datetime(2025, 1, 21), "de-DE") == \
        "Dienstag, einundzwanzigster Januar zweitausendfünfundzwanzig"


def test_swiss_ss():
    assert nice_date(datetime(2024, 3, 30), "de-CH") == \
        "Samstag, dreissigster März zweitausendvierundzwanzig"
    assert nice_year(datetime(1930, 1, 1), "de-CH") == \
        "neunzehnhundertdreissig"


@pytest.mark.parametrize("now,text", [
    # same year: no year
    (datetime(2024, 7, 1), "Donnerstag, achtundzwanzigster März"),
    # same month, later day: no month
    (datetime(2024, 3, 10), "Donnerstag, achtundzwanzigster"),
    # same month, earlier reference day: the month stays, as legacy has it
    (datetime(2024, 3, 30), "Donnerstag, achtundzwanzigster März"),
    (datetime(2024, 3, 29), "gestern"),
    (datetime(2024, 3, 27), "morgen"),
])
def test_reference_date(now, text):
    assert nice_date(datetime(2024, 3, 28), "de-DE", now) == text


def test_date_time_takes_the_date_and_the_time():
    assert nice_date_time(datetime(2024, 3, 28, 15, 30), "de-DE",
                          datetime(2025, 1, 1)) == \
        "Donnerstag, achtundzwanzigster März zweitausendvierundzwanzig " \
        "um halb vier"
    assert nice_date_time(datetime(2024, 3, 7, 13, 2), "de-DE",
                          datetime(2024, 1, 1), use_24hour=True) == \
        "Donnerstag, siebter März um dreizehn Uhr zwei"
    assert nice_date_time(datetime(2024, 3, 7, 13, 35), "de-CH",
                          datetime(2024, 1, 1), use_24hour=True) == \
        "Donnerstag, siebter März um dreizehn Uhr fünfunddreissig"


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT", "de-CH"])
@pytest.mark.parametrize("year,words", [
    (1984, "neunzehnhundertvierundachtzig"),
    (2024, "zweitausendvierundzwanzig"),
    (1999, "neunzehnhundertneunundneunzig"),
    (2000, "zweitausend"),
])
def test_nice_year_words(lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT", "de-CH"])
def test_24_hour_time_calls_chronologia(monkeypatch, lang):
    monkeypatch.setattr(_delegate.spoken, "spoken_time",
                        lambda *args, **kwargs: "Zeit stub")
    assert nice_time(datetime(2024, 1, 1, 13, 2), lang,
                     use_24hour=True) == "Zeit stub"


@pytest.mark.parametrize("dt,ampm,text", [
    # Duden "Uhr": capital U
    (datetime(2024, 1, 1, 13, 2), False, "dreizehn Uhr zwei"),
    # no day period on the 24-hour clock
    (datetime(2024, 1, 1, 13, 2), True, "dreizehn Uhr zwei"),
    (datetime(2024, 1, 1, 19, 40), True, "neunzehn Uhr vierzig"),
    (datetime(2024, 1, 1, 0, 2), False, "null Uhr zwei"),
    (datetime(2024, 1, 1, 13, 0), False, "dreizehn Uhr"),
])
def test_24_hour_time(dt, ampm, text):
    assert nice_time(dt, "de-DE", use_24hour=True, use_ampm=ampm) == text


def test_swiss_time_ss():
    assert nice_time(datetime(2024, 1, 1, 13, 30), "de-CH",
                     use_24hour=True) == "dreizehn Uhr dreissig"
    assert nice_time(datetime(2024, 1, 1, 13, 30), "de-DE",
                     use_24hour=True) == "dreizehn Uhr dreißig"


@pytest.mark.parametrize("dt,ampm,text", [
    # DWDS "Viertel": "Viertel ... nach, vor zehn"
    (datetime(2024, 1, 1, 14, 45), False, "Viertel vor drei"),
    # Duden "Mitternacht"
    (datetime(2024, 1, 1, 0, 0), False, "Mitternacht"),
    # CLDR de morning2 10:00-12:00 "vormittags"
    (datetime(2024, 1, 1, 10, 5), True, "zehn Uhr fünf vormittags"),
])
def test_12_hour_time(dt, ampm, text):
    assert nice_time(dt, "de-DE", use_ampm=ampm) == text
