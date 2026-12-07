"""The Occitan clock, year and date, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The cited
rules: oc.wikipedia "Lengadocian" (oldid 2493718), "Expression de l'ora":
"Xh15: es/son X ora(s) (passada(s) d'/e) un quart", "entre Xh31 e Xh59:
es/son X+1 oras mens/manca + nombre de minutas [ex: 10h50: Son onze oras
mens/manca dètz]", "(del matin, de l'après-miègjorn)". Alibèrt (IEAA 2019,
"Principis gramaticals de l'occitan", p. 36): "cent, cent un, etc.", "dos
cents, etc.". Carrera 2010, "Elements bàsics de llengua occitana", p. 17:
"ièr", "uèi", "deman". Unicode CLDR oc: lowercase weekday and month names.

The other words and shapes keep the legacy text, because no source rules
them: "e quart" after midnight and noon, the 24-hour reading ("mièjanuèch e
onze", "cinc oras zèro zèro"), the day period of the moment with none in the
hours 0 and 12, the bounds 12, 19 and 22, and "a las" in a date and time.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_day, nice_month,
                              nice_time, nice_weekday, nice_year)

_UNITS = ["zèro", "un", "dos", "tres", "quatre", "cinc", "sièis", "sèt",
          "uèch", "nòu", "dètz", "onze", "dotze", "tretze", "catòrze",
          "quinze", "setze", "dètz-e-sèt", "dètz-e-uèch", "dètz-e-nòu"]
_TENS = ["", "", "vint", "trenta", "quaranta", "cinquanta", "seissanta",
         "setanta", "ochanta", "nonanta"]
_HOURS = ["", "una ora", "doas oras", "tres oras", "quatre oras", "cinc oras",
          "sièis oras", "sèt oras", "uèch oras", "nòu oras", "dètz oras",
          "onze oras"]
_WEEKDAYS = ["diluns", "dimars", "dimècres", "dijòus", "divendres",
             "dissabte", "dimenge"]
_MONTHS = ["genièr", "febrièr", "març", "abril", "mai", "junh", "julhet",
           "agost", "setembre", "octòbre", "novembre", "decembre"]


def _below_100(n):
    if n < 20:
        return _UNITS[n]
    tens, unit = divmod(n, 10)
    if not unit:
        return _TENS[tens]
    return _TENS[tens] + (" e " if tens == 2 else " ") + _UNITS[unit]


def _cardinal(n):
    words = []
    thousands, rest = divmod(n, 1000)
    if thousands:
        words.append("mila" if thousands == 1 else _UNITS[thousands] + " mila")
    hundreds, rest = divmod(rest, 100)
    if hundreds:
        words.append("cent" if hundreds == 1 else _UNITS[hundreds] + " cents")
    if rest:
        words.append(_below_100(rest))
    return " ".join(words)


def _hour(h):
    return {0: "mièjanuèch", 12: "miègjorn"}.get(h % 24) or _HOURS[h % 12]


def clock(h, m, mode):
    if mode == "24h":
        if h % 12 == 0:
            if not m:
                return _hour(h)
            return _hour(h) + " e " + ("mièg" if m == 30 else _below_100(m))
        hour = "una ora" if h == 1 else _below_100(h).replace(
            "un", "una").replace("dos", "doas") + " oras"
        if not m:
            return hour + " zèro zèro"
        return hour + (" zèro " if m < 10 else " ") + _below_100(m)
    if m == 0:
        text = _hour(h)
    elif m == 15:
        text = _hour(h) + (" e quart" if h % 12 == 0 else " e un quart")
    elif m == 30:
        text = _hour(h) + (" e mièg" if h % 12 == 0 else " e mièja")
    elif m == 45:
        text = _hour(h + 1) + " manca un quart"
    elif m > 30:
        text = _hour(h + 1) + " manca " + _below_100(60 - m)
    else:
        text = _hour(h) + " e " + _below_100(m)
    if mode == "ampm" and h % 12:
        text += (" del matin" if h < 12 else " de l'après-miègjorn" if h < 19
                 else " del ser" if h < 22 else " de la nuèch")
    return text


def _de(word):
    return ("d'" if word[0] in "aeiouò" else "de ") + word


def test_oracle_matches_the_sources():
    assert _cardinal(101) == "cent un"
    assert _cardinal(1914) == "mila nòu cents catòrze"
    assert clock(10, 50, "12h") == "onze oras manca dètz"
    assert clock(13, 0, "12h") == "una ora"
    assert clock(17, 0, "12h") == "cinc oras"
    assert clock(1, 45, "12h") == "doas oras manca un quart"


@pytest.mark.parametrize("tag", ["oc", "oc-FR"])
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


@pytest.mark.parametrize("tag", ["oc", "oc-FR"])
def test_every_year(tag):
    wrong = [y for y in range(1, 10000)
             if nice_year(datetime(y, 1, 1), tag) != _cardinal(y)]
    assert wrong == []
    assert nice_year(datetime(1101, 1, 1), tag, bc=True) == "mila cent un a.C."


@pytest.mark.parametrize("tag", ["oc", "oc-FR"])
def test_dates(tag):
    for d in range(366):
        dt = datetime(2024, 1, 1) + timedelta(d)
        month = _MONTHS[dt.month - 1]
        date = f"{_cardinal(dt.day)} {_de(month)} de dos mila vint e quatre"
        assert nice_date(dt, tag) == f"{_WEEKDAYS[dt.weekday()]}, {date}"
        assert nice_date(dt, tag, include_weekday=False) == date
        assert nice_day(dt, tag) == f"{dt.day} {month}"
        assert nice_day(dt, tag, date_format="MDY") == f"{month} {dt.day}"
        assert nice_weekday(dt, tag) == _WEEKDAYS[dt.weekday()]
        assert nice_month(dt, tag) == month


@pytest.mark.parametrize("now", [datetime(2023, 12, 31), datetime(2024, 2, 29),
                                 datetime(2024, 6, 15)])
def test_relative_dates(now):
    for d in range(366):
        dt = datetime(2024, 1, 1) + timedelta(d)
        offset = (dt.date() - now.date()).days
        if offset in (-1, 0, 1):
            expected = {-1: "ièr", 0: "uèi", 1: "deman"}[offset]
        else:
            expected = f"{_WEEKDAYS[dt.weekday()]}, {_cardinal(dt.day)}"
            if (dt.year, dt.month) != (now.year, now.month):
                expected += " " + _de(_MONTHS[dt.month - 1])
            if dt.year != now.year:
                expected += " de dos mila vint e quatre"
        assert nice_date(dt, "oc", now) == expected


def test_date_time():
    dt = datetime(2024, 6, 21, 16, 40)
    date = "divendres, vint e un de junh de dos mila vint e quatre"
    assert nice_date_time(dt, "oc") == f"{date} a las cinc oras manca vint"
    assert nice_date_time(dt, "oc", use_24hour=True) == \
        f"{date} a las setze oras quaranta"
    assert nice_date_time(dt, "oc", datetime(2024, 6, 20),
                          use_ampm=True) == \
        "deman a las cinc oras manca vint de l'après-miègjorn"
