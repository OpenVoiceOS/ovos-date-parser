"""The Basque clock, date, year and relative time, against a hand-written
oracle that shares no code with chronologia or ovos-number-parser.

Euskaltzaindia, Araua 35 ("Orduak nola esan") and its EBE summary: "Ordu
bata (da), ordu biak (dira), hirurak, laurak, bostak, seiak, zazpiak",
"ordu bat eta erdiak", "hirurak eta laurden", "bostak laurden gutxi(ago)",
"hamarrak hamar gutxi(ago)", "seiak eta bostean", "hamabostak eta bostean",
"Zero ordua / orena eta hogeita hamarrean", "gaueko hamabi eta erdiak",
"goiz(ald)eko ordu bata", "arratsaldeko 5etan", "iluntzeko 8etatik 11k
arte". Araua 37 ("Data nola adierazi"): "1983ko martxoaren 7a(n)",
"1995eko martxoaren 7a(n)".
"""
import importlib
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_relative_time,
                              nice_time, nice_year)
from ovos_date_parser.astrodate import AstroDate

_ONES = ["", "bat", "bi", "hiru", "lau", "bost", "sei", "zazpi", "zortzi",
         "bederatzi", "hamar", "hamaika", "hamabi", "hamahiru", "hamalau",
         "hamabost", "hamasei", "hamazazpi", "hemezortzi", "hemeretzi"]
_HOURS = ["", "ordu bata", "ordu biak", "hirurak", "laurak", "bostak",
          "seiak", "zazpiak", "zortziak", "bederatziak", "hamarrak",
          "hamaikak", "hamabiak"]


def _cardinal(n):
    if n < 20:
        return _ONES[n]
    tens, unit = divmod(n, 20)
    base = {1: "hogei", 2: "berrogei"}[tens]
    return f"{base}ta {_ONES[unit]}" if unit else base


def _hour_24(hour):
    if hour == 0:
        return "zero ordua"
    if hour <= 12:
        return _HOURS[hour]
    return _cardinal(hour) + "ak"


def _clock(hour, minute, use_ampm):
    said = (hour + (minute > 30)) % 24
    text = _HOURS[said % 12 or 12]
    if minute == 30:
        text = {1: "ordu bat", 2: "ordu bi"}.get(
            said % 12 or 12, _cardinal(said % 12 or 12)) + " eta erdiak"
    elif minute == 15:
        text += " eta laurden"
    elif minute == 45:
        text += " laurden gutxi"
    elif minute > 30:
        text += f" {_cardinal(60 - minute)} gutxi"
    elif minute:
        text += f" eta {_cardinal(minute)}"
    if not use_ampm:
        return text + " puntuan" if minute == 0 else text
    period = ("gaueko" if said == 0 else "goizeko" if said < 12
              else "eguerdiko" if said == 12 else "arratsaldeko"
              if said < 20 else "iluntzeko")
    return f"{period} {text}"


@pytest.mark.parametrize("tag", ["eu", "eu-ES"])
@pytest.mark.parametrize("use_ampm", [False, True])
def test_every_minute_12h(tag, use_ampm):
    for hour in range(24):
        for minute in range(60):
            got = nice_time(datetime(2020, 3, 7, hour, minute), tag,
                            use_ampm=use_ampm)
            assert got == _clock(hour, minute, use_ampm), (hour, minute)


@pytest.mark.parametrize("tag", ["eu", "eu-ES"])
def test_every_minute_24h(tag):
    for hour in range(24):
        for minute in range(60):
            want = _hour_24(hour)
            if minute:
                want += f" eta {_cardinal(minute)}"
            got = nice_time(datetime(2020, 3, 7, hour, minute), tag,
                            use_24hour=True)
            assert got == want, (hour, minute)


def test_date_and_year():
    dt = datetime(1983, 3, 7)
    year = "mila bederatziehun eta laurogeita hiru"
    assert nice_year(dt, "eu") == year
    assert nice_year(dt, "eu", bc=True) == f"{year} k.a."
    assert nice_date(dt, "eu") == f"astelehena, {year}ko martxoaren zazpia"
    assert (nice_date(datetime(2020, 3, 7), "eu", now=datetime(2020, 3, 10))
            == "larunbata, martxoaren zazpia")


def test_date_time_takes_the_inessive_time():
    assert (nice_date_time(datetime(1983, 3, 7, 5, 30), "eu",
                           now=datetime(2020, 1, 1))
            == "astelehena, mila bederatziehun eta laurogeita hiruko "
               "martxoaren zazpia bost eta erdietan")


def test_date_time_outside_the_datetime_range():
    """The clock of an AstroDate outside the datetime range has no
    strftime: the legacy writer raised ValueError."""
    assert (nice_date_time(AstroDate(10000, 3, 1, 13, 5), "eu",
                           now=datetime(2020, 1, 1))
            == "asteazkena, hamar milako martxoaren bata ordu bata eta bostean")


# minutes, hours and days are rounded: 90 s are 2 minutes, 90 minutes 2 hours
# and 36 hours 2 days, so "bat" follows only the second
@pytest.mark.parametrize("seconds, text", [
    (1, "segundo bat"), (20, "hogei segundo"), (60, "hirurogei segundo"),
    (90, "bi minutu"), (45 * 60, "berrogeita bost minutu"),
    (90 * 60, "bi ordu"), (36 * 3600, "bi egun"), (86400 * 3, "hiru egun")])
def test_relative_time(seconds, text):
    start = datetime(2020, 1, 1)
    assert nice_relative_time(start + timedelta(seconds=seconds), start,
                              "eu") == text


def test_no_language_module():
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("ovos_date_parser.dates_eu")
