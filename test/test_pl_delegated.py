"""The Polish clock, year, date and duration, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The cited
rules: en.wikipedia "Date and time notation in Poland": "In a speech hours
are usually divided in quarters", "13:16 might be read as [...] kwadrans po
pierwszej", "it may only be pronounced trzynasta szesnaście", "midnight is
expressed as dwunasta w nocy"; elon.io "Telling exact time": "wpół do
ósmej", "kwadrans po trzeciej", "za kwadrans piąta". PWN Poradnia 19038: "o
ósmej" for "o 8.00". PWN Poradnia 22882: "trzydziesty czerwca dwa tysiące
dwudziestego trzeciego roku"; the thousands and hundreds stay cardinal
before a remainder, a round number takes the ordinal ("tysiąc dziewięćsetny",
"dwutysięczny").

The other shapes keep the legacy text, because no source rules them: the
hour 0 with "po północy", the 12-hour digits, 23:30 and 23:45, no day period,
and the nominative day of a date without "roku".

The duration forms follow Unicode CLDR 49: the Polish cardinal rules in
common/supplemental/plurals.xml, the long units in common/main/pl.xml and
the feminine cardinals in common/rbnf/pl.xml.
"""
from datetime import datetime

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_duration,
                              nice_time, nice_year)

_UNITS = ["zero", "jeden", "dwa", "trzy", "cztery", "pięć", "sześć",
          "siedem", "osiem", "dziewięć", "dziesięć", "jedenaście",
          "dwanaście", "trzynaście", "czternaście", "piętnaście",
          "szesnaście", "siedemnaście", "osiemnaście", "dziewiętnaście"]
_TENS = ["", "", "dwadzieścia", "trzydzieści", "czterdzieści",
         "pięćdziesiąt"]
# the feminine ordinal stems of 1 to 12: + "a" nominative, + "ej" locative
# and genitive
_HOUR_STEMS = ["", "pierwsz", "drug", "trzeci", "czwart", "piąt", "szóst",
               "siódm", "ósm", "dziewiąt", "dziesiąt", "jedenast", "dwunast"]
_HOUR_24 = ["", "pierwsza", "druga", "trzecia", "czwarta", "piąta", "szósta",
            "siódma", "ósma", "dziewiąta", "dziesiąta", "jedenasta",
            "dwunasta", "trzynasta", "czternasta", "piętnasta", "szesnasta",
            "siedemnasta", "osiemnasta", "dziewiętnasta", "dwudziesta",
            "dwudziesta pierwsza", "dwudziesta druga", "dwudziesta trzecia"]


def _cardinal(n):
    if n < 20:
        return _UNITS[n]
    tens, unit = divmod(n, 10)
    return _TENS[tens] + (" " + _UNITS[unit] if unit else "")


def _hour(h, case):
    stem = _HOUR_STEMS[h % 12 or 12]
    if stem.endswith(("g", "i")) and case != "nom":
        return stem + ("iej" if stem.endswith("g") else "ej")
    return stem + ("a" if case == "nom" else "ej")


def clock(h, m, mode):
    if (h, m) == (0, 0):
        return "dwunasta w nocy"
    if h == 0:
        return _cardinal(m) + " po północy"
    if mode != "24h" and (h, m) not in ((23, 30), (23, 45)):
        if m == 0 and h <= 12:
            return _hour(h, "nom")
        if m == 15:
            return "kwadrans po " + _hour(h, "loc")
        if m == 30:
            return "wpół do " + _hour(h + 1, "gen")
        if m == 45:
            return "za kwadrans " + _hour(h + 1, "nom")
    if m == 0:
        return _HOUR_24[h]
    return _HOUR_24[h] + " " + _cardinal(m)


_ORD_UNITS = ["", "pierwszy", "drugi", "trzeci", "czwarty", "piąty",
              "szósty", "siódmy", "ósmy", "dziewiąty", "dziesiąty",
              "jedenasty", "dwunasty", "trzynasty", "czternasty",
              "piętnasty", "szesnasty", "siedemnasty", "osiemnasty",
              "dziewiętnasty"]
_ORD_TENS = ["", "", "dwudziesty", "trzydziesty", "czterdziesty",
             "pięćdziesiąty", "sześćdziesiąty", "siedemdziesiąty",
             "osiemdziesiąty", "dziewięćdziesiąty"]
_HUNDREDS = ["", "sto", "dwieście", "trzysta", "czterysta", "pięćset",
             "sześćset", "siedemset", "osiemset", "dziewięćset"]
_ORD_HUNDREDS = ["", "setny", "dwusetny", "trzechsetny", "czterechsetny",
                 "pięćsetny", "sześćsetny", "siedemsetny", "osiemsetny",
                 "dziewięćsetny"]
_THOUSANDS = ["", "tysiąc", "dwa tysiące", "trzy tysiące", "cztery tysiące",
              "pięć tysięcy", "sześć tysięcy", "siedem tysięcy",
              "osiem tysięcy", "dziewięć tysięcy"]
_ORD_THOUSANDS = ["", "tysięczny", "dwutysięczny", "trzytysięczny",
                  "czterotysięczny", "pięciotysięczny", "sześciotysięczny",
                  "siedmiotysięczny", "ośmiotysięczny",
                  "dziewięciotysięczny"]


def year(y, genitive=False):
    thousands, rest = divmod(y, 1000)
    hundreds, below = divmod(rest, 100)
    if not rest:
        words = [_ORD_THOUSANDS[thousands]]
    elif not below:
        words = [_THOUSANDS[thousands], _ORD_HUNDREDS[hundreds]]
    else:
        words = [_THOUSANDS[thousands], _HUNDREDS[hundreds]]
        tens, unit = divmod(below, 10)
        if below < 20:
            words.append(_ORD_UNITS[below])
        else:
            words += [_ORD_TENS[tens], _ORD_UNITS[unit]]
    words = [w for w in words if w]
    if genitive:
        # the ordinal words take -ego ("drugi" -> "drugiego")
        words[-2:] = [w + "ego" if w.endswith("i") else w[:-1] + "ego"
                      if w.endswith("y") and w not in _THOUSANDS
                      else w for w in words[-2:]]
    return " ".join(words)


def test_oracle_matches_the_sources():
    assert clock(13, 16, "12h") == "trzynasta szesnaście"
    assert clock(13, 15, "12h") == "kwadrans po pierwszej"
    assert clock(7, 30, "12h") == "wpół do ósmej"
    assert clock(4, 45, "12h") == "za kwadrans piąta"
    assert clock(3, 15, "12h") == "kwadrans po trzeciej"
    assert clock(8, 0, "24h") == "ósma"
    assert clock(0, 0, "24h") == "dwunasta w nocy"
    assert year(2023, genitive=True) == "dwa tysiące dwudziestego trzeciego"
    assert year(1999) == "tysiąc dziewięćset dziewięćdziesiąty dziewiąty"
    assert year(1900) == "tysiąc dziewięćsetny"
    assert year(2000) == "dwutysięczny"
    assert year(1410) == "tysiąc czterysta dziesiąty"
    assert year(2001) == "dwa tysiące pierwszy"


@pytest.mark.parametrize("tag", ["pl", "pl-PL"])
@pytest.mark.parametrize("mode", ["12h", "ampm", "24h"])
def test_every_minute(tag, mode):
    wrong = []
    for h in range(24):
        for m in range(60):
            dt = datetime(2025, 3, 4, h, m)
            got = nice_time(dt, tag, use_24hour=mode == "24h",
                            use_ampm=mode == "ampm")
            if got != clock(h, m, mode):
                wrong.append((h, m, got, clock(h, m, mode)))
    assert wrong == []


@pytest.mark.parametrize("tag", ["pl", "pl-PL"])
def test_every_year(tag):
    wrong = [(y, nice_year(datetime(y, 1, 1), tag))
             for y in range(1, 10000)
             if nice_year(datetime(y, 1, 1), tag) != year(y)]
    assert wrong == []
    assert nice_year(datetime(44, 1, 1), tag, bc=True) == \
        "czterdziesty czwarty p.n.e."


@pytest.mark.parametrize("tag", ["pl", "pl-PL"])
def test_date_keeps_the_nominative_day(tag):
    for y in (1905, 2000, 2023, 2024):
        dt = datetime(y, 6, 30)
        assert nice_date(dt, tag, include_weekday=False) == \
            "trzydziesty czerwca " + year(y, genitive=True)
    assert nice_date(datetime(2024, 3, 1), tag) == \
        "piątek, pierwszy marca dwa tysiące dwudziestego czwartego"
    assert nice_date(datetime(2024, 3, 1), tag, now=datetime(2024, 3, 1)) \
        == "dziś"
    assert nice_date_time(datetime(2024, 3, 1, 13, 45), tag,
                          now=datetime(2024, 1, 1)) == \
        "piątek, pierwszy marca, za kwadrans druga"


@pytest.mark.parametrize("seconds, text", [
    (1, "jedna sekunda"),
    (2, "dwie sekundy"),
    (5, "pięć sekund"),
    (12, "dwanaście sekund"),
    (20, "dwadzieścia sekund"),
    (21, "dwadzieścia jeden sekund"),
    (24, "dwadzieścia cztery sekundy"),
    (60, "jedna minuta"),
    (14 * 60, "czternaście minut"),
    (20 * 60, "dwadzieścia minut"),
    (21 * 60, "dwadzieścia jeden minut"),
    (22 * 60, "dwadzieścia dwie minuty"),
    (3600, "jedna godzina"),
    (13 * 3600, "trzynaście godzin"),
    (20 * 3600, "dwadzieścia godzin"),
    (21 * 3600, "dwadzieścia jeden godzin"),
    (22 * 3600, "dwadzieścia dwie godziny"),
    (86400, "jeden dzień"),
    (2 * 86400 + 3661,
     "dwa dni jedna godzina jedna minuta jedna sekunda"),
    (101 * 86400, "sto jeden dni"),
    # the fraction of a second is dropped
    (0.5, ""),
    (1.5, "jedna sekunda"),
    (59.5, "pięćdziesiąt dziewięć sekund"),
    (59.7, "pięćdziesiąt dziewięć sekund"),
    (3599.9, "pięćdziesiąt dziewięć minut pięćdziesiąt dziewięć sekund"),
])
def test_duration(seconds, text):
    assert nice_duration(seconds, "pl") == text
