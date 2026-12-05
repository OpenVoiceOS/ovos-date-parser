"""The es year, date and time of nice_year, nice_date, nice_date_time and
nice_time answer from chronologia.spoken. es-MX and es-AR say "primero" for
the day 1. nice_time takes the standalone reading of chronologia, with the article
of the hour. The 12-hour time with a day period and ovos_date_parser.spoken stay
legacy."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import (_delegate, nice_date, nice_date_time, nice_time,
                              nice_year)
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
def test_regional_date_calls_chronologia(stubbed, lang):
    assert nice_date(datetime(2024, 5, 1), lang) == "fecha stub, fecha stub"


@pytest.mark.parametrize("lang", ["es-MX", "es-AR"])
def test_regional_day_one_is_primero(lang):
    # DPD "primero" 3: "primero" in America, "uno" in Spain
    assert nice_date(datetime(2024, 5, 1), lang) == \
        "miércoles, primero de mayo de dos mil veinticuatro"
    assert nice_date(datetime(2024, 5, 1), "es-ES") == \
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


@pytest.mark.parametrize("lang", ["es", "es-ES", "es-MX", "es-AR"])
def test_nice_time_calls_chronologia_standalone(stubbed, monkeypatch, lang):
    calls = []

    def spoken_time(*args, **kwargs):
        calls.append(kwargs)
        return "la una stub"

    monkeypatch.setattr(_delegate.spoken, "spoken_time", spoken_time)
    assert nice_time(datetime(2024, 1, 1, 13, 5), lang) == "la una stub"
    assert nice_time(datetime(2024, 1, 1, 13, 5), lang,
                     use_24hour=True) == "la una stub"
    assert [call["standalone"] for call in calls] == [True, True]


@pytest.mark.parametrize("lang,dt,h24,text", [
    ("es-ES", datetime(2024, 1, 1, 7, 5), False, "las siete y cinco"),
    ("es-ES", datetime(2024, 1, 1, 1, 0), False, "la una en punto"),
    ("es-AR", datetime(2024, 1, 1, 13, 30), False, "la una y media"),
    ("es-MX", datetime(2024, 1, 1, 18, 40), False, "veinte para las siete"),
    ("es-MX", datetime(2024, 1, 1, 0, 50), False, "diez para la una"),
    ("es-ES", datetime(2024, 1, 1, 13, 2), True, "las trece cero dos"),
])
def test_time_article(lang, dt, h24, text):
    assert nice_time(dt, lang, use_24hour=h24) == text


@pytest.mark.parametrize("lang,dt,h24,text", [
    ("es-ES", datetime(2024, 1, 1, 15, 40), False, "las cuatro menos veinte"),
    ("es-ES", datetime(2024, 1, 1, 13, 15), False, "la una y cuarto"),
    # DPD "hora" 2.1.1: "menos" in Spain, "para" in much of America
    ("es-ES", datetime(2024, 1, 1, 11, 50), False, "las doce menos diez"),
    ("es-AR", datetime(2024, 1, 1, 13, 45), False, "las dos menos cuarto"),
    ("es-MX", datetime(2024, 1, 1, 11, 50), False, "diez para las doce"),
    ("es-MX", datetime(2024, 1, 1, 12, 55), False, "cinco para la una"),
    # DPD "uno" 2.3: the hour agrees with "horas"
    ("es", datetime(2024, 1, 1, 21, 40), True, "las veintiuna cuarenta"),
    # DPD "hora" 3.d: "a las diecinueve horas"
    ("es", datetime(2024, 1, 1, 21, 0), True, "las veintiuna horas"),
    ("es", datetime(2024, 1, 1, 0, 0), True, "las cero horas"),
    ("es", datetime(2024, 1, 1, 1, 0), True, "la una"),
])
def test_nice_time_words(lang, dt, h24, text):
    assert nice_time(dt, lang, use_24hour=h24) == text


@pytest.mark.parametrize("dt,text", [
    (datetime(2024, 1, 1, 12, 30), "las doce y media de la mañana"),
    (datetime(2024, 1, 1, 20, 10), "las ocho y diez de la tarde"),
])
def test_day_period_stays_legacy(monkeypatch, dt, text):
    monkeypatch.setattr(_delegate.spoken, "spoken_time",
                        lambda *args, **kwargs: "una stub")
    assert nice_time(dt, "es-ES", use_ampm=True) == text


def test_date_time_joins_the_delegated_parts():
    assert nice_date_time(datetime(2024, 3, 7, 13, 15), "es",
                          datetime(2024, 1, 1)) == \
        "jueves, siete de marzo a la una y cuarto"
    assert nice_date_time(datetime(2024, 5, 1, 21, 40), "es-MX",
                          datetime(2024, 1, 1)) == \
        "miércoles, primero de mayo a veinte para las diez"
    assert nice_date_time(datetime(2024, 3, 7, 21, 0), "es",
                          datetime(2024, 1, 1), use_24hour=True) == \
        "jueves, siete de marzo a las veintiuna horas"


def test_spoken_api_stays_legacy():
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_year("es-ES", 2024)
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_date("es-ES", day=1, month=5)


def test_bc_year_stays_legacy():
    assert nice_year(datetime(44, 1, 1), "es-ES", bc=True) == \
        "cuarenta y cuatro a.C."
