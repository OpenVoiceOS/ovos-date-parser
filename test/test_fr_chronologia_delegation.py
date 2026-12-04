"""The French date, year and time answer from chronologia.spoken for fr-FR,
fr-CA, fr-BE and fr-CH. The numbers take the traditional spelling ("deux mille
vingt-quatre"), no comma follows the weekday, fr-BE says "septante" and
"nonante". The fr-CH date and year, the 12-hour time with a day period and
ovos_date_parser.spoken stay legacy."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import (_delegate, nice_date, nice_date_time, nice_time,
                              nice_year)
from ovos_date_parser import spoken

DELEGATED = ["fr", "fr-FR", "fr-CA", "fr-BE"]


@pytest.fixture
def stubbed(monkeypatch):
    tags = ("fr", "fr-FR", "fr-CA", "fr-BE", "fr-CH")
    writes = {tag: chronologia_spoken.writes(tag) for tag in tags}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    monkeypatch.setattr(_delegate.spoken, "spoken_year",
                        lambda *args, **kwargs: "année stub")
    monkeypatch.setattr(_delegate.spoken, "spoken_date",
                        lambda *args, **kwargs: "date stub")
    monkeypatch.setattr(_delegate.spoken, "spoken_time",
                        lambda *args, **kwargs: "heure stub")
    yield
    monkeypatch.undo()
    _delegate.chronologia_tag.cache_clear()


@pytest.mark.parametrize("lang", DELEGATED)
def test_writers_call_chronologia(stubbed, lang):
    assert nice_year(datetime(2024, 1, 1), lang) == "année stub"
    # no comma after the weekday
    assert nice_date(datetime(2024, 3, 28), lang) == "date stub date stub"
    assert nice_time(datetime(2024, 1, 1, 13, 21), lang) == "heure stub"
    assert nice_time(datetime(2024, 1, 1, 13, 21), lang,
                     use_24hour=True) == "heure stub"


def test_swiss_time_calls_chronologia(stubbed):
    assert nice_time(datetime(2024, 1, 1, 13, 21), "fr-CH") == "heure stub"


@pytest.mark.parametrize("lang", DELEGATED + ["fr-CH"])
@pytest.mark.parametrize("dt,h24,text", [
    # TLFi "un" I.A.3: "une heure une (minute)"
    (datetime(2024, 1, 1, 13, 21), True, "treize heures vingt et une"),
    (datetime(2024, 1, 1, 9, 31), False, "neuf heures trente et une"),
    # Académie "demi", "midi", "minuit"
    (datetime(2024, 1, 1, 14, 30), False, "deux heures et demie"),
    (datetime(2024, 1, 1, 12, 30), False, "midi et demi"),
    (datetime(2024, 1, 1, 0, 0), False, "minuit"),
    (datetime(2024, 1, 1, 23, 45), False, "minuit moins le quart"),
])
def test_nice_time_words(lang, dt, h24, text):
    assert nice_time(dt, lang, use_24hour=h24) == text


@pytest.mark.parametrize("lang", DELEGATED)
def test_nice_date_words(lang):
    # BDL 21242: "le samedi 9 septembre 2023", no comma
    assert nice_date(datetime(2024, 3, 7), lang) == \
        "jeudi sept mars deux mille vingt-quatre"
    assert nice_date(datetime(2021, 5, 21), lang) == \
        "vendredi vingt et un mai deux mille vingt et un"
    assert nice_date(datetime(2024, 3, 21), lang, datetime(2024, 3, 25)) == \
        "jeudi vingt et un mars"


def test_regional_years():
    assert nice_year(datetime(1971, 1, 1), "fr-FR") == \
        "mille neuf cent soixante et onze"
    assert nice_year(datetime(1971, 1, 1), "fr-BE") == \
        "mille neuf cent septante et un"
    assert nice_year(datetime(1991, 1, 1), "fr-BE") == \
        "mille neuf cent nonante et un"


def test_swiss_date_and_year_stay_legacy(stubbed):
    # chronologia fr-CH says "huitante" for 80
    assert nice_year(datetime(1971, 1, 1), "fr-CH") == \
        "mille-neuf-cent-soixante-et-onze"
    assert nice_date(datetime(2024, 3, 28), "fr-CH") == \
        "jeudi vingt-huit mars deux-mille-vingt-quatre"


def test_day_period_stays_legacy(stubbed):
    assert nice_time(datetime(2024, 1, 1, 17, 35), "fr-FR",
                     use_ampm=True) == \
        "six heures moins vingt-cinq du soir"


def test_date_time_joins_the_delegated_parts():
    assert nice_date_time(datetime(2024, 3, 7, 13, 21), "fr",
                          datetime(2024, 1, 1)) == \
        "jeudi sept mars une heure vingt et une"
    assert nice_date_time(datetime(2024, 3, 7, 21, 31), "fr-BE",
                          datetime(2024, 1, 1), use_24hour=True) == \
        "jeudi sept mars vingt et une heures trente et une"


def test_spoken_api_stays_legacy():
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_year("fr-FR", 2024)
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_time("fr-FR", 13, 21)
