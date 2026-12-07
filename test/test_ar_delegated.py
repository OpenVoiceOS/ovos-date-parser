"""The Arabic clock and duration, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The cited
rules: Arabic Without Walls, chapter 9, Chart 2: "6:35 ... السابعة إلا خمس
وعشرين دقيقة", "6:50 ... السابعة إلا عشر دقائق", "6:55 ... السابعة إلا خمس
دقائق", "10:57 ... الحادية عشرة إلا ثلاث دقائق", "11:56 ... الثانية عشرة إلا
أربع دقائق"; Unicode CLDR ar dayPeriods: afternoon1 12:00 to 13:00 "ظهرًا", afternoon2 13:00 to 18:00 "بعد الظهر".

The other shapes keep the legacy text, because no source rules them: the
nominative minute count, midnight and noon, the 24-hour clock, the period
before 03:00 (the sources disagree) and the duration forms.
"""
import importlib
from datetime import datetime

import pytest

from ovos_date_parser import nice_date_time, nice_duration, nice_time

_HOURS = ["", "الواحدة", "الثانية", "الثالثة", "الرابعة", "الخامسة",
          "السادسة", "السابعة", "الثامنة", "التاسعة", "العاشرة",
          "الحادية عشرة", "الثانية عشرة"]
# cardinals as said before a feminine noun (gender polarity for 3 to 10)
_FEM = ["", "واحدة", "اثنتان", "ثلاث", "أربع", "خمس", "ست", "سبع", "ثمان",
        "تسع", "عشر", "إحدى عشرة", "اثنتا عشرة", "ثلاث عشرة", "أربع عشرة",
        "خمس عشرة", "ست عشرة", "سبع عشرة", "ثمان عشرة", "تسع عشرة"]
_MASC = ["صفر", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة",
         "ثمانية", "تسعة", "عشرة", "أحد عشر", "اثنا عشر", "ثلاثة عشر",
         "أربعة عشر", "خمسة عشر", "ستة عشر", "سبعة عشر", "ثمانية عشر",
         "تسعة عشر", "عشرون", "واحد وعشرون", "اثنان وعشرون", "ثلاثة وعشرون"]
_TENS = {2: "عشرون", 3: "ثلاثون", 4: "أربعون", 5: "خمسون"}
# the accusative after إلا (Chart 2: "إلا خمس وعشرين دقيقة")
_TO_HOUR = {35: "إلا خمس وعشرين دقيقة", 50: "إلا عشر دقائق",
            55: "إلا خمس دقائق", 56: "إلا أربع دقائق", 57: "إلا ثلاث دقائق",
            40: "إلا ثلثاً", 45: "إلا ربعاً"}
_FRACTIONS = {15: "والربع", 20: "والثلث", 30: "والنصف"}


def _fem(n):
    if n < 20:
        return _FEM[n]
    tens, unit = divmod(n, 10)
    return f"{_FEM[unit]} و{_TENS[tens]}" if unit else _TENS[tens]


def _count(n, one, two, few, feminine=True):
    if n == 1:
        return one
    if n == 2:
        return two
    number = _fem(n) if feminine else _MASC[n]
    return f"{number} {few if n <= 10 else one}"


def _minutes(n):
    return _count(n, "دقيقة", "دقيقتان", "دقائق")


def _period(hour):
    for start, word in ((18, "مساءً"), (13, "بعد الظهر"), (12, "ظهراً"),
                        (0, "صباحاً")):
        if hour >= start:
            return word


def _expected(hour, minute, use_24hour, use_ampm):
    if use_24hour:
        return _MASC[hour] + (" و" + _minutes(minute) if minute else "")
    if (hour, minute) == (0, 0):
        return "منتصف الليل"
    if (hour, minute) == (12, 0):
        return "الساعة الثانية عشرة ظهراً" if use_ampm else "الظهر"
    if minute in _TO_HOUR:
        text = f"الساعة {_HOURS[(hour + 1) % 12 or 12]} {_TO_HOUR[minute]}"
    elif minute in _FRACTIONS:
        text = f"الساعة {_HOURS[hour % 12 or 12]} {_FRACTIONS[minute]}"
    else:
        text = f"الساعة {_HOURS[hour % 12 or 12]}"
        if minute:
            text += " و" + _minutes(minute)
    return text + " " + _period(hour) if use_ampm else text


_TAGS = ["ar", "ar-SA", "ar-EG", "ar-MA", "ar-SY", "arz"]
_MODES = [(False, False), (False, True), (True, False)]


@pytest.mark.parametrize("tag", _TAGS)
@pytest.mark.parametrize("use_24hour,use_ampm", _MODES)
def test_every_minute(tag, use_24hour, use_ampm):
    for hour in range(24):
        for minute in range(60):
            dt = datetime(2025, 3, 7, hour, minute)
            assert nice_time(dt, tag, True, use_24hour, use_ampm) == \
                _expected(hour, minute, use_24hour, use_ampm), (hour, minute)


@pytest.mark.parametrize("hour,minute,text", [
    (7, 35, "الساعة الثامنة إلا خمس وعشرين دقيقة"),
    (12, 57, "الساعة الواحدة إلا ثلاث دقائق"),
    (11, 56, "الساعة الثانية عشرة إلا أربع دقائق"),
    (8, 32, "الساعة الثامنة واثنتان وثلاثون دقيقة"),
])
def test_cited_rows(hour, minute, text):
    assert nice_time(datetime(2025, 3, 7, hour, minute), "ar") == text


@pytest.mark.parametrize("hour,minute,text", [
    (1, 30, "الساعة الواحدة والنصف صباحاً"),
    (12, 50, "الساعة الواحدة إلا عشر دقائق ظهراً"),
    (12, 5, "الساعة الثانية عشرة وخمس دقائق ظهراً"),
    (15, 0, "الساعة الثالثة بعد الظهر"),
    (0, 30, "الساعة الثانية عشرة والنصف صباحاً"),
    (19, 0, "الساعة السابعة مساءً"),
])
def test_day_period(hour, minute, text):
    assert nice_time(datetime(2025, 3, 7, hour, minute), "ar",
                     use_ampm=True) == text


def test_date_time_joins_the_clock_with_no_preposition():
    dt = datetime(2025, 3, 7, 15, 50)
    assert nice_date_time(dt, "ar", use_ampm=True) == (
        "الجمعة، السابع من مارس ألفان وخمسة وعشرون "
        "الساعة الرابعة إلا عشر دقائق بعد الظهر")


def _duration(seconds):
    seconds = int(seconds + 0.5)
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)
    parts = []
    if days:
        parts.append(_count(days, "يوم", "يومان", "أيام", feminine=False))
    if hours:
        parts.append(_count(hours, "ساعة", "ساعتان", "ساعات"))
    if minutes:
        parts.append(_minutes(minutes))
    if secs:
        parts.append(_count(secs, "ثانية", "ثانيتان", "ثوان"))
    return " و".join(parts)


@pytest.mark.parametrize("tag", ["ar", "ar-EG", "arz"])
def test_duration_grid(tag):
    grid = list(range(0, 4000)) + list(range(4000, 10 ** 6 + 1, 997))
    grid += [s + 0.4 for s in range(0, 5000, 97)]
    grid += [s + 0.5 for s in range(0, 5000, 97)]
    for seconds in grid:
        assert nice_duration(seconds, tag) == _duration(seconds), seconds


def test_no_language_module():
    with pytest.raises(ImportError):
        importlib.import_module("ovos_date_parser.dates_ar")


def _period_word(hour):
    return next(word for start, word in
                ((18, "مساءً"), (13, "بعد الظهر"), (12, "ظهراً"),
                 (0, "صباحاً")) if hour >= start)


def test_day_period_suffix_of_all_1440_minutes():
    """Each clock text ends in the period word of its hour, the tanween after
    the alif, at every minute; midnight and noon alone take their own phrase."""
    checked = 0
    for hour in range(24):
        for minute in range(60):
            text = nice_time(datetime(2025, 3, 7, hour, minute), "ar",
                             use_ampm=True)
            if (hour, minute) == (0, 0):
                assert text == "منتصف الليل"
            else:
                assert text.endswith(" " + _period_word(hour)), (hour, minute)
            assert "\u064b\u0627" not in text, (hour, minute)
            checked += 1
    assert checked == 1440
