"""Spanish times with a day period, names, day labels and BC years against
hand-typed expectations.

The oracle in this file shares no code with chronologia or ovos-number-parser.
The rules:

* The bands come from Unicode CLDR es dayPeriods (supplemental): morning1
  "madrugada" 00:00 to 06:00, morning2 "mañana" 06:00 to 12:00, evening1
  "tarde" 12:00 to 20:00, night1 "noche" 20:00 to 24:00. A phrase that names
  the next hour ("las ocho menos diez") takes the period of that hour.
* 00:00 reads "las doce de la madrugada", as the legacy writer: CLDR es
  morning1 from 00:00 and DPD "hora" 2.1 "desde la medianoche".
* The spoken hour 12 keeps "de la mañana": DPD "hora" 2.1, "No es correcta la
  expresión doce de la tarde, usada en lugar de doce de la mañana, del día o
  del mediodía"; DPD "mediodía", "doce de la mañana". No source rules
  "del mediodía" for 12:01 to 12:59.
* es-MX says "veinte para las ocho": DPD "hora" 2.1.1, "veinte para las tres,
  cinco para las cuatro" in much of America. The other tags say "menos".
* Day and month: Unicode CLDR es, MMMMd "d 'de' MMMM", with the day unpadded;
  names in lowercase: DPD "fecha" 2.a.
"""
from datetime import datetime, timedelta

import pytest

from ovos_date_parser import (nice_date, nice_date_time, nice_day, nice_month,
                              nice_time, nice_weekday, nice_year)

UNITS = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete",
         "ocho", "nueve", "diez", "once", "doce", "trece", "catorce",
         "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve",
         "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro",
         "veinticinco", "veintiséis", "veintisiete", "veintiocho",
         "veintinueve"]
TENS = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta",
        7: "setenta", 8: "ochenta", 9: "noventa"}
HUNDREDS = {2: "doscientos", 3: "trescientos", 4: "cuatrocientos",
            5: "quinientos", 6: "seiscientos", 7: "setecientos",
            8: "ochocientos", 9: "novecientos"}
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
          "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado",
            "domingo"]


def below_100(n):
    if n < 30:
        return UNITS[n]
    tens, unit = divmod(n, 10)
    return TENS[tens] + (" y " + UNITS[unit] if unit else "")


def below_1000(n):
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return below_100(rest)
    head = ("cien" if rest == 0 else "ciento") if hundreds == 1 \
        else HUNDREDS[hundreds]
    return head + (" " + below_100(rest) if rest else "")


def cardinal(n):
    thousands, rest = divmod(n, 1000)
    head = "" if not thousands else "mil" if thousands == 1 \
        else below_100(thousands).replace("uno", "un") + " mil"
    return " ".join(part for part in (head, below_1000(rest) if rest else "")
                    if part)


def hour_words(hour):
    """The article and the hour on the 12-hour clock."""
    h12 = hour % 12 or 12
    return ("la " if h12 == 1 else "las ") + ("una" if h12 == 1
                                              else UNITS[h12])


def period(spoken_hour, minute, names_next_hour):
    if spoken_hour == 0 and names_next_hour:
        return "de la noche"
    if spoken_hour < 6:
        return "de la madrugada"
    if spoken_hour < 13:
        return "de la mañana"
    if spoken_hour < 20:
        return "de la tarde"
    return "de la noche"


def clock_with_period(hour, minute, para):
    names_next = minute in (35, 40, 45, 50, 55)
    spoken = (hour + 1) % 24 if names_next else hour
    if minute == 0:
        words = hour_words(hour)
    elif minute == 15:
        words = hour_words(hour) + " y cuarto"
    elif minute == 30:
        words = hour_words(hour) + " y media"
    elif not names_next:
        words = hour_words(hour) + " y " + below_100(minute)
    elif para:
        left = "un cuarto" if minute == 45 else below_100(60 - minute)
        words = left + " para " + hour_words(spoken)
    else:
        left = "cuarto" if minute == 45 else below_100(60 - minute)
        words = hour_words(spoken) + " menos " + left
    return words + " " + period(spoken, minute, names_next)


@pytest.mark.parametrize("lang,para", [
    ("es", False), ("es-ES", False), ("es-AR", False), ("es-MX", True)])
def test_every_minute_with_a_day_period(lang, para):
    wrong = {}
    for hour in range(24):
        for minute in range(60):
            got = nice_time(datetime(2025, 3, 4, hour, minute), lang,
                            use_ampm=True)
            want = clock_with_period(hour, minute, para)
            if got != want:
                wrong[f"{hour:02}:{minute:02}"] = (got, want)
    assert wrong == {}


@pytest.mark.parametrize("hour,minute,text", [
    (0, 0, "las doce de la madrugada"),
    (0, 1, "las doce y uno de la madrugada"),
    (11, 40, "las doce menos veinte de la mañana"),
    (12, 0, "las doce de la mañana"),
    (12, 30, "las doce y media de la mañana"),
    (19, 40, "las ocho menos veinte de la noche"),
    (20, 10, "las ocho y diez de la noche"),
    (23, 45, "las doce menos cuarto de la noche"),
])
def test_day_period_words(hour, minute, text):
    assert nice_time(datetime(2024, 1, 1, hour, minute), "es-ES",
                     use_ampm=True) == text


def test_regional_para_with_a_period():
    assert nice_time(datetime(2024, 1, 1, 11, 50), "es-MX",
                     use_ampm=True) == "diez para las doce de la mañana"


def test_date_time_with_a_period():
    assert nice_date_time(datetime(2024, 3, 7, 0, 0), "es-ES",
                          datetime(2024, 3, 1), use_ampm=True) == \
        "jueves, siete a las doce de la madrugada"


@pytest.mark.parametrize("lang", ["es", "es-ES", "es-MX", "es-AR", "es-CO"])
def test_names_are_lowercase(lang):
    start = datetime(2025, 3, 3)
    assert [nice_weekday(start + timedelta(days=i), lang)
            for i in range(7)] == WEEKDAYS
    assert [nice_month(datetime(2025, m, 5), lang)
            for m in range(1, 13)] == MONTHS


@pytest.mark.parametrize("lang", ["es", "es-ES", "es-MX", "es-AR", "es-CO"])
def test_day_label(lang):
    for month in range(1, 13):
        for day in (1, 9, 10, 28):
            dt = datetime(2025, month, day)
            assert nice_day(dt, lang) == f"{day} de {MONTHS[month - 1]}"
            assert nice_day(dt, lang, "MDY") == f"{MONTHS[month - 1]} {day}"
            assert nice_day(dt, lang, include_month=False) == f"{day:02}"


@pytest.mark.parametrize("lang", ["es", "es-ES", "es-MX", "es-CO"])
def test_relative_days(lang):
    now = datetime(2025, 3, 10, 12)
    assert [nice_date(now + timedelta(days=i), lang, now)
            for i in (-1, 0, 1)] == ["ayer", "hoy", "mañana"]
    assert nice_date(now + timedelta(days=2), lang, now) == "miércoles, doce"


@pytest.mark.parametrize("lang,one", [("es-ES", "uno"), ("es-MX", "primero")])
def test_every_date_of_2025(lang, one):
    wrong = {}
    day = datetime(2025, 1, 1)
    while day.year == 2025:
        number = one if day.day == 1 else cardinal(day.day)
        want = (f"{WEEKDAYS[day.weekday()]}, {number} de "
                f"{MONTHS[day.month - 1]} de dos mil veinticinco")
        if nice_date(day, lang) != want:
            wrong[day.date().isoformat()] = (nice_date(day, lang), want)
        day += timedelta(days=1)
    assert wrong == {}


def test_every_year_to_3000():
    wrong = {y: nice_year(datetime(y, 1, 1), "es")
             for y in range(1, 3001)
             if nice_year(datetime(y, 1, 1), "es") != cardinal(y)}
    assert wrong == {}


@pytest.mark.parametrize("year,text", [
    (44, "cuarenta y cuatro a.C."), (1, "uno a.C."),
    (2100, "dos mil cien a.C."), (9999, "nueve mil novecientos noventa y nueve a.C.")])
def test_bc_year(year, text):
    assert nice_year(datetime(year, 1, 1), "es-ES", bc=True) == text


def test_display_time_is_digits():
    assert nice_time(datetime(2024, 1, 1, 15, 5), "es", speech=False,
                     use_ampm=True) == "3:05 PM"
