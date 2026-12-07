"""The Asturian clock, year and date, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. Its rules
come from Academia de la Llingua Asturiana, Gramática de la Llingua
Asturiana, 3rd edition, 2001: the cardinals of p. 127 ("0 cero", "20 venti",
"21 ventiún", "30 trenta", "31 trenta y un"); "cientu" for 101 to 199 and no
"y" after the hundreds or after "mil" (p. 128, "101 cientu un", "1.001 mil
un", "1.020 mil venti"; p. 129, "473 cuatrocientos setenta y tres", "507
quinientes siete"); lowercase names (I.3; p. 131, "el seis de xineru"); the
bare whole hour (p. 157, "son les siete"; p. 179, "son les dos"). The 24-hour
whole hour takes "hores" (ast.wikipedia "Arahal", oldid 4853426, "dende les
17 hores"). The day and the month join as Unicode CLDR ast MMMMd: "5 de
xunu", "5 d'abril". The 12-hour phrase off the quarter grid and the day
periods keep the legacy shape, which no saved source rules either way.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_day, nice_month,
                              nice_time, nice_weekday, nice_year)

_UNITS = ["cero", "un", "dos", "tres", "cuatro", "cinco", "seis", "siete",
          "ocho", "nueve", "diez", "once", "doce", "trece", "catorce",
          "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve"]
_VENTI = ["venti", "ventiún", "ventidós", "ventitrés", "venticuatro",
          "venticinco", "ventiséis", "ventisiete", "ventiocho", "ventinueve"]
_TENS = ["", "", "", "trenta", "cuarenta", "cincuenta", "sesenta", "setenta",
         "ochenta", "noventa"]
_HUNDREDS = ["", "cientu", "doscientos", "trescientos", "cuatrocientos",
             "quinientos", "seiscientos", "setecientos", "ochocientos",
             "novecientos"]
_WEEKDAYS = ["llunes", "martes", "miércoles", "xueves", "vienres", "sábadu",
             "domingu"]
_MONTHS = ["xineru", "febreru", "marzu", "abril", "mayu", "xunu", "xunetu",
           "agostu", "setiembre", "ochobre", "payares", "avientu"]


def _below_100(n):
    if n < 20:
        return _UNITS[n]
    if n < 30:
        return _VENTI[n - 20]
    return _TENS[n // 10] + (f" y {_UNITS[n % 10]}" if n % 10 else "")


def _cardinal(n):
    words = []
    thousands, rest = divmod(n, 1000)
    if thousands:
        words.append("mil" if thousands == 1 else _UNITS[thousands] + " mil")
    hundreds, rest = divmod(rest, 100)
    if hundreds:
        words.append("cien" if hundreds == 1 and not rest else
                     _HUNDREDS[hundreds])
    if rest:
        words.append(_below_100(rest))
    return " ".join(words)


def _article(hour_word):
    return ("la " if hour_word == "una" else "les ") + hour_word


def _hour(h):
    return "una" if h == 1 else _cardinal(h) if h else "cero"


def clock(h, m, mode):
    if mode == "24h":
        if m == 0:
            return "la una cero cero" if h == 1 else f"les {_hour(h)} hores"
        minutes = f"cero {_UNITS[m]}" if m < 10 else _below_100(m)
        return f"{_article(_hour(h))} {minutes}"
    before = {35: "venticinco", 40: "venti", 45: "cuartu", 50: "diez",
              55: "cinco"}
    if m in before:
        h, minutes = h + 1, " menos " + before[m]
    else:
        minutes = {0: "", 15: " y cuartu", 30: " y media"}.get(
            m, f" y {_below_100(m)}")
    text = _article(_hour(h % 12 or 12)) + minutes
    if mode == "ampm":
        text += (" de la madrugada" if h < 6 else " de la mañana" if h < 13
                 else " de la tarde" if h < 21 else " de la nueche")
    return text


def _de(month):
    return ("d'" if month[0] in "aeio" else "de ") + month


@pytest.mark.parametrize("tag", ["ast", "ast-ES"])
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


@pytest.mark.parametrize("hour, mode, expected", [
    (2, "12h", "les dos"),
    (13, "12h", "la una"),
    (12, "ampm", "les doce de la mañana"),
    (14, "ampm", "les dos de la tarde"),
    (0, "24h", "les cero hores"),
    (17, "24h", "les diecisiete hores"),
    (21, "24h", "les ventiún hores"),
])
def test_examples(hour, mode, expected):
    dt = datetime(2025, 3, 4, hour, 0)
    assert nice_time(dt, "ast", use_24hour=mode == "24h",
                     use_ampm=mode == "ampm") == expected


@pytest.mark.parametrize("tag", ["ast", "ast-ES"])
def test_every_year(tag):
    wrong = [y for y in range(1, 10000)
             if nice_year(datetime(y, 1, 1), tag) != _cardinal(y)]
    assert wrong == []
    assert nice_year(datetime(101, 1, 1), tag, bc=True) == "cientu un a.C."


def test_year_examples():
    assert nice_year(datetime(101, 1, 1), "ast") == "cientu un"
    assert nice_year(datetime(1001, 1, 1), "ast") == "mil un"
    assert nice_year(datetime(1020, 1, 1), "ast") == "mil venti"
    assert nice_year(datetime(1984, 1, 1), "ast") == \
        "mil novecientos ochenta y cuatro"


@pytest.mark.parametrize("tag", ["ast", "ast-ES"])
def test_dates(tag):
    for d in range(366):
        dt = datetime(2024, 1, 1) + timedelta(d)
        month = _MONTHS[dt.month - 1]
        date = f"{_cardinal(dt.day)} {_de(month)} de dos mil venticuatro"
        assert nice_date(dt, tag) == f"{_WEEKDAYS[dt.weekday()]}, {date}"
        assert nice_date(dt, tag, include_weekday=False) == date
        assert nice_day(dt, tag) == f"{dt.day} {_de(month)}"
        assert nice_day(dt, tag, date_format="MDY") == f"{month} {dt.day}"
        assert nice_weekday(dt, tag) == _WEEKDAYS[dt.weekday()]
        assert nice_month(dt, tag) == month


def test_relative_days_and_date_time():
    now = datetime(2025, 3, 4)
    assert nice_date(now, "ast", now) == "güei"
    assert nice_date(now + timedelta(1), "ast", now) == "mañana"
    assert nice_date(now - timedelta(1), "ast", now) == "ayeri"
    assert nice_date_time(datetime(2025, 4, 10, 2, 0), "ast", now=now) == \
        "xueves, diez d'abril a les dos"
    assert nice_date_time(datetime(2024, 4, 10, 13, 5), "ast", now=now) == \
        "miércoles, diez d'abril de dos mil venticuatro a la una y cinco"
