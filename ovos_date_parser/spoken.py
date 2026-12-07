"""The spoken form of a date, a clock time or a year.

Each function takes the full language tag and only the fields that a text
writes. None of them reads the clock, a time zone or the current date. The
output is words only: no digit, no punctuation, single spaces.

A language, field, style or case with no reading raises UnsupportedForm. A
value that is out of range, or a date that does not exist, raises ValueError.
"""
import calendar
from datetime import datetime
from typing import Optional

from chronologia import spoken as _chronologia_spoken

from ovos_date_parser._delegate import chronologia_tag, delegated_writer
from ovos_date_parser.common import primary_language


class UnsupportedForm(NotImplementedError):
    """This language has no reading for this form, field, style or case."""

    def __init__(self, lang: str, form: str, detail: str):
        super().__init__(f"{lang}: no {form} reading for {detail}")
        self.lang = lang
        self.form = form
        self.detail = detail


def _time_pt(lang, hour, minute, second, clock, style, period):
    """The pt reading of a clock time, or None for a form with no reading."""
    if style == "phrase":
        if clock != "12h" or second is not None:
            return None
        return delegated_writer("time", lang, datetime(2000, 1, 1, hour, minute),
                                use_ampm=period)
    try:
        return _chronologia_spoken.spoken_time(
            chronologia_tag("time_clock", lang), hour, minute, second,
            clock=clock, style=style, period=period)
    except _chronologia_spoken.UnsupportedForm:
        return None


#: The Italian 12-hour phrase with a day period names the period of the
#: moment, also before the next hour ("sei meno un quarto di notte" at
#: 05:45); chronologia names the period of the next hour. No source rules
#: either way, so the legacy text stays: by hour, (chronologia, legacy).
_IT_NEXT_HOUR_PERIOD = {5: ("di mattina", "di notte"),
                        17: ("di sera", "del pomeriggio")}


def _time_it(lang, hour, minute, second, clock, style, period):
    """The it reading of a clock time, or None for a form with no reading.
    Without a day period the 12-hour phrase names the hours 0 and 12
    "dodici" (Crusca 2968, "alle dodici precise"), the legacy text;
    chronologia says "mezzanotte" and "mezzogiorno"."""
    try:
        text = _chronologia_spoken.spoken_time(
            chronologia_tag("time_clock", lang), hour, minute, second,
            clock=clock, style=style, period=period)
    except _chronologia_spoken.UnsupportedForm:
        return None
    if style != "phrase":
        return text
    if not period:
        for word in ("mezzanotte", "mezzogiorno"):
            if text.startswith(word):
                return "dodici" + text.removeprefix(word)
        return text
    new, old = _IT_NEXT_HOUR_PERIOD.get(hour, ("", ""))
    if minute == 45 and new and text.endswith(new):
        return text.removesuffix(new) + old
    return text


def _time_nl(lang, hour, minute, second, clock, style, period):
    """The nl reading of a clock time, or None for a form with no reading.
    No source gives the nouns "uur" and "minuut" for a clock time, and
    chronologia answers the units style at 00:00 with a period."""
    if style == "units":
        return None
    try:
        return _chronologia_spoken.spoken_time(
            chronologia_tag("time_phrase", lang), hour, minute, second,
            clock=clock, style=style, period=period)
    except _chronologia_spoken.UnsupportedForm:
        return None


def _year_nl(tag, year):
    """A year as a cardinal. Taaladvies, "Uitspraak 2020": the years 1110 to
    1999 "worden vrijwel altijd uitgesproken als een honderdtal", so the
    hundreds word stays: "negentienhonderdveertien"."""
    if 1110 <= year <= 1999 and year % 100 >= 10:
        return (_chronologia_spoken.spoken_year(tag, year // 100) + "honderd"
                + _chronologia_spoken.spoken_year(tag, year % 100))
    return _chronologia_spoken.spoken_year(tag, year)


def _date_nl(lang, day, month, year, weekday):
    words = []
    if (day, month, weekday) != (None, None, None):
        words.append(_chronologia_spoken.spoken_date(
            chronologia_tag("date", lang), day=day, month=month,
            weekday=weekday))
    if year is not None:
        words.append(_year_nl(chronologia_tag("year", lang), year))
    return " ".join(words)


def _refuse_unmarked(lang: str, form: str, case: Optional[str] = None,
                     declension: Optional[str] = None):
    """Italian and Dutch mark no case and no declension."""
    if case is not None:
        raise UnsupportedForm(lang, form, f"case {case!r}")
    if declension is not None:
        raise UnsupportedForm(lang, form, f"declension {declension!r}")


def _check_year(year: int):
    if not 1 <= year <= 9999:
        raise ValueError(f"year {year} is outside 1 to 9999")


def _check_date(day: Optional[int], month: Optional[int],
                year: Optional[int], weekday: Optional[int]):
    if day is None and month is None and year is None:
        raise ValueError("a date needs a day, a month or a year")
    if year is not None:
        _check_year(year)
    if month is not None and not 1 <= month <= 12:
        raise ValueError(f"month {month} is outside 1 to 12")
    if day is not None:
        if month is None and year is not None:
            raise ValueError("a day and a year need a month")
        # with no year, 29 February exists
        last = calendar.monthrange(year or 2000, month)[1] if month else 31
        if not 1 <= day <= last:
            raise ValueError(f"day {day} does not exist in month {month}")
    if weekday is not None:
        if day is None:
            raise ValueError("a weekday needs a day")
        if not 0 <= weekday <= 6:
            raise ValueError(f"weekday {weekday} is outside 0 to 6")
        if None not in (day, month, year) \
                and calendar.weekday(year, month, day) != weekday:
            raise ValueError("the weekday does not match the date")


def spoken_date(lang: str, *, day: Optional[int] = None,
                month: Optional[int] = None, year: Optional[int] = None,
                weekday: Optional[int] = None, case: Optional[str] = None,
                declension: Optional[str] = None) -> str:
    """The spoken form of a full or partial date.

    Args:
        lang: a BCP-47 tag; the region selects its own reading.
        day, month, year: the fields the text writes. A day alone gives the
            day reading ("primeiro"), a month alone the month name.
        weekday: 0 = Monday, as ``datetime.weekday()``; spoken only if given.
        case: a case the language marks, for the head field (the day, or the
            month when there is no day).
        declension: "strong", "weak" or "mixed", for a language whose ordinal
            ending depends on the word before it.
    """
    _check_date(day, month, year, weekday)
    if primary_language(lang) == "pt":
        if case is not None:
            raise UnsupportedForm(lang, "date", f"case {case!r}")
        if declension is not None:
            raise UnsupportedForm(lang, "date", f"declension {declension!r}")
        return _chronologia_spoken.spoken_date(
            chronologia_tag("date", lang), day=day, month=month, year=year,
            weekday=weekday)
    if primary_language(lang) == "it":
        _refuse_unmarked(lang, "date", case=case, declension=declension)
        return _chronologia_spoken.spoken_date(
            chronologia_tag("date", lang), day=day, month=month, year=year,
            weekday=weekday)
    if primary_language(lang) == "nl":
        _refuse_unmarked(lang, "date", case=case, declension=declension)
        return _date_nl(lang, day, month, year, weekday)
    raise UnsupportedForm(lang, "date", "this language")


def spoken_time(lang: str, hour: int, minute: int = 0,
                second: Optional[int] = None, *, clock: str = "24h",
                style: str = "digits", period: bool = False,
                case: Optional[str] = None) -> str:
    """The spoken form of a clock time.

    Args:
        lang: a BCP-47 tag; the region selects its own reading.
        hour, minute, second: the clock; the second is spoken only if given.
        clock: "24h" or "12h".
        style: "digits" (the clock as numbers), "units" (with the words for
            hour, minute and second) or "phrase" (the conversational reading).
        period: in a 12-hour reading, say the part of the day.
        case: a case the language marks.
    """
    if not 0 <= hour <= 23 or not 0 <= minute <= 59 \
            or (second is not None and not 0 <= second <= 59):
        shown = f"{hour}:{minute:02}" + ("" if second is None else f":{second:02}")
        raise ValueError(f"{shown} is not a clock time")
    if clock not in ("24h", "12h"):
        raise ValueError(f"unknown clock {clock!r}")
    if style not in ("digits", "units", "phrase"):
        raise ValueError(f"unknown style {style!r}")
    if period and clock != "12h":
        raise ValueError("a day period needs the 12h clock")
    if primary_language(lang) == "pt":
        if case is not None:
            raise UnsupportedForm(lang, "time", f"case {case!r}")
        reading = _time_pt(lang, hour, minute, second, clock, style, period)
        if reading is None:
            detail = f"the {style} style on the {clock} clock"
            raise UnsupportedForm(lang, "time", detail if second is None
                                  else detail + " with seconds")
        return reading
    if primary_language(lang) == "it":
        _refuse_unmarked(lang, "time", case=case)
        reading = _time_it(lang, hour, minute, second, clock, style, period)
        if reading is None:
            detail = f"the {style} style on the {clock} clock"
            raise UnsupportedForm(lang, "time", detail if second is None
                                  else detail + " with seconds")
        return reading
    if primary_language(lang) == "nl":
        _refuse_unmarked(lang, "time", case=case)
        reading = _time_nl(lang, hour, minute, second, clock, style, period)
        if reading is None:
            detail = f"the {style} style on the {clock} clock"
            raise UnsupportedForm(lang, "time", detail if second is None
                                  else detail + " with seconds")
        return reading
    raise UnsupportedForm(lang, "time", "this language")


def spoken_year(lang: str, year: int, *, ordinal: bool = False,
                case: Optional[str] = None,
                declension: Optional[str] = None) -> str:
    """The spoken form of a year (1 to 9999), as a cardinal or an ordinal."""
    _check_year(year)
    if primary_language(lang) == "pt":
        if ordinal:
            raise UnsupportedForm(lang, "year", "an ordinal year")
        if case is not None:
            raise UnsupportedForm(lang, "year", f"case {case!r}")
        if declension is not None:
            raise UnsupportedForm(lang, "year", f"declension {declension!r}")
        return _chronologia_spoken.spoken_year(chronologia_tag("year", lang),
                                               year)
    if primary_language(lang) == "it":
        if ordinal:
            raise UnsupportedForm(lang, "year", "an ordinal year")
        _refuse_unmarked(lang, "year", case=case, declension=declension)
        return _chronologia_spoken.spoken_year(chronologia_tag("year", lang),
                                               year)
    if primary_language(lang) == "nl":
        if ordinal:
            raise UnsupportedForm(lang, "year", "an ordinal year")
        _refuse_unmarked(lang, "year", case=case, declension=declension)
        return _year_nl(chronologia_tag("year", lang), year)
    raise UnsupportedForm(lang, "year", "this language")
