"""Turkish clock times come from chronologia. The oracle below has its own
number words and day-period table and does not call the code under test."""
from datetime import datetime
from itertools import product

from ovos_date_parser import nice_time

_UNITS = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz",
          "dokuz"]
_TENS = {1: "on", 2: "yirmi", 3: "otuz", 4: "kırk", 5: "elli"}

# CLDR tr dayPeriods (format, abbreviated): night1 21:00-06:00, morning1
# 06:00-11:00, morning2 11:00-12:00, afternoon1 12:00-18:00, afternoon2
# 18:00-19:00, evening1 19:00-21:00. The period word comes before the time
# (CLDR tr timeFormats, pattern "B h:mm").
_PERIODS = ((6, "gece"), (11, "sabah"), (12, "öğleden önce"),
            (18, "öğleden sonra"), (19, "akşamüstü"), (21, "akşam"),
            (24, "gece"))


def _number(n):
    tens, unit = divmod(n, 10)
    if not tens:
        return _UNITS[unit]
    return _TENS[tens] + (" " + _UNITS[unit] if unit else "")


def _minutes(minute):
    # Balyemez 2008 p. 89: "saat dokuz sıfır beş"
    if not minute:
        return ""
    return " " + ("sıfır " if minute < 10 else "") + _number(minute)


def _oracle(hour, minute, use_24hour, use_ampm):
    if use_24hour:
        # hour 0 keeps the legacy text: "saat sıfır", "saat sıfır elli dokuz"
        return "saat " + _number(hour) + _minutes(minute)
    if minute == 0 and hour == 0:
        return "gece yarısı"
    if minute == 0 and hour == 12:
        return "öğle"
    text = _number(hour % 12 or 12) + _minutes(minute)
    if use_ampm:
        return next(w for h, w in _PERIODS if hour < h) + " " + text
    return "saat " + text


def test_every_minute():
    checked = 0
    for tag in ("tr", "tr-TR"):
        for h, m, u, a in product(range(24), range(60), (False, True),
                                  (False, True)):
            assert nice_time(datetime(2024, 1, 1, h, m), tag, use_24hour=u,
                             use_ampm=a) == _oracle(h, m, u, a), (tag, h, m, u, a)
            checked += 1
    assert checked == 2 * 24 * 60 * 4


def test_hour_zero_24h_keeps_legacy_text():
    assert nice_time(datetime(2024, 1, 1, 0, 0), "tr",
                     use_24hour=True) == "saat sıfır"
    assert nice_time(datetime(2024, 1, 1, 0, 59), "tr",
                     use_24hour=True) == "saat sıfır elli dokuz"
    assert nice_time(datetime(2024, 1, 1, 0, 5), "tr-TR",
                     use_24hour=True) == "saat sıfır sıfır beş"


def test_display_is_digits():
    dt = datetime(2024, 1, 1, 15, 7)
    assert nice_time(dt, "tr", speech=False) == "03:07"
    assert nice_time(dt, "tr", speech=False, use_24hour=True) == "15:07"
