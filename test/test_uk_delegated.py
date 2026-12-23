"""The Ukrainian clock and duration, against a hand-written oracle.

The oracle shares no code with chronologia or ovos-number-parser. The cited
rules: Batiuk, "Уживання числівників для позначення часу і дат" (zno.if.ua,
citing СУМ-20 and Правопис): "Годину доби називаємо порядковим числівником
жіночого роду", "Офіційний — як на електронному табло: годину називаємо
порядковим числівником, хвилини — кількісним (сьома сорок п'ять)", "7:05
офіційно: сьома година п'ять хвилин", "7:00 офіційно так само: сьома година",
"19:30 дев'ятнадцята тридцять", "двадцять одна хвилина", "Частину доби
додаємо іменником у родовому відмінку", "без чверті сім — помилка". The day
period bounds are CLDR uk dayPeriods (night 0 to 4, morning 4 to 12, afternoon
12 to 18, evening 18 to 24). The plural of the nouns is CLDR 44 plurals uk and
the CLDR uk unit patterns: "{0} дні" for 2 to 4 days.

The hour 0 on the 24-hour clock has no reading on the page, so the legacy
digits stay ("нуль нуль двадцять один"); "опівночі" and "опівдні" stay for the
whole hours 0 and 12 of the 12-hour clock.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import nice_date_time, nice_duration, nice_relative_time, nice_time

_UNITS = ["нуль", "один", "два", "три", "чотири", "п'ять", "шість", "сім",
          "вісім", "дев'ять", "десять", "одинадцять", "дванадцять",
          "тринадцять", "чотирнадцять", "п'ятнадцять", "шістнадцять",
          "сімнадцять", "вісімнадцять", "дев'ятнадцять"]
_TENS = ["", "", "двадцять", "тридцять", "сорок", "п'ятдесят"]
_FEMININE = {"один": "одна", "два": "дві"}
_HOURS = ["", "перша", "друга", "третя", "четверта", "п'ята", "шоста",
          "сьома", "восьма", "дев'ята", "десята", "одинадцята", "дванадцята",
          "тринадцята", "чотирнадцята", "п'ятнадцята", "шістнадцята",
          "сімнадцята", "вісімнадцята", "дев'ятнадцята", "двадцята",
          "двадцять перша", "двадцять друга", "двадцять третя"]


def _cardinal(n, feminine=False):
    words = _UNITS[n] if n < 20 else (
        _TENS[n // 10] + (" " + _UNITS[n % 10] if n % 10 else ""))
    if feminine:
        words = " ".join(_FEMININE.get(w, w) for w in words.split())
    return words


def _form(n, one, few, many):
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def _period(h):
    return "ночі" if h < 4 else "ранку" if h < 12 else "дня" if h < 18 else "вечора"


def clock(h, m, mode):
    if mode == "24h" and h == 0:
        if not m:
            return "нуль нуль рівно"
        return "нуль нуль " + ("нуль " if m < 10 else "") + _cardinal(m)
    if mode != "24h" and not m and h in (0, 12):
        return "опівночі" if h == 0 else "опівдні"
    hour = _HOURS[h if mode == "24h" else h % 12 or 12]
    if not m:
        text = hour + " година"
    elif m < 10:
        text = (hour + " година " + _cardinal(m, True) + " "
                + _form(m, "хвилина", "хвилини", "хвилин"))
    else:
        text = hour + " " + _cardinal(m, True)
    return text + " " + _period(h) if mode == "ampm" else text


@pytest.mark.parametrize("lang", ["uk", "uk-UA", "UK", "uk_ua"])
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
    ((7, 15), "сьома п'ятнадцять"), ((7, 30), "сьома тридцять"),
    ((7, 45), "сьома сорок п'ять"), ((7, 55), "сьома п'ятдесят п'ять"),
    ((7, 0), "сьома година"), ((7, 5), "сьома година п'ять хвилин"),
    ((1, 0), "перша година"), ((7, 21), "сьома двадцять одна"),
    ((0, 0), "опівночі"), ((12, 0), "опівдні")])
def test_source_examples_12h(hm, text):
    assert nice_time(datetime(2024, 3, 1, *hm), "uk") == text


@pytest.mark.parametrize("hm, text", [
    ((19, 30), "дев'ятнадцята тридцять"),
    ((17, 30), "сімнадцята тридцять"),
    ((21, 40), "двадцять перша сорок"),
    ((13, 0), "тринадцята година"),
    ((7, 5), "сьома година п'ять хвилин")])
def test_source_examples_24h(hm, text):
    assert nice_time(datetime(2024, 3, 1, *hm), "uk", use_24hour=True) == text


@pytest.mark.parametrize("hm, text", [
    ((3, 0), "третя година ночі"), ((7, 30), "сьома тридцять ранку"),
    ((14, 0), "друга година дня"), ((21, 0), "дев'ята година вечора"),
    ((3, 15), "третя п'ятнадцять ночі"), ((12, 0), "опівдні")])
def test_day_period(hm, text):
    assert nice_time(datetime(2024, 3, 1, *hm), "uk", use_ampm=True) == text


def test_the_apostrophe_is_ascii():
    text = nice_time(datetime(2024, 3, 1, 5, 5), "uk")
    assert text == "п'ята година п'ять хвилин"
    assert "ʼ" not in text


@pytest.mark.parametrize("h24, ampm, text", [
    (False, False, "9:05"), (False, True, "9:05 ранку"),
    (True, False, "09:05"), (True, True, "09:05")])
def test_display(h24, ampm, text):
    assert nice_time(datetime(2024, 3, 1, 9, 5), "uk", speech=False,
                     use_24hour=h24, use_ampm=ampm) == text


def test_date_time_uses_the_clock():
    assert nice_date_time(datetime(2024, 3, 9, 17, 5), "uk") == (
        "субота, дев'яте березня, дві тисячі двадцять чотири, "
        "п'ята година п'ять хвилин")


def _duration(seconds):
    days, rest = divmod(int(seconds), 86400)
    parts = []
    for count, forms, feminine in (
            (days, ("день", "дні", "днів"), False),
            (rest // 3600, ("година", "години", "годин"), True),
            (rest // 60 % 60, ("хвилина", "хвилини", "хвилин"), True),
            (rest % 60, ("секунда", "секунди", "секунд"), True)):
        if count:
            parts.append(_cardinal(count, feminine) + " " + _form(count, *forms))
    return " ".join(parts)


@pytest.mark.parametrize("seconds", [
    1, 2, 4, 5, 11, 12, 14, 20, 21, 22, 24, 25, 59, 60, 61, 62, 121, 1260,
    1320, 3600, 7200, 18000, 75600, 79200, 86400, 172800, 259200, 345600,
    432000, 1814400, 1900800, 0.4, 1.9, 59.9, 3599.9,
    timedelta(seconds=82, microseconds=7)])
def test_duration(seconds):
    total = seconds.total_seconds() if isinstance(seconds, timedelta) else seconds
    assert nice_duration(seconds, "uk") == _duration(total)


@pytest.mark.parametrize("seconds, text", [
    (1, "одна секунда"), (2, "дві секунди"), (5, "п'ять секунд"),
    (61, "одна хвилина одна секунда"), (3600, "одна година"),
    (7200, "дві години"), (172800, "два дні"), (259200, "три дні"),
    (432000, "п'ять днів"), (1900800, "двадцять два дні")])
def test_duration_source_forms(seconds, text):
    assert nice_duration(seconds, "uk") == text


def test_duration_display():
    assert nice_duration(5000, "uk", speech=False) == "1:23:20"
    assert nice_duration(500000, "uk", speech=False) == "5d 18:53:20"


@pytest.mark.parametrize("delta, expected", [
    (timedelta(seconds=2), "дві секунди"),
    (timedelta(minutes=21), "двадцять одна хвилина"),
    (timedelta(hours=2), "дві години"),
    (timedelta(minutes=12), "дванадцять хвилин"),
    (timedelta(days=2), "два дні"),
])
def test_relative_time_agreement(delta, expected):
    now = datetime(2026, 12, 16, 10)
    assert nice_relative_time(now + delta, now, "uk") == expected
