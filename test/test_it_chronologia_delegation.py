"""The it spoken writers answer from chronologia.spoken, except the 12-hour
phrase, which chronologia reads differently on the hours 0 and 12."""
from datetime import datetime

import pytest
from chronologia import spoken as chronologia_spoken

from ovos_date_parser import _delegate, nice_time, nice_year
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


def test_nice_writers_stay_legacy():
    assert nice_time(datetime(2024, 5, 6, 17, 0), "it-IT",
                     use_24hour=True) == "diciassette e zerozero"
    assert nice_year(datetime(1984, 1, 1), "it-IT") == \
        "mille novecento ottantaquattro"


def test_tag_without_chronologia_writer_takes_legacy_path(monkeypatch):
    monkeypatch.setattr(_delegate.spoken, "writes", lambda tag: False)
    _delegate.chronologia_tag.cache_clear()
    try:
        assert _delegate.chronologia_tag("time_clock", "it-IT") is None
        assert nice_time(datetime(2024, 5, 6, 14, 30), "it-IT",
                         use_ampm=True) == "due e trenta del pomeriggio"
    finally:
        monkeypatch.undo()
        _delegate.chronologia_tag.cache_clear()


def test_unsupported_form_is_the_package_error(monkeypatch):
    def unsupported(tag, *args, **kwargs):
        raise chronologia_spoken.UnsupportedForm(tag, "time", "test")

    monkeypatch.setattr(spoken._chronologia_spoken, "spoken_time",
                        unsupported)
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_time("it-IT", 14, 30)


def test_region_chronologia_does_not_write_takes_the_language_reading():
    assert not chronologia_spoken.writes("it-SM")
    assert spoken.spoken_time("it-SM", 14, 30) == "quattordici e trenta"
