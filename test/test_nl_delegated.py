"""Dutch years, 00:00 and the spoken API against hand-typed expectations.

The rules, with the oracle in this file sharing no code with chronologia or
ovos-number-parser:

* nice_year reads 1110 to 1999 as two words ("negentien veertien"): Taaladvies.net
  "Uitspraak 2020" says "Vaak wordt het woorddeel honderd in de uitspraak
  weggelaten". A rest from 1 to 9 keeps "honderd" (e-ANS 7.1.1.1.2,
  "negentienhonderddrie").
* spoken_year and spoken_date read 1110 to 1999 with "honderd" in one word
  ("negentienhonderdveertien"): "Jaartallen uit de twaalfde tot en met de
  twintigste eeuw worden vrijwel altijd uitgesproken als een honderdtal".
* 2100, 3100 up to 9100 are compounds on "-honderd" in nice_year: e-ANS
  7.1.1.1.2 "éénentwintighonderd in plaats van tweeduizend honderd". The
  spoken API reads them with "duizend".
* The other years from 2001 up read "tweeduizend" and a rest: e-ANS 7.1.1.1.2
  "Voor jaartallen daarboven is 25a gebruikelijk" (25a: "tweeduizend één"),
  and Onze Taal "Hoe spreek je het jaartal 2026 uit?" ("tweeduizend één").
* CLDR nl dayPeriods names 00:00 "middernacht" with a day period.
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


def hundreds_form(year):
    rest = year % 100
    return below_100(year // 100) + "honderd" + (
        "" if rest == 0 else "een" if rest == 1 else below_100(rest))


def year_words(year, full_hundreds):
    if year < 100:
        return below_100(year)
    if year < 1000:
        return below_1000(year)
    if 1100 <= year < 2000:
        if year % 100 >= 10 and not full_hundreds:
            return below_100(year // 100) + " " + below_100(year % 100)
        return hundreds_form(year)
    if year % 1000 == 100 and year >= 2100 and not full_hundreds:
        return hundreds_form(year)
    head, rest = year // 1000, year % 1000
    head_words = ("" if head == 1 else below_100(head)) + "duizend"
    if not rest:
        return head_words
    return head_words + " " + ("één" if rest == 1 else below_1000(rest))


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_every_nice_year_against_the_oracle(lang):
    wrong = {year: nice_year(datetime(year, 1, 1), lang)
             for year in range(1, 10000)
             if nice_year(datetime(year, 1, 1), lang)
             != year_words(year, False)}
    assert wrong == {}


@pytest.mark.parametrize("lang", ["nl", "nl-NL", "nl-BE"])
def test_every_spoken_year_against_the_oracle(lang):
    wrong = {year: spoken.spoken_year(lang, year)
             for year in range(1, 10000)
             if spoken.spoken_year(lang, year) != year_words(year, True)}
    assert wrong == {}


@pytest.mark.parametrize("year,words", [
    (1914, "negentien veertien"), (1250, "twaalf vijftig"),
    (2100, "eenentwintighonderd"), (3100, "eenendertighonderd"),
    (9100, "eenennegentighonderd"),
])
def test_nice_year_pinned(year, words):
    assert nice_year(datetime(year, 1, 1), "nl") == words


@pytest.mark.parametrize("year,words", [
    (1914, "negentienhonderdveertien"), (1250, "twaalfhonderdvijftig"),
    (1110, "elfhonderdtien"), (1999, "negentienhonderdnegenennegentig"),
    (2100, "tweeduizend honderd"),
])
def test_spoken_year_keeps_the_hundreds(year, words):
    assert spoken.spoken_year("nl-BE", year) == words


def test_spoken_date_keeps_the_hundreds():
    assert spoken.spoken_date("nl", day=28, month=7, year=1914) == \
        "achtentwintig juli negentienhonderdveertien"
    assert spoken.spoken_date("nl", year=1914) == "negentienhonderdveertien"


@pytest.mark.parametrize("year,words", [
    (1, "één"), (1001, "duizend één"), (1101, "elfhonderdeen"),
    (1909, "negentienhonderdnegen"), (2001, "tweeduizend één"),
    (2150, "tweeduizend honderdvijftig"),
    (2999, "tweeduizend negenhonderdnegenennegentig"),
    (5001, "vijfduizend één"),
])
def test_years_that_were_legacy(year, words):
    assert nice_year(datetime(year, 1, 1), "nl") == words
    assert spoken.spoken_year("nl", year) == words


def test_date_in_a_year_that_was_legacy_has_no_comma():
    assert nice_date(datetime(2150, 3, 28), "nl") == \
        "zaterdag, achtentwintig maart tweeduizend honderdvijftig"


def test_date_in_a_year_that_keeps_the_legacy_text():
    assert nice_date(datetime(2100, 3, 28), "nl") == \
        "zondag, achtentwintig maart, eenentwintighonderd"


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
