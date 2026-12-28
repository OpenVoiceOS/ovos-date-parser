"""The Aragonese clock, year and date, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The cited
rules: Gobierno de Aragón, "El aragonés en el aula 1", p. 67, reads the
whole hour and the minutes 10, 15, 30, 40 and 45 as phrases ("As tres
oradas", "Diez d'as cuatro", "O cuarto d'as seis", "meya ta las nueu",
"Vente ta as seis", "O cuarto ta las zinco"). Academia Aragonesa de la
Lengua, Ortografía de l'aragonés: no "y" after the hundreds (7.4, "ciento
diez"), lowercase names (9.6 a), "mierques, abril"), "d'" only before a, e, i
and o ("l'11 d'agosto", "de 8 (de ueito)"), "a 30 de chinero de 2021".
Juanpabl's test in ovos-date-parser #292: no "y" after "mil" ("dos mil
vinte"). Omniglot: "catorce". Biquipedia "Mes" and CLDR an: "aviento".

The other words and shapes keep the legacy text, because no source rules
them, or the sources disagree: the 12-hour minutes off the textbook grid
("Son las cuatro y cinco"), the hour 1 ("Ye la una"), the 24-hour whole hour
("en punto"), no day period, and the number words un, cuatre, siet and
vintiún.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_day, nice_month,
                              nice_time, nice_weekday, nice_year)

_UNITS = ["zero", "un", "dos", "tres", "cuatre", "cinco", "seis", "siet",
          "ueito", "nueu", "diez", "once", "doce", "trece", "catorce",
          "quince", "deciséis", "decisiet", "deciueito", "decinueu"]
_VINTE = ["vinte", "vintiún", "vintidós", "vintitrés", "vinticuatre",
          "vinticinco", "vintiséis", "vintisiet", "vintiueito", "vintinueu"]
_TENS = ["", "", "", "trenta", "cuaranta", "cincuanta", "sixanta", "setanta",
         "uitanta", "novanta"]
_HUNDREDS = ["", "ciento", "docientos", "trecientos", "cuatrecientos",
             "cincocientos", "seicientos", "sietecientos", "uitcientos",
             "noucientos"]
_HOURS = ["doce", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete",
          "ueito", "nueu", "diez", "once", "doce"]
_WEEKDAYS = ["luns", "martes", "miercres", "chueves", "viernes", "sabado",
             "dominche"]
_MONTHS = ["chinero", "febrero", "marzo", "abril", "mayo", "chunyo",
           "chuliol", "agosto", "setiembre", "octubre", "noviembre",
           "aviento"]


def _below_100(n):
    if n < 20:
        return _UNITS[n]
    if n < 30:
        return _VINTE[n - 20]
    return _TENS[n // 10] + (f" y {_UNITS[n % 10]}" if n % 10 else "")


def _cardinal(n):
    words = []
    thousands, rest = divmod(n, 1000)
    if thousands:
        words.append("mil" if thousands == 1 else _UNITS[thousands] + " mil")
    hundreds, rest = divmod(rest, 100)
    if hundreds:
        words.append("cient" if hundreds == 1 and not rest else
                     _HUNDREDS[hundreds])
    if rest:
        words.append(_below_100(rest))
    return " ".join(words)


def _legacy_clock(h12, m):
    after = h12 % 12 + 1
    if m == 30:
        return f"Ye la meya pa las {_HOURS[after]}"
    if m == 45:
        return f"Son los tres cuartos pa las {_HOURS[after]}"
    if m > 30:
        h12, minutes = after, f" menos {_below_100(60 - m)}"
    else:
        minutes = f" y {_below_100(m)}" if m else ""
    if h12 == 1:
        return "Ye la una" + minutes
    return f"Son las {_HOURS[h12]}" + minutes


def clock(h, m, mode):
    if mode == "24h":
        hour = _HOURS[h] if 0 < h <= 12 else _cardinal(h) if h else "zero"
        if m == 0:
            return f"{hour} en punto"
        return f"{hour} zero {_UNITS[m]}" if m < 10 else \
            f"{hour} {_below_100(m)}"
    h12 = h % 12 or 12
    after = h12 % 12 + 1
    phrases = {0: (h12, "as {} oradas"), 10: (h12, "diez d'as {}"),
               15: (h12, "o cuarto d'as {}"), 30: (after, "meya ta as {}"),
               40: (after, "vinte ta as {}"),
               45: (after, "o cuarto ta as {}")}
    if m in phrases and phrases[m][0] != 1:
        hour, text = phrases[m]
        return text.format(_HOURS[hour])
    return _legacy_clock(h12, m)


def _de(word):
    return ("d'" if word[0] in "aeio" else "de ") + word


@pytest.mark.parametrize("tag", ["an", "an-ES"])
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


@pytest.mark.parametrize("hour, minute, mode, expected", [
    (15, 0, "12h", "as tres oradas"),
    (8, 30, "12h", "meya ta as nueu"),
    (4, 45, "12h", "o cuarto ta as cinco"),
    (6, 15, "12h", "o cuarto d'as seis"),
    (4, 10, "12h", "diez d'as cuatro"),
    (5, 40, "ampm", "vinte ta as seis"),
    (13, 0, "12h", "Ye la una"),
    (12, 30, "12h", "Ye la meya pa las una"),
    (4, 5, "12h", "Son las cuatro y cinco"),
    (14, 14, "24h", "catorce catorce"),
    (21, 0, "24h", "vintiún en punto"),
])
def test_examples(hour, minute, mode, expected):
    dt = datetime(2025, 3, 4, hour, minute)
    assert nice_time(dt, "an", use_24hour=mode == "24h",
                     use_ampm=mode == "ampm") == expected


@pytest.mark.parametrize("tag", ["an", "an-ES"])
def test_every_year(tag):
    wrong = [y for y in range(1, 10000)
             if nice_year(datetime(y, 1, 1), tag) != _cardinal(y)]
    assert wrong == []
    assert nice_year(datetime(1001, 1, 1), tag, bc=True) == "mil un a.C."


def test_year_examples():
    assert nice_year(datetime(2020, 1, 1), "an") == "dos mil vinte"
    assert nice_year(datetime(110, 1, 1), "an") == "ciento diez"
    assert nice_year(datetime(1914, 1, 1), "an") == "mil noucientos catorce"


@pytest.mark.parametrize("tag", ["an", "an-ES"])
def test_dates(tag):
    for d in range(366):
        dt = datetime(2024, 1, 1) + timedelta(d)
        month = _MONTHS[dt.month - 1]
        date = f"{_cardinal(dt.day)} {_de(month)} de dos mil vinticuatre"
        assert nice_date(dt, tag) == f"{_WEEKDAYS[dt.weekday()]}, {date}"
        assert nice_date(dt, tag, include_weekday=False) == date
        assert nice_day(dt, tag) == f"{dt.day} {_de(month)}"
        assert nice_day(dt, tag, date_format="MDY") == f"{month} {dt.day}"
        assert nice_weekday(dt, tag) == _WEEKDAYS[dt.weekday()]
        assert nice_month(dt, tag) == month


def test_shortened_dates_and_date_time():
    now = datetime(2024, 6, 20)
    assert nice_date(datetime(2024, 6, 21), "an", now) == "viernes, vintiún"
    assert nice_date(datetime(2024, 6, 20), "an", now) == "chueves, vinte"
    assert nice_date(datetime(2024, 12, 1), "an", now) == \
        "dominche, un d'aviento"
    dt = datetime(2024, 6, 21, 16, 10)
    date = "viernes, vintiún de chunyo de dos mil vinticuatre"
    assert nice_date_time(dt, "an") == f"{date}, diez d'as cuatro"
    assert nice_date_time(dt, "an", use_24hour=True) == \
        f"{date} a las deciséis diez"
    assert nice_date_time(dt.replace(minute=5), "an") == \
        f"{date}, son las cuatro y cinco"


def test_one_fifteen_is_not_a_quarter_to():
    # Textbook p. 67 reads «O cuarto ta las zinco» as 4:45: «pa/ta» counts
    # towards the hour, so 1:15 must not read «cuarto pa las dos».
    for hour in (1, 13):
        assert nice_time(datetime(2025, 1, 1, hour, 15), "an") == \
            "Ye la una y quince"

