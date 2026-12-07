"""The Galician clock, year and date, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. Its rules:
the cardinals of RAG and ILG, Normas ortográficas e morfolóxicas do idioma
galego (23rd edition), 16.1, with no "e" after the hundreds ("cento un, cento
unha"; "sete trescentos corenta e cincoavos", 16.4) or after "mil" (DOG 2020,
Decreto 13/2020, "dez de febreiro de dous mil vinte"; Decreto 45/2001, "un de
febreiro de dous mil un"); the hour word is feminine like "hora" ("dous/dúas",
"vinte e un / vinte e unha"); the 24-hour whole hour takes "horas" (EGAP,
"ás dezaoito horas"); the day and the month join with "de" (Universidade de
Vigo, "do 15 de xaneiro"). The 12-hour phrase and the day periods keep the
legacy shape, which no saved source rules either way.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_day, nice_time,
                              nice_year)

_UNITS = ["cero", "un", "dous", "tres", "catro", "cinco", "seis", "sete",
          "oito", "nove", "dez", "once", "doce", "trece", "catorce", "quince",
          "dezaseis", "dezasete", "dezaoito", "dezanove"]
_TENS = ["", "", "vinte", "trinta", "corenta", "cincuenta", "sesenta",
         "setenta", "oitenta", "noventa"]
_HUNDREDS = ["", "cento", "douscentos", "trescentos", "catrocentos",
             "cincocentos", "seiscentos", "setecentos", "oitocentos",
             "novecentos"]


def _below_100(n):
    if n < 20:
        return _UNITS[n]
    return _TENS[n // 10] + (f" e {_UNITS[n % 10]}" if n % 10 else "")


def _cardinal(n):
    words = []
    thousands, rest = divmod(n, 1000)
    if thousands:
        words.append("mil" if thousands == 1 else _UNITS[thousands] + " mil")
    hundreds, rest = divmod(rest, 100)
    if hundreds:
        words.append("cen" if hundreds == 1 and not rest else
                     _HUNDREDS[hundreds])
    if rest:
        words.append(_below_100(rest))
    return " ".join(words)


def _hour(h):
    word = _cardinal(h) if h else "cero"
    for masculine, feminine in (("un", "unha"), ("dous", "dúas")):
        if word.endswith(masculine):
            word = word[:-len(masculine)] + feminine
    return word


def _article(text):
    return ("a " if text.startswith("unha") else "as ") + text


def clock(h, m, mode):
    if mode == "24h":
        if m == 0:
            return "a unha cero cero" if h == 1 else f"as {_hour(h)} horas"
        minutes = f"cero {_UNITS[m]}" if m < 10 else _below_100(m)
        return _article(f"{_hour(h)} {minutes}")
    before = {35: "vinte e cinco", 40: "vinte", 45: "cuarto", 50: "dez",
              55: "cinco"}
    if m in before:
        h, minutes = h + 1, " menos " + before[m]
    else:
        minutes = {0: "", 15: " e cuarto", 30: " e media"}.get(
            m, f" e {_below_100(m)}")
    text = _hour(h % 12 or 12) + minutes
    if mode == "ampm":
        text += (" da madrugada" if h < 6 else " da mañá" if h < 13
                 else " da tarde" if h < 21 else " da noite")
    elif m == 0:
        text += " en punto"
    return _article(text)


@pytest.mark.parametrize("tag", ["gl", "gl-ES"])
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
    (2, "12h", "as dúas en punto"),
    (14, "ampm", "as dúas da tarde"),
    (21, "24h", "as vinte e unha horas"),
    (22, "24h", "as vinte e dúas horas"),
    (12, "ampm", "as doce da mañá"),
])
def test_examples(hour, mode, expected):
    dt = datetime(2025, 3, 4, hour, 0)
    assert nice_time(dt, "gl", use_24hour=mode == "24h",
                     use_ampm=mode == "ampm") == expected


@pytest.mark.parametrize("tag", ["gl", "gl-ES"])
def test_every_year(tag):
    wrong = [y for y in range(1, 10000)
             if nice_year(datetime(y, 1, 1), tag) != _cardinal(y)]
    assert wrong == []
    assert nice_year(datetime(101, 1, 1), tag, bc=True) == "cento un a.C."


def test_year_examples():
    assert nice_year(datetime(2020, 1, 1), "gl") == "dous mil vinte"
    assert nice_year(datetime(2001, 1, 1), "gl") == "dous mil un"
    assert nice_year(datetime(117, 1, 1), "gl") == "cento dezasete"
    assert nice_year(datetime(1984, 1, 1), "gl") == \
        "mil novecentos oitenta e catro"


def test_dates():
    weekdays = ["luns", "martes", "mércores", "xoves", "venres", "sábado",
                "domingo"]
    months = ["xaneiro", "febreiro", "marzo", "abril", "maio", "xuño",
              "xullo", "agosto", "setembro", "outubro", "novembro",
              "decembro"]
    for d in range(366):
        dt = datetime(2024, 1, 1) + timedelta(d)
        date = f"{_cardinal(dt.day)} de {months[dt.month - 1]} de dous mil " \
               "vinte e catro"
        assert nice_date(dt, "gl") == f"{weekdays[dt.weekday()]}, {date}"
        assert nice_day(dt, "gl") == f"{dt.day} de {months[dt.month - 1]}"


def test_date_time_contracts_the_article():
    now = datetime(2025, 1, 1)
    dt = datetime(2025, 3, 4, 2, 0)
    assert nice_date_time(dt, "gl", now=now) == \
        "martes, catro de marzo ás dúas en punto"
    assert nice_date_time(dt.replace(hour=13, minute=5), "gl", now=now) == \
        "martes, catro de marzo á unha e cinco"
