"""The pt writers answer from chronologia.spoken where its text equals the
legacy text, and from dates_pt everywhere else."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import nice_date, nice_time, nice_year
from ovos_date_parser import _delegate

TIMES = [(0, 0), (0, 15), (1, 5), (2, 30), (6, 45), (9, 59), (11, 55),
         (12, 0), (12, 30), (13, 1), (14, 20), (15, 35), (17, 40), (18, 50),
         (19, 15), (21, 45), (22, 5), (23, 55), (23, 59), (7, 10)]


@pytest.mark.parametrize("hour,minute", [t for t in TIMES if t[1]])
@pytest.mark.parametrize("lang", ["pt", "pt-PT", "pt-BR"])
def test_nice_time_24h_equals_chronologia(lang, hour, minute):
    expected = chronologia_spoken.spoken_time(lang, hour, minute,
                                              clock="24h", style="digits")
    assert nice_time(datetime(2024, 5, 6, hour, minute), lang,
                     use_24hour=True) == expected


@pytest.mark.parametrize("hour,minute", TIMES)
@pytest.mark.parametrize("period", [False, True])
@pytest.mark.parametrize("lang", ["pt", "pt-PT"])
def test_nice_time_phrase_equals_chronologia(lang, hour, minute, period):
    expected = chronologia_spoken.spoken_time(lang, hour, minute,
                                              clock="12h", style="phrase",
                                              period=period)
    assert nice_time(datetime(2024, 5, 6, hour, minute), lang,
                     use_ampm=period) == expected


@pytest.mark.parametrize("lang", ["pt", "pt-PT", "pt-BR", "pt-AO"])
def test_writers_call_chronologia(monkeypatch, lang):
    # writes() calls the three writers, so fix its answer before stubbing them
    writes = {tag: chronologia_spoken.writes(tag)
              for tag in ("pt", "pt-PT", "pt-BR", "pt-AO")}
    monkeypatch.setattr(_delegate.spoken, "writes", writes.get)
    _delegate.chronologia_tag.cache_clear()
    for name in ("spoken_time", "spoken_date", "spoken_year"):
        monkeypatch.setattr(_delegate.spoken, name,
                            lambda *args, **kwargs: "from chronologia")
    dt = datetime(2024, 5, 6, 14, 30)
    assert nice_time(dt, lang, use_24hour=True) == "from chronologia"
    assert nice_date(dt, lang) == "from chronologia, from chronologia"
    assert nice_year(dt, lang) == "from chronologia"
    monkeypatch.undo()
    _delegate.chronologia_tag.cache_clear()


def test_delegated_text_is_the_expected_words():
    dt = datetime(2024, 5, 6, 14, 30)
    assert nice_time(dt, "pt-PT", use_24hour=True) == "catorze e trinta"
    assert nice_time(dt, "pt-PT", use_ampm=True) == "duas e meia da tarde"
    assert nice_year(datetime(1984, 1, 1), "pt-PT") == \
        "mil novecentos e oitenta e quatro"
    assert nice_date(datetime(2024, 5, 1), "pt-PT") == \
        "quarta-feira, primeiro de maio de dois mil e vinte e quatro"


def test_date_with_now_drops_the_fields_that_match():
    now = datetime(2024, 5, 6)
    assert nice_date(datetime(2024, 5, 20), "pt-PT", now) == \
        "segunda-feira, vinte"
    assert nice_date(datetime(2024, 7, 20), "pt-PT", now) == \
        "sábado, vinte de julho"


def test_pt_br_phrase_stays_legacy():
    # chronologia pt-BR says "meia-noite e quinze"
    assert nice_time(datetime(2024, 5, 6, 0, 15), "pt-BR") == \
        "meia-noite e um quarto"


def test_relative_day_words_stay_legacy():
    now = datetime(2024, 5, 6)
    assert nice_date(datetime(2024, 5, 7), "pt-PT", now) == "amanhã"


def test_whole_hour_in_24h_stays_legacy():
    assert nice_time(datetime(2024, 5, 6, 13, 0), "pt-PT",
                     use_24hour=True) == "treze"


def test_tag_without_chronologia_writer_takes_legacy_path(monkeypatch):
    monkeypatch.setattr(_delegate.spoken, "writes", lambda tag: False)
    _delegate.chronologia_tag.cache_clear()

    def refuse(*args, **kwargs):
        raise AssertionError("chronologia was called")

    monkeypatch.setattr(_delegate.spoken, "spoken_time", refuse)
    try:
        assert nice_time(datetime(2024, 5, 6, 14, 30), "pt-PT",
                         use_ampm=True) == "duas e meia da tarde"
    finally:
        monkeypatch.undo()
        _delegate.chronologia_tag.cache_clear()


def test_unsupported_form_takes_legacy_path(monkeypatch):
    def unsupported(tag, *args, **kwargs):
        raise chronologia_spoken.UnsupportedForm(tag, "time", "test")

    monkeypatch.setattr(_delegate.spoken, "spoken_time", unsupported)
    assert nice_time(datetime(2024, 5, 6, 14, 30), "pt-PT",
                     use_ampm=True) == "duas e meia da tarde"


def test_region_chronologia_does_not_write_takes_the_language_reading():
    assert chronologia_spoken.writes("pt-AO")
    assert nice_time(datetime(2024, 5, 6, 14, 30), "pt-AO",
                     use_24hour=True) == chronologia_spoken.spoken_time(
                         "pt", 14, 30, clock="24h", style="digits")
