"""The Portuguese writers after the removal of dates_pt.py.

The oracle below is written by hand from the rules that the sources state and
shares no code with chronologia or ovos-number-parser:

- A whole hour takes the noun "hora"/"horas": Cunha & Cintra, "Nova Gramática
  do Português Contemporâneo", via Ciberdúvidas 32700, "Chegaremos às seis
  horas do dia primeiro de maio".
- Zero hours: plural in Portugal (Dicio, "Em Portugal, o zero é encarado como
  plural: ... zero horas"), singular in Brazil (FLiP DID 1881, "à zero hora").
- pt-BR number words: Cunha & Cintra 2017 p. 386, "Em Portugal empregam-se
  normalmente dezasseis, dezassete e dezanove, variantes desusadas no Brasil";
  "No Brasil quatorze alterna com catorze", and the writers say "quatorze".
- The 12-hour phrase ("e um quarto", "e meia", "menos", "em ponto") is the
  legacy shape in pt-PT and pt-BR. pt-PT names the day period of the hour that
  the phrase names; pt-BR keeps the period of the moment.
"""
from datetime import datetime

import pytest

from ovos_date_parser import (
    nice_date, nice_date_time, nice_day, nice_month, nice_time, nice_weekday,
    nice_year,
)

UNITS = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete",
         "oito", "nove", "dez", "onze", "doze", "treze", "catorze", "quinze",
         "dezasseis", "dezassete", "dezoito", "dezanove"]
TENS = {2: "vinte", 3: "trinta", 4: "quarenta", 5: "cinquenta"}
BR_SPELLING = {"catorze": "quatorze", "dezasseis": "dezesseis", "dezassete": "dezessete",
               "dezanove": "dezenove"}
FEMININE = {"um": "uma", "dois": "duas"}
TAGS = {"pt": "PT", "pt-PT": "PT", "pt-BR": "BR", "pt-AO": "PT",
        "pt-MZ": "PT", "pt_BR": "BR"}


def masculine(n, region):
    if n < 20:
        word = UNITS[n]
    else:
        word = TENS[n // 10] + (" e " + UNITS[n % 10] if n % 10 else "")
    return BR_SPELLING.get(word, word) if region == "BR" else word


def feminine(n, region):
    words = masculine(n, region).split(" ")
    words[-1] = FEMININE.get(words[-1], words[-1])
    return " ".join(words)


def period(hour):
    """CLDR pt day periods: night1 0-6, morning1 6-12, afternoon1 12-19."""
    if hour < 6:
        return "da madrugada"
    if hour < 12:
        return "da manhã"
    if hour < 19:
        return "da tarde"
    return "da noite"


BEFORE = {35: "menos vinte e cinco", 40: "menos vinte",
          45: "menos um quarto", 50: "menos dez", 55: "menos cinco"}


def phrase(hour, minute, region, ampm):
    named = (hour + 1) % 24 if minute in BEFORE else hour
    if named == 0:
        text = "meia-noite"
    elif named == 12:
        text = "meio-dia"
    else:
        text = feminine(named % 12, region)
    if minute in BEFORE:
        text += " " + BEFORE[minute]
    elif minute == 15:
        text += " e um quarto"
    elif minute == 30:
        text += " e meia"
    elif minute:
        text += " e " + masculine(minute, region)
    elif not ampm:
        text += " em ponto"
    if ampm and named not in (0, 12):
        text += " " + period(named if region == "PT" else hour)
    return text


def clock24(hour, minute, region):
    if minute:
        return feminine(hour, region) + " e " + masculine(minute, region)
    if hour == 0:
        return "zero horas" if region == "PT" else "zero hora"
    return feminine(hour, region) + (" hora" if hour == 1 else " horas")


MINUTES = [(h, m) for h in range(24) for m in range(60)]


@pytest.mark.parametrize("tag,region", TAGS.items())
def test_every_minute_matches_the_oracle(tag, region):
    wrong = []
    for hour, minute in MINUTES:
        dt = datetime(2025, 3, 4, hour, minute)
        for cell, got, want in (
                ("12h", nice_time(dt, tag),
                 phrase(hour, minute, region, False)),
                ("ampm", nice_time(dt, tag, use_ampm=True),
                 phrase(hour, minute, region, True)),
                ("24h", nice_time(dt, tag, use_24hour=True),
                 clock24(hour, minute, region))):
            if got != want:
                wrong.append((f"{hour:02}:{minute:02}", cell, got, want))
    assert wrong == []


@pytest.mark.parametrize("tag,hour,expected", [
    ("pt-PT", 13, "treze horas"),
    ("pt-PT", 1, "uma hora"),
    ("pt-PT", 0, "zero horas"),
    ("pt-PT", 16, "dezasseis horas"),
    ("pt-BR", 16, "dezesseis horas"),
    ("pt-BR", 0, "zero hora"),
    ("pt-BR", 21, "vinte e uma horas"),
])
def test_whole_hour_on_the_24_hour_clock(tag, hour, expected):
    assert nice_time(datetime(2025, 3, 4, hour, 0), tag,
                     use_24hour=True) == expected


@pytest.mark.parametrize("tag,hour,minute,h24,expected", [
    ("pt-PT", 0, 0, True, "hoje às zero horas"),
    ("pt-BR", 0, 0, True, "hoje à zero hora"),
    ("pt-PT", 1, 0, True, "hoje à uma hora"),
    ("pt-PT", 13, 0, True, "hoje às treze horas"),
    ("pt-PT", 12, 30, False, "hoje ao meio-dia e meia"),
    ("pt-BR", 12, 30, False, "hoje ao meio-dia e meia"),
    ("pt-PT", 0, 15, False, "hoje à meia-noite e um quarto"),
    ("pt-BR", 0, 15, False, "hoje à meia-noite e um quarto"),
    ("pt-PT", 14, 35, False, "hoje às três menos vinte e cinco"),
])
def test_date_time_glue(tag, hour, minute, h24, expected):
    dt = datetime(2025, 3, 4, hour, minute)
    assert nice_date_time(dt, tag, dt, use_24hour=h24) == expected


@pytest.mark.parametrize("tag,hour,minute,expected", [
    ("pt-PT", 5, 45, "seis menos um quarto da manhã"),
    ("pt-BR", 5, 45, "seis menos um quarto da madrugada"),
    ("pt-PT", 18, 45, "sete menos um quarto da noite"),
    ("pt-BR", 18, 45, "sete menos um quarto da tarde"),
    ("pt-BR", 18, 16, "seis e dezesseis da tarde"),
    ("pt-BR", 11, 35, "meio-dia menos vinte e cinco"),
])
def test_day_period_rows(tag, hour, minute, expected):
    assert nice_time(datetime(2025, 3, 4, hour, minute), tag,
                     use_ampm=True) == expected


def test_names_and_days():
    dt = datetime(2024, 3, 5)
    assert nice_weekday(dt, "pt-PT") == "terça-feira"
    assert nice_month(dt, "pt-BR") == "março"
    assert nice_day(dt, "pt-PT") == "5 de março"
    assert nice_day(dt, "pt-PT", "MDY") == "março 5"
    assert nice_day(dt, "pt-PT", include_month=False) == "05"


def test_dates_and_years():
    now = datetime(2024, 5, 6)
    assert nice_date(datetime(2024, 5, 5), "pt-PT", now) == "ontem"
    assert nice_date(datetime(2024, 5, 6), "pt-BR", now) == "hoje"
    assert nice_date(datetime(2024, 5, 7), "pt-PT", now) == "amanhã"
    assert nice_date(datetime(2016, 5, 16), "pt-BR", now) == \
        "segunda-feira, dezesseis de maio de dois mil e dezesseis"
    assert nice_year(datetime(300, 1, 1), "pt-PT", bc=True) == "trezentos a.C."
    assert nice_year(datetime(1916, 1, 1), "pt-BR", bc=True) == \
        "mil novecentos e dezesseis a.C."
