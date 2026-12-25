"""The Russian clock and duration, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The cited
rules of the 12-hour clock: Gramota.ru вопрос № 243028, "Время можно
передать словами половина девятого утра / вечера"; вопрос № 246508, "Без
четверти пять."; ruslanguage.ru "How to tell the time in Russian": "Сейчас
четверть десятого", "Сейчас пять минут второго", "Сейчас без четверти
час", "Сейчас без двадцати пяти минут пять", "минута (for 1 and 21), минуты (for 2, 3, 4, 22, 23, 24) or
минут for the other numbers"; masterrussian.com "How To Tell Time In
Russian": "без пяти минут два (1:55)", "одной, двадцати одной [...] минуты",
"say the word час for 1 hour".

The other shapes keep the legacy text, because no source rules them: the
whole hours, the 24-hour clock, the day period bounds and the duration forms.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import nice_date_time, nice_duration, nice_time

_UNITS = ["ноль", "один", "два", "три", "четыре", "пять", "шесть", "семь",
          "восемь", "девять", "десять", "одиннадцать", "двенадцать",
          "тринадцать", "четырнадцать", "пятнадцать", "шестнадцать",
          "семнадцать", "восемнадцать", "девятнадцать"]
_TENS = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят"]
_FEMININE = {"один": "одна", "два": "две"}
_GENITIVE = ["", "одной", "двух", "трёх", "четырёх", "пяти", "шести", "семи",
             "восьми", "девяти", "десяти", "одиннадцати", "двенадцати",
             "тринадцати", "четырнадцати", "пятнадцати", "шестнадцати",
             "семнадцати", "восемнадцати", "девятнадцати", "двадцати"]
_HOUR_GENITIVE = ["", "первого", "второго", "третьего", "четвёртого",
                  "пятого", "шестого", "седьмого", "восьмого", "девятого",
                  "десятого", "одиннадцатого", "двенадцатого"]


def _cardinal(n, feminine=False):
    words = [_UNITS[n]] if n < 20 else [_TENS[n // 10]] + (
        [_UNITS[n % 10]] if n % 10 else [])
    if feminine:
        words[-1] = _FEMININE.get(words[-1], words[-1])
    return " ".join(words)


def _form(n, one, few, many):
    if n % 100 // 10 == 1:
        return many
    return one if n % 10 == 1 else few if 2 <= n % 10 <= 4 else many


def _period(h):
    return "ночи" if h < 4 else "утра" if h < 12 else "дня" if h < 18 else "вечера"


def clock(h, m, mode):
    if mode == "24h":
        hour = ("ноль " if h < 10 else "") + _cardinal(h)
        if not m:
            return hour + " ровно"
        return hour + (" ноль " if m < 10 else " ") + _cardinal(m)
    if (h, m) == (0, 0):
        return "полночь"
    if (h, m) == (12, 0):
        return "полдень"
    twelve = h % 12 or 12
    nxt = twelve % 12 + 1
    hour = "час" if nxt == 1 else _cardinal(nxt)
    period = " " + _period(h) if mode == "ampm" else ""
    if not m:
        if twelve == 1:
            return "час" + period
        if mode == "ampm":
            return _cardinal(twelve) + period
        return _cardinal(twelve) + " " + _form(twelve, "час", "часа", "часов")
    if m == 15:
        text = "четверть " + _HOUR_GENITIVE[nxt]
    elif m == 30:
        text = "половина " + _HOUR_GENITIVE[nxt]
    elif m < 30:
        text = (_cardinal(m, True) + " " + _form(m, "минута", "минуты", "минут")
                + " " + _HOUR_GENITIVE[nxt])
    elif m == 45:
        text = "без четверти " + hour
    else:
        left = 60 - m
        count = _GENITIVE[left] if left <= 20 else "двадцати " + _GENITIVE[left - 20]
        noun = "минуты" if left % 10 == 1 and left != 11 else "минут"
        text = f"без {count} {noun} {hour}"
    return text + period


@pytest.mark.parametrize("lang", ["ru", "ru-RU"])
@pytest.mark.parametrize("mode", ["12h", "ampm", "24h"])
def test_every_minute(lang, mode):
    wrong = []
    for h in range(24):
        for m in range(60):
            got = nice_time(datetime(2024, 3, 1, h, m), lang,
                            use_24hour=mode == "24h", use_ampm=mode == "ampm")
            if got != clock(h, m, mode):
                wrong.append((h, m, got, clock(h, m, mode)))
    assert not wrong, wrong[:5]


@pytest.mark.parametrize("hm, text", [
    ((1, 15), "четверть второго"), ((9, 30), "половина десятого"),
    ((1, 5), "пять минут второго"), ((10, 20), "двадцать минут одиннадцатого"),
    ((4, 35), "без двадцати пяти минут пять"),
    ((1, 55), "без пяти минут два"), ((9, 45), "без четверти десять"),
    ((12, 45), "без четверти час"), ((12, 59), "без одной минуты час"),
    ((0, 39), "без двадцати одной минуты час")])
def test_source_examples(hm, text):
    assert nice_time(datetime(2024, 3, 1, *hm), "ru") == text


def _duration(seconds):
    days, rest = divmod(int(seconds), 86400)
    parts = []
    for count, forms, feminine in (
            (days, ("день", "дня", "дней"), False),
            (rest // 3600, ("час", "часа", "часов"), False),
            (rest // 60 % 60, ("минута", "минуты", "минут"), True),
            (rest % 60, ("секунда", "секунды", "секунд"), True)):
        if count:
            parts.append(_cardinal(count, feminine) + " " + _form(count, *forms))
    return " ".join(parts)


@pytest.mark.parametrize("seconds", [
    1, 2, 4, 5, 11, 12, 14, 20, 21, 22, 24, 25, 59, 60, 61, 62, 121, 1260,
    1320, 3600, 7200, 18000, 75600, 79200, 86400, 172800, 1814400,
    1900800, 0.4, 1.9, 59.9, 3599.9, timedelta(seconds=82, microseconds=7)])
def test_duration(seconds):
    total = seconds.total_seconds() if isinstance(seconds, timedelta) else seconds
    assert nice_duration(seconds, "ru") == _duration(total)


@pytest.mark.parametrize("hm, ampm, text", [
    ((9, 21), False, "девять двадцать один"),
    ((6, 30), True, "шесть с половиной утра"),
    ((9, 33), False, "девять тридцать три"),
    ((9, 0), False, "девять часов"),
    ((13, 0), True, "час дня")])
def test_date_time_keeps_the_legacy_time(hm, ampm, text):
    # "в" asks for a case that the phrases do not take: "в половине седьмого"
    got = nice_date_time(datetime(2024, 3, 1, *hm), "ru",
                         now=datetime(2024, 3, 1), use_ampm=ampm)
    assert got.endswith(" в " + text)
