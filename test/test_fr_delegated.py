"""The 12-hour French clock with a day period, every minute of the day.

The expected text comes from the rules of TLFi "heure", "quart" and "demi" and
the day periods of CLDR fr (morning1 04:00-12:00, afternoon1 12:00-18:00,
evening1 18:00-24:00), written out here with hand-typed number words. The
oracle shares no code with chronologia or ovos-number-parser.
"""
from datetime import datetime

import pytest

from ovos_date_parser import nice_time

UNITS = ["", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit",
         "neuf", "dix", "onze", "douze", "treize", "quatorze", "quinze",
         "seize", "dix-sept", "dix-huit", "dix-neuf"]
TENS = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante"}
HOURS = [None, "une", "deux", "trois", "quatre", "cinq", "six", "sept", "huit",
         "neuf", "dix", "onze"]


def minutes(m):
    """The minute count, feminine: the noun "minute" is understood."""
    if m < 20:
        return "une" if m == 1 else UNITS[m]
    tens, unit = m // 10 * 10, m % 10
    if unit == 0:
        return TENS[tens]
    return TENS[tens] + (" et une" if unit == 1 else "-" + UNITS[unit])


def hour_name(hour):
    if hour % 24 == 0:
        return "minuit"
    if hour == 12:
        return "midi"
    n = hour % 12
    return HOURS[n] + (" heure" if n == 1 else " heures")


def oracle(hour, minute, ampm):
    # TLFi "heure": after the half hour, only 35, 40, 45, 50, 55 read "moins"
    # and the next hour; CNRTL "un": "moins vingt-cinq"; TLFi "quart"
    if minute in (35, 40, 45, 50, 55):
        named = hour_name((hour + 1) % 24)
        text = named + (" moins le quart" if minute == 45
                        else " moins " + minutes(60 - minute))
    else:
        named = hour_name(hour)
        text = named
        if minute == 15:
            text += " et quart"
        elif minute == 30:
            # TLFi "demi": "midi et demi", "une heure et demie"
            text += " et demi" if named in ("midi", "minuit") else " et demie"
        elif minute:
            text += " " + minutes(minute)
    if ampm and named not in ("midi", "minuit"):
        # TLFi "heure": the period of the hour that is spoken; CLDR fr bands
        # by the clock time
        if hour < 12:
            text += " du matin"
        elif hour < 18:
            text += " de l'après-midi"
        else:
            text += " du soir"
    return text


@pytest.mark.parametrize("ampm", [False, True])
@pytest.mark.parametrize("lang", ["fr", "fr-FR", "fr-CA", "fr-BE", "fr-CH"])
def test_every_minute_of_the_12_hour_clock(lang, ampm):
    wrong = []
    for hour in range(24):
        for minute in range(60):
            got = nice_time(datetime(2025, 1, 1, hour, minute), lang,
                            use_ampm=ampm)
            want = oracle(hour, minute, ampm)
            if got != want:
                wrong.append((hour, minute, got, want))
    assert wrong == []


@pytest.mark.parametrize("hour,minute,text", [
    # CLDR fr: afternoon1 runs to 18:00, so 17:35 is still the afternoon
    (17, 35, "six heures moins vingt-cinq de l'après-midi"),
    (17, 55, "six heures moins cinq de l'après-midi"),
    (18, 5, "six heures cinq du soir"),
    # TLFi "heure": midi and minuit name the hour and the part of the day
    (23, 35, "minuit moins vingt-cinq"),
    (11, 45, "midi moins le quart"),
    (5, 30, "cinq heures et demie du matin"),
    (0, 30, "minuit et demi"),
    (13, 21, "une heure vingt et une de l'après-midi"),
    (13, 1, "une heure une de l'après-midi"),
])
def test_named_rows(hour, minute, text):
    assert nice_time(datetime(2025, 1, 1, hour, minute), "fr-FR",
                     use_ampm=True) == text
