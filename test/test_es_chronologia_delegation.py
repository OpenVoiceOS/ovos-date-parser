"""The es year of nice_year, and the es-ES date of nice_date, answer from
chronologia.spoken; their text is the legacy text. es-MX and es-AR dates stay
legacy: chronologia says "primero" for the day 1, legacy says "uno"."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import _delegate, nice_date, nice_time, nice_year
from ovos_date_parser import spoken


@pytest.fixture
def stubbed(monkeypatch):
    # writes() calls the writers, so fix its answer before stubbing them
    tags = ("es", "es-ES", "es-MX", "es-AR")
    writes = {tag: chronologia_spoken.writes(tag) for tag in tags}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_year",
                        lambda *args, **kwargs: "año stub")
    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_date",
                        lambda *args, **kwargs: "fecha stub")
    yield
    monkeypatch.undo()
    _delegate.chronologia_tag.cache_clear()


@pytest.mark.parametrize("lang", ["es", "es-ES", "es-MX", "es-AR"])
def test_nice_year_calls_chronologia(stubbed, lang):
    assert nice_year(datetime(1984, 1, 1), lang) == "año stub"


@pytest.mark.parametrize("lang", ["es", "es-ES"])
def test_nice_date_calls_chronologia(stubbed, lang):
    assert nice_date(datetime(2024, 3, 28), lang) == "fecha stub, fecha stub"


@pytest.mark.parametrize("lang", ["es-MX", "es-AR"])
def test_regional_date_stays_legacy(stubbed, lang):
    assert nice_date(datetime(2024, 5, 1), lang) == \
        "miércoles, uno de mayo de dos mil veinticuatro"


@pytest.mark.parametrize("lang", ["es", "es-ES", "es-MX", "es-AR"])
@pytest.mark.parametrize("year,words", [
    (1984, "mil novecientos ochenta y cuatro"),
    (2024, "dos mil veinticuatro"),
    (1066, "mil sesenta y seis"),
    (2100, "dos mil cien"),
])
def test_nice_year_words(lang, year, words):
    assert nice_year(datetime(year, 1, 1), lang) == words


def test_nice_date_words():
    assert nice_date(datetime(2024, 3, 28), "es-ES") == \
        "jueves, veintiocho de marzo de dos mil veinticuatro"
    assert nice_date(datetime(2024, 5, 1), "es") == \
        "miércoles, uno de mayo de dos mil veinticuatro"
    # a later day of the reference month: no month, no year
    assert nice_date(datetime(2024, 3, 28), "es-ES", datetime(2024, 3, 1)) \
        == "jueves, veintiocho"
    assert nice_date(datetime(2024, 3, 29), "es-ES", datetime(2024, 3, 28)) \
        == "mañana"


def test_time_and_spoken_api_stay_legacy():
    # chronologia has no article before the hour
    assert nice_time(datetime(2024, 1, 1, 15, 40), "es-ES") == \
        "las cuatro menos veinte"
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_year("es-ES", 2024)
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_date("es-ES", day=1, month=5)


def test_bc_year_stays_legacy():
    assert nice_year(datetime(44, 1, 1), "es-ES", bc=True) == \
        "cuarenta y cuatro a.C."
