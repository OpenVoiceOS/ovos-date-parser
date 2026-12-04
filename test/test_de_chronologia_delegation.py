"""The de-DE and de-AT year of nice_year answers from chronologia.spoken; its
text is the legacy text. The years 100 to 199 and 1000 to 1099 stay legacy
("hundertsieben", chronologia "einhundertsieben"), and so do de-CH ("ss" for
"ß"), nice_date and nice_time."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import _delegate, nice_date, nice_time, nice_year
from ovos_date_parser import spoken


@pytest.fixture
def stubbed(monkeypatch):
    tags = ("de", "de-DE", "de-AT", "de-CH")
    writes = {tag: chronologia_spoken.writes(tag) for tag in tags}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_year",
                        lambda *args, **kwargs: "Jahr stub")
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_date",
                        lambda *args, **kwargs: "Datum stub")
    yield
    monkeypatch.undo()
    _delegate.chronologia_tag.cache_clear()


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT"])
def test_nice_year_calls_chronologia(stubbed, lang):
    assert nice_year(datetime(1984, 1, 1), lang) == "Jahr stub"


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT"])
@pytest.mark.parametrize("year,words", [(150, "hundertfünfzig"),
                                        (1066, "tausendsechsundsechzig")])
def test_hundred_and_thousand_years_stay_legacy(stubbed, lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words


def test_swiss_year_stays_legacy(stubbed):
    assert nice_year(datetime(1930, 1, 1), "de-CH") == \
        "neunzehnhundertdreißig"


def test_date_stays_legacy(stubbed):
    # the legacy date template takes the year of nice_year
    assert nice_date(datetime(2024, 3, 28), "de-DE") == \
        "Donnerstag, achtundzwanzigster März, Jahr stub"


def test_date_words():
    assert nice_date(datetime(2024, 3, 28), "de-DE") == \
        "Donnerstag, achtundzwanzigster März, zweitausendvierundzwanzig"


@pytest.mark.parametrize("lang", ["de", "de-DE", "de-AT"])
@pytest.mark.parametrize("year,words", [
    (1984, "neunzehnhundertvierundachtzig"),
    (2024, "zweitausendvierundzwanzig"),
    (1999, "neunzehnhundertneunundneunzig"),
    (2000, "zweitausend"),
])
def test_nice_year_words(lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words


def test_time_stays_legacy():
    assert nice_time(datetime(2024, 1, 1, 13, 2), "de-DE",
                     use_24hour=True) == "dreizehn uhr zwei"
