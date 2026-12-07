"""German 12-hour times and the display form against hand-typed expectations.

The oracle in this file shares no code with chronologia or ovos-number-parser.
The rules:

* The clock reads the hour, "Uhr" and the minutes (Duden, "Uhr": "elf Uhr
  sieben"); the hour 1 is "ein" before "Uhr" (Duden, "Uhr": "es ist ein Uhr").
* The quarter and the half hour read as phrases: "viertel elf", "halb elf",
  "Viertel vor elf" (DWDS, "halb": "halb zwölf Uhr (= elf Uhr dreißig)";
  DWDS, "Uhr": "(ein) Viertel vor sechs"). openthesaurus marks both
  "viertel nach (zwölf)" and "viertel (eins)" as regional, so :15 keeps the
  legacy "viertel" before the next hour. It marks "dreiviertel (eins)"
  "österr.", so de-AT keeps the legacy "dreiviertel" at :45. The bare hour 1
  in a phrase is "eins".
* 00:00 is "Mitternacht" (Duden, "Mitternacht"). The other minutes of the
  hour 0 read "null Uhr" (Duden, "Mitternacht": "null Uhr, vierundzwanzig
  Uhr, zwölf Uhr nachts"). The hour 12 reads "zwölf Uhr" (DWDS, "Uhr":
  "Punkt zwölf Uhr mittags").
* The day period: Unicode CLDR de dayPeriods (supplemental), night1 00:00 to
  05:00 "nachts", morning1 05:00 to 10:00 "morgens", morning2 10:00 to 12:00
  "vormittags", afternoon1 12:00 to 13:00 "mittags", afternoon2 13:00 to
  18:00 "nachmittags", evening1 18:00 to 24:00 "abends". The hours 22 and 23
  keep "nachts" (Gottschewski, "Uhrzeiten": "nachts" 22:00 to 6:00).
* de-CH writes "ss" for "ß" (Amtliches Regelwerk, § 25 E2).
* Display: "HH:MM uhr" with the legacy bands nachts 0-2, morgens 3-11,
  nachmittags 12-17, abends 18-21, nachts 22-23.
"""
from datetime import datetime

import pytest

from ovos_date_parser import nice_time

UNITS = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben",
         "acht", "neun", "zehn", "elf", "zwölf", "dreizehn", "vierzehn",
         "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"]
TENS = {2: "zwanzig", 3: "dreißig", 4: "vierzig", 5: "fünfzig"}
TAGS = ["de", "de-DE", "de-AT", "de-CH"]


def number(n):
    if n < 20:
        return UNITS[n]
    tens, unit = divmod(n, 10)
    if not unit:
        return TENS[tens]
    return ("ein" if unit == 1 else UNITS[unit]) + "und" + TENS[tens]


def clock_hour(hour):
    return hour % 12 or 12


def period(hour):
    if hour >= 22:
        return "nachts"
    for start, word in ((18, "abends"), (13, "nachmittags"), (12, "mittags"),
                        (10, "vormittags"), (5, "morgens"), (0, "nachts")):
        if hour >= start:
            return word


def expected(hour, minute, use_ampm, tag):
    if hour == 0 and minute == 0:
        return "Mitternacht"
    after = clock_hour(hour + 1)
    if minute == 15:
        text = "viertel " + number(after)
    elif minute == 30:
        text = "halb " + number(after)
    elif minute == 45 and tag == "de-AT":
        text = "dreiviertel " + number(after)
    elif minute == 45:
        text = "Viertel vor " + number(after)
    else:
        h = 0 if hour == 0 else clock_hour(hour)
        text = ("ein" if h == 1 else number(h)) + " Uhr"
        if minute:
            text += " " + number(minute)
    if use_ampm:
        text += " " + period(hour)
    if tag == "de-CH":
        text = text.replace("ß", "ss")
    return text


CASES = [(h, m) for h in range(24) for m in range(60)]


@pytest.mark.parametrize("tag", TAGS)
@pytest.mark.parametrize("use_ampm", [False, True])
def test_twelve_hour_clock(tag, use_ampm):
    wrong = [(h, m, nice_time(datetime(2024, 1, 1, h, m), tag,
                              use_ampm=use_ampm), expected(h, m, use_ampm, tag))
             for h, m in CASES]
    wrong = [row for row in wrong if row[2] != row[3]]
    assert not wrong, wrong[:10]


@pytest.mark.parametrize("hour,minute,text", [
    (0, 11, "null Uhr elf"),
    (12, 11, "zwölf Uhr elf"),
    (12, 0, "zwölf Uhr"),
    (10, 15, "viertel elf"),
    (10, 45, "Viertel vor elf"),
    (14, 30, "halb drei"),
    (1, 5, "ein Uhr fünf"),
])
def test_hand_typed_rows(hour, minute, text):
    assert nice_time(datetime(2024, 1, 1, hour, minute), "de-DE") == text


@pytest.mark.parametrize("hour,minute,text", [
    (10, 15, "viertel elf"),
    (10, 45, "dreiviertel elf"),
    (12, 45, "dreiviertel eins"),
])
def test_austrian_quarters(hour, minute, text):
    assert nice_time(datetime(2024, 1, 1, hour, minute), "de-AT") == text


def test_night_period_once(monkeypatch):
    """A text that already ends in "nachts" gets no second "nachts"."""
    from ovos_date_parser import _delegate
    monkeypatch.setattr(_delegate.spoken, "spoken_time",
                        lambda *args, **kwargs: "zehn Uhr nachts")
    assert nice_time(datetime(2024, 1, 1, 22, 0), "de-DE",
                     use_ampm=True) == "zehn Uhr nachts"


@pytest.mark.parametrize("hour,minute,text", [
    (3, 0, "drei Uhr nachts"),
    (10, 0, "zehn Uhr vormittags"),
    (12, 5, "zwölf Uhr fünf mittags"),
    (22, 0, "zehn Uhr nachts"),
    (0, 0, "Mitternacht"),
])
def test_hand_typed_periods(hour, minute, text):
    assert nice_time(datetime(2024, 1, 1, hour, minute), "de-DE",
                     use_ampm=True) == text


LEGACY_DISPLAY_BANDS = [(22, "nachts"), (18, "abends"), (12, "nachmittags"),
                        (3, "morgens"), (0, "nachts")]


@pytest.mark.parametrize("use_24hour", [False, True])
@pytest.mark.parametrize("use_ampm", [False, True])
def test_display(use_24hour, use_ampm):
    for hour, minute in CASES:
        shown = hour if use_24hour else clock_hour(hour)
        text = f"{shown:02d}:{minute:02d} uhr"
        if use_ampm:
            text += " " + next(w for s, w in LEGACY_DISPLAY_BANDS if hour >= s)
        assert nice_time(datetime(2024, 1, 1, hour, minute), "de",
                         speech=False, use_24hour=use_24hour,
                         use_ampm=use_ampm) == text
