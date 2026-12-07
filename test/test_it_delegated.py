"""The Italian clock of nice_time, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. Its rules:
the 24-hour clock reads the cardinal hour (Crusca 48, "le ore zero e trenta
minuti"; Treccani "mezzogiorno", "delle ore dodici"); the 12-hour whole hour
has no "in punto" (Treccani "mezzanotte", "è m., m. in punto"); the minutes 1
to 9 keep "zero"; the 12-hour phrase says "e un quarto", "e trenta" and "e tre
quarti" (Crusca 24272, Zingarelli: "sono le nove e tre quarti, o le dieci meno
un quarto"); the hour 1 is "una" (Crusca 236); 00:xx is "mezzanotte", and
12:xx is "dodici" without a day period (Crusca 2968, "alle dodici e mezza")
and "mezzogiorno" with one (Treccani "mezzogiorno", "è m. e un quarto"); the
day periods are the CLDR it bands, with "della mattina" (Treccani "mattina",
"alle dieci della (o di) m."), "di notte" (Treccani "notte", "le due di
(letter. della) n.") and "di sera" (Treccani "ora", "alle nove di sera").
"""
from datetime import datetime

import pytest

from ovos_date_parser import AstroDate, nice_date_time, nice_time
from ovos_date_parser import spoken

_UNITS = ["zero", "uno", "due", "tre", "quattro", "cinque", "sei", "sette",
          "otto", "nove", "dieci", "undici", "dodici", "tredici",
          "quattordici", "quindici", "sedici", "diciassette", "diciotto",
          "diciannove"]
_TENS = {2: "venti", 3: "trenta", 4: "quaranta", 5: "cinquanta"}


def _cardinal(n):
    if n < 20:
        return _UNITS[n]
    tens, unit = _TENS[n // 10], n % 10
    if unit == 0:
        return tens
    if unit in (1, 8):
        tens = tens[:-1]
    return tens + ("tré" if unit == 3 else _UNITS[unit])


def _hour(h):
    return "una" if h == 1 else _cardinal(h)


def _minutes(m, phrase):
    if phrase and m in (15, 30, 45):
        return {15: " e un quarto", 30: " e trenta", 45: " e tre quarti"}[m]
    if m == 0:
        return ""
    return (" e zero " if m < 10 else " e ") + _cardinal(m)


def oracle(h, m, clock):
    if clock == "24h":
        return _hour(h) + _minutes(m, False)
    ampm = clock == "ampm"
    if h == 0:
        word = "mezzanotte"
    elif h == 12 and (ampm or m == 0):
        word = "mezzogiorno"
    else:
        word = _hour(h % 12 or 12)
    text = word + _minutes(m, True)
    if ampm and h not in (0, 12):
        text += " " + ("di notte" if h < 6 else "della mattina" if h < 12
                       else "del pomeriggio" if h < 18 else "di sera")
    return text


def test_oracle_number_words():
    assert [_cardinal(n) for n in (21, 23, 28, 38, 40, 59)] == [
        "ventuno", "ventitré", "ventotto", "trentotto", "quaranta",
        "cinquantanove"]


CLOCKS = {"12h": dict(), "ampm": dict(use_ampm=True),
          "24h": dict(use_24hour=True)}


@pytest.mark.parametrize("lang", ["it", "it-IT", "it-CH", "it_IT"])
@pytest.mark.parametrize("clock", list(CLOCKS))
def test_every_minute(lang, clock):
    wrong = []
    for h in range(24):
        for m in range(60):
            got = nice_time(datetime(2025, 3, 4, h, m), lang, **CLOCKS[clock])
            if got != oracle(h, m, clock):
                wrong.append((f"{h:02}:{m:02}", got, oracle(h, m, clock)))
    assert not wrong, wrong[:5]


@pytest.mark.parametrize("hm,clock,expected", [
    ((0, 0), "24h", "zero"),
    ((13, 0), "24h", "tredici"),
    ((9, 5), "24h", "nove e zero cinque"),
    ((13, 0), "12h", "una"),
    ((14, 30), "12h", "due e trenta"),
    ((14, 45), "12h", "due e tre quarti"),
    ((12, 15), "12h", "dodici e un quarto"),
    ((12, 15), "ampm", "mezzogiorno e un quarto"),
    ((2, 10), "ampm", "due e dieci di notte"),
    ((5, 45), "ampm", "cinque e tre quarti di notte"),
    ((8, 22), "ampm", "otto e ventidue della mattina"),
    ((21, 0), "ampm", "nove di sera"),
])
def test_cited_rows(hm, clock, expected):
    assert nice_time(datetime(2025, 3, 4, *hm), "it-IT",
                     **CLOCKS[clock]) == expected


def test_display_reads_the_digits():
    dt = datetime(2025, 3, 4, 13, 2)
    assert nice_time(dt, "it", speech=False) == "1:02"
    assert nice_time(dt, "it", speech=False, use_ampm=True) == "1:02 PM"
    assert nice_time(dt, "it", speech=False, use_24hour=True) == "13:02"


def test_date_time_joins_the_clock():
    now = datetime(2025, 5, 1)
    assert nice_date_time(datetime(2025, 5, 5, 13, 0), "it", now) == \
        "lunedì, cinque alle una"
    assert nice_date_time(datetime(2025, 5, 5, 0, 30), "it", now,
                          use_24hour=True) == "lunedì, cinque alle zero e trenta"


@pytest.mark.parametrize("year", [10000, 0, -299])
def test_date_time_outside_the_datetime_range(year):
    text = nice_date_time(AstroDate(year, 3, 1, 13, 0), "it")
    assert text.endswith(" alle una")


@pytest.mark.parametrize("hm,period,expected", [
    ((0, 0), False, "dodici"),
    ((0, 0), True, "mezzanotte"),
    ((12, 15), False, "dodici e un quarto"),
    ((12, 15), True, "mezzogiorno e un quarto"),
    ((23, 45), False, "dodici meno un quarto"),
    ((5, 45), True, "sei meno un quarto di notte"),
    ((17, 45), True, "sei meno un quarto del pomeriggio"),
    ((14, 30), True, "due e mezza del pomeriggio"),
])
def test_spoken_phrase(hm, period, expected):
    assert spoken.spoken_time("it-IT", *hm, clock="12h", style="phrase",
                              period=period) == expected


def test_spoken_phrase_refuses_seconds_and_24h():
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_time("it", 14, 30, 5, clock="12h", style="phrase")
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_time("it", 14, 30, style="phrase")
