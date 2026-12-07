"""The Romanian clock, year and date, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The rules
it encodes: "fără" and the next hour for the minutes 35 to 58 except 39 (Krieb-Stoian
2026, Limba română pentru străini. Gramatica de bază, p. 292, "Este ora trei
fără douăzeci şi trei de minute", "Este ora şase fără două minute"); "și un
sfert", "și jumătate", "fără un sfert" and "fix" (the same page; Ankara
University, Exprimarea timpului, p. 2, "Este trei fix"); lowercase weekdays
and months (Krieb-Stoian p. 19, "zilelor săptămânii şi ale lunilor anului nu
se scriu cu literă mare"); no comma before the year (Dafinoiu et al. 2020 p.
33, "Azi este sâmbătă, 3 octombrie 2020"). The 24-hour reading, the day
periods, the day period of the hour that a "fără" phrase names and the
minutes 31 to 34, 39 and 59 ("și" and the same hour) keep the legacy text.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_day, nice_month,
                              nice_time, nice_weekday, nice_year)

TAGS = ("ro", "ro-RO", "ro-MD")
_UNITS = ["zero", "unu", "doi", "trei", "patru", "cinci", "șase", "șapte",
          "opt", "nouă", "zece", "unsprezece", "doisprezece", "treisprezece",
          "paisprezece", "cincisprezece", "șaisprezece", "șaptesprezece",
          "optsprezece", "nouăsprezece"]
_TENS = ["", "", "douăzeci", "treizeci", "patruzeci", "cincizeci", "șaizeci",
         "șaptezeci", "optzeci", "nouăzeci"]
_WEEKDAYS = ["luni", "marți", "miercuri", "joi", "vineri", "sâmbătă",
             "duminică"]
_MONTHS = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie",
           "iulie", "august", "septembrie", "octombrie", "noiembrie",
           "decembrie"]


def _below_100(n):
    if n < 20:
        return _UNITS[n]
    return _TENS[n // 10] + (f" și {_UNITS[n % 10]}" if n % 10 else "")


def _cardinal(n):
    words = []
    thousands, rest = divmod(n, 1000)
    if thousands:
        words.append("o mie" if thousands == 1 else
                     ("două" if thousands == 2 else _UNITS[thousands]) + " mii")
    hundreds, rest = divmod(rest, 100)
    if hundreds:
        words.append("o sută" if hundreds == 1 else
                     ("două" if hundreds == 2 else _UNITS[hundreds]) + " sute")
    if rest:
        words.append(_below_100(rest))
    return " ".join(words)


def _feminine(n):
    """The minutes: "una", "două", "douăsprezece", "douăzeci și una"."""
    word = _below_100(n)
    if word == "unu" or word.endswith(" unu"):
        return word[:-3] + "una"
    if word == "doi" or word.endswith(" doi"):
        return word[:-3] + "două"
    return word.replace("doisprezece", "douăsprezece")


def _hour(n):
    """The hour: feminine, except "unu" ("ora unu", "douăzeci și unu")."""
    word = _feminine(n)
    return word[:-3] + "unu" if word.endswith("una") else word


def _period(hour):
    if hour < 6 or hour >= 22:
        return "noaptea"
    if hour < 12:
        return "dimineața"
    return "după-amiaza" if hour < 18 else "seara"


#: No source prints "fără" with 26 to 29 minutes, "fără una" or "fără
#: douăzeci și una": these minutes keep "și" and the same hour.
_LEGACY_MINUTES = frozenset({31, 32, 33, 34, 39, 59})


def clock(h, m, mode):
    if mode == "24h":
        text = _hour(h) if h else "zero"
        if not m:
            return text + " fix"
        return f"{text} {'zero ' if m < 10 else ''}{_feminine(m)}"
    hour = h
    if m == 0:
        minutes = "" if mode == "ampm" else " fix"
    elif m == 15:
        minutes = " și un sfert"
    elif m == 30:
        minutes = " și jumătate"
    elif m > 30 and m not in _LEGACY_MINUTES:
        hour = h + 1
        minutes = " fără " + ("un sfert" if m == 45 else _feminine(60 - m))
    else:
        minutes = " și " + _feminine(m)
    text = _hour(hour % 12 or 12) + minutes
    if mode == "ampm":
        # a phrase with "fără" takes the period of the hour it names
        text += " " + _period(hour)
    return text


def date(dt, weekday=True):
    day = "întâi" if dt.day == 1 else _cardinal(dt.day)
    text = f"{day} {_MONTHS[dt.month - 1]} {_cardinal(dt.year)}"
    return f"{_WEEKDAYS[dt.weekday()]}, {text}" if weekday else text


def test_oracle_sample():
    assert clock(2, 37, "12h") == "trei fără douăzeci și trei"
    assert clock(17, 58, "12h") == "șase fără două"
    assert clock(5, 45, "ampm") == "șase fără un sfert dimineața"
    assert clock(5, 44, "ampm") == "șase fără șaisprezece dimineața"
    assert clock(5, 56, "ampm") == "șase fără patru dimineața"
    assert clock(5, 59, "ampm") == "cinci și cincizeci și nouă noaptea"
    assert clock(5, 31, "12h") == "cinci și treizeci și una"
    assert clock(5, 39, "12h") == "cinci și treizeci și nouă"
    assert clock(21, 0, "24h") == "douăzeci și unu fix"
    assert _cardinal(1984) == "o mie nouă sute optzeci și patru"
    assert date(datetime(2024, 5, 1)) == \
        "miercuri, întâi mai două mii douăzeci și patru"


@pytest.mark.parametrize("tag", TAGS)
@pytest.mark.parametrize("mode", ["12h", "ampm", "24h"])
def test_every_minute(tag, mode):
    start = datetime(2024, 1, 1)
    wrong = []
    for minute in range(1440):
        dt = start + timedelta(minutes=minute)
        got = nice_time(dt, tag, use_24hour=mode == "24h",
                        use_ampm=mode == "ampm")
        if got != clock(dt.hour, dt.minute, mode):
            wrong.append((dt.strftime("%H:%M"), got))
    assert not wrong, wrong[:5]


@pytest.mark.parametrize("tag", TAGS)
def test_years(tag):
    wrong = [y for y in range(1, 10000)
             if nice_year(datetime(y, 1, 1), tag) != _cardinal(y)]
    assert not wrong, wrong[:5]
    assert nice_year(datetime(1984, 1, 1), tag, bc=True) == \
        "o mie nouă sute optzeci și patru î.Hr."


@pytest.mark.parametrize("tag", TAGS)
def test_every_date(tag):
    day = datetime(2024, 1, 1)
    wrong = []
    while day.year == 2024:
        for weekday in (True, False):
            if nice_date(day, tag, include_weekday=weekday) != \
                    date(day, weekday):
                wrong.append(day)
        day += timedelta(days=1)
    assert not wrong, wrong[:5]


@pytest.mark.parametrize("tag", TAGS)
def test_relative_dates(tag):
    now = datetime(2024, 6, 15)
    assert nice_date(datetime(2024, 6, 15), tag, now) == "azi"
    assert nice_date(datetime(2024, 6, 16), tag, now) == "mâine"
    assert nice_date(datetime(2024, 6, 14), tag, now) == "ieri"
    assert nice_date(datetime(2024, 6, 20), tag, now) == "joi, douăzeci"
    assert nice_date(datetime(2024, 7, 2), tag, now) == "marți, doi iulie"
    assert nice_date(datetime(2025, 1, 1), tag, now) == \
        "miercuri, întâi ianuarie două mii douăzeci și cinci"


@pytest.mark.parametrize("tag", TAGS)
def test_date_time(tag):
    dt = datetime(2018, 6, 5, 2, 37)
    assert nice_date_time(dt, tag, now=datetime(2024, 1, 1)) == \
        f"{date(dt)} la ora trei fără douăzeci și trei"


@pytest.mark.parametrize("tag", TAGS)
def test_names(tag):
    for i in range(7):
        assert nice_weekday(datetime(2024, 1, 1 + i), tag) == _WEEKDAYS[i]
    for i in range(12):
        dt = datetime(2024, i + 1, 5)
        assert nice_month(dt, tag) == _MONTHS[i]
        assert nice_day(dt, tag) == f"5 {_MONTHS[i]}"
        assert nice_day(dt, tag, date_format="MDY") == f"{_MONTHS[i]} 5"
        assert nice_day(dt, tag, include_month=False) == "5"
