"""Dutch years, 00:00 and the spoken API against hand-typed expectations.

The rules: Taaladvies.net "Uitspraak 2020" (1110 to 1999 as two words, "twaalf
vijftig"; 2001 to 2999 with "tweeduizend"), e-ANS 7.1.1.1.2 ("negentienhonderd
drie": a rest from 1 to 9 keeps "honderd"), Onze Taal "Hoe spreek je het
jaartal 2026 uit?" ("tweeduizend één") and CLDR nl dayPeriods ("middernacht"
at 00:00 with a day period). The oracle shares no code with chronologia or
ovos-number-parser.
"""
from datetime import datetime

import pytest

from ovos_date_parser import nice_date, nice_date_time, nice_time, nice_year
from ovos_date_parser import spoken

UNITS = ["nul", "één", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht",
         "negen", "tien", "elf", "twaalf", "dertien", "veertien", "vijftien",
         "zestien", "zeventien", "achttien", "negentien"]
TENS = {2: "twintig", 3: "dertig", 4: "veertig", 5: "vijftig", 6: "zestig",
        7: "zeventig", 8: "tachtig", 9: "negentig"}


def below_100(n):
    if n < 20:
        return UNITS[n]
    unit, tens = n % 10, TENS[n // 10]
    if unit == 0:
        return tens
    return ("een" if unit == 1 else UNITS[unit]) + (
        "ën" if unit in (2, 3) else "en") + tens


def below_1000(n):
    hundreds, rest = divmod(n, 100)
    words = ("" if hundreds == 1 else UNITS[hundreds]) + "honderd" \
        if hundreds else ""
    if rest:
        words += "een" if words and rest == 1 else below_100(rest)
    return words


def year_words(year):
    if year < 100:
        return below_100(year)
    if year < 1000:
        return below_1000(year)
    if 1100 <= year < 2000:
        rest = year % 100
        if rest >= 10:
            return below_100(year // 100) + " " + below_100(rest)
        return below_100(year // 100) + "honderd" + (
            "" if rest == 0 else "een" if rest == 1 else below_100(rest))
    head, rest = year // 1000, year % 1000
    head_words = ("" if head == 1 else below_100(head)) + "duizend"
    if not rest:
        return head_words
    return head_words + " " + ("één" if rest == 1 else below_1000(rest))


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_every_year_against_the_oracle(lang):
    wrong = {year: nice_year(datetime(year, 1, 1), lang)
             for year in range(1, 10000)
             if nice_year(datetime(year, 1, 1), lang) != year_words(year)}
    assert wrong == {}


@pytest.mark.parametrize("year,words", [
    (1, "één"), (1001, "duizend één"), (1101, "elfhonderdeen"),
    (1909, "negentienhonderdnegen"), (2001, "tweeduizend één"),
    (2100, "tweeduizend honderd"), (2150, "tweeduizend honderdvijftig"),
    (2999, "tweeduizend negenhonderdnegenennegentig"),
    (5001, "vijfduizend één"),
])
def test_years_that_were_legacy(year, words):
    assert nice_year(datetime(year, 1, 1), "nl") == words
    assert spoken.spoken_year("nl", year) == words


def test_date_in_a_year_that_was_legacy_has_no_comma():
    assert nice_date(datetime(2150, 3, 28), "nl") == \
        "zaterdag, achtentwintig maart tweeduizend honderdvijftig"


def test_midnight_with_a_period_is_the_cldr_name():
    assert nice_time(datetime(2024, 1, 1, 0, 0), "nl", use_ampm=True) == \
        "middernacht"
    assert nice_date_time(datetime(2024, 3, 28, 0, 0), "nl-BE", None,
                          use_ampm=True) == \
        "donderdag, achtentwintig maart tweeduizend vierentwintig om middernacht"


def test_midnight_without_a_period_stays_legacy():
    assert nice_time(datetime(2024, 1, 1, 0, 0), "nl-NL") == "Middernacht"


def test_spoken_units_have_no_reading_at_midnight():
    with pytest.raises(spoken.UnsupportedForm):
        spoken.spoken_time("nl", 0, 0, clock="12h", style="units", period=True)
