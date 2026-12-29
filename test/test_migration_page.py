"""docs/migration.md: the examples run, each documented name is there, and each "same" statement holds in both packages."""
import contextlib
import doctest
import importlib
import io
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import chronologia
import ovos_date_parser
import pytest
from chronologia import extract_duration, extract_timespan, extract_timespans
from chronologia.spoken import UnsupportedForm, spoken_date, spoken_duration, spoken_time, spoken_year
from chronologia.written import written_date, written_duration, written_time
from dateutil.tz import gettz

DOCS = Path(__file__).resolve().parent.parent / "docs"
PAGE = (DOCS / "migration.md").read_text(encoding="utf-8")

ANCHOR = datetime(2026, 3, 11, 10, 0)
EVERY_KIND = frozenset(chronologia.Reason)
DATES = [datetime(2024, 3, 12, 14, 30), datetime(2026, 3, 2, 9, 7), datetime(1999, 12, 31, 0, 0),
         datetime(2010, 7, 22, 12, 0), datetime(2026, 5, 5, 16, 45), datetime(2025, 1, 2, 1, 0),
         datetime(2018, 2, 28, 2, 15), datetime(1984, 4, 21, 21, 20), datetime(2030, 6, 30, 23, 59),
         datetime(2017, 8, 11, 6, 0), datetime(2026, 9, 3, 12, 30), datetime(1990, 10, 16, 0, 5)]
LENGTHS = [1, 5, 45, 61, 90, 120, 300, 3600, 3661, 5400, 7325]


def words(text):
    """The words of a text, with no case, no punctuation and no joiners."""
    return re.sub(r"[^\w\s]|_", " ", text.replace("\u200c", " ")).casefold().split()


@pytest.fixture(scope="module")
def page():
    """The names that the examples of the page define, after a run that has no failure."""
    names = {}
    test = doctest.DocTestParser().get_doctest(re.sub(r"^ *```.*\n", "", PAGE, flags=re.M), names, "migration.md", None, 0)
    out = io.StringIO()
    runner = doctest.DocTestRunner()
    with contextlib.redirect_stdout(out):
        runner.run(test, clear_globs=False)
    assert runner.failures == 0, out.getvalue()
    assert runner.tries > 70
    return test.globs


def test_the_examples_give_the_output_they_show(page):
    assert page["moment"]


def test_the_page_names_each_documented_name():
    documented = set()
    for name in ("api.md", "helpers.md"):
        text = (DOCS / name).read_text(encoding="utf-8")
        documented |= set(re.findall(r"`(\w+)(?:\([^`]*\))?`", text))
    documented = {name for name in documented if hasattr(ovos_date_parser, name)}
    assert {"nice_time", "get_week_range", "Season", "DurationSpan", "ERA_PATTERNS_IT"} <= documented
    assert sorted(documented - set(re.findall(r"\w+", PAGE))) == []


@pytest.mark.parametrize("name", ["astrodate", "calendars", "cycles", "eras", "regnal", "roman"])
def test_a_module_holds_the_objects_of_chronologia(name):
    here = importlib.import_module(f"ovos_date_parser.{name}")
    there = importlib.import_module(f"chronologia.{name}")
    assert f"`{name}`" in PAGE
    assert all(getattr(here, each) is getattr(there, each) for each in here.__all__)


DAYS_AND_CLOCKS = {
    "en": ["tomorrow", "yesterday", "next monday", "on the 5th of may", "tomorrow at 5 pm", "at 7", "in two hours",
           "in three days", "christmas", "next week", "march 2027", "this weekend", "at noon", "at midnight", "noon", "midnight",
           "tomorrow at noon", "tomorrow at midnight", "tomorrow at 5 pm for 3 hours"],
    "fr": ["demain", "hier", "lundi prochain", "le 5 mai", "demain à 17 heures", "dans deux heures", "dans trois jours",
           "noël", "la semaine prochaine", "vendredi", "aujourd'hui"],
    "es": ["mañana", "ayer", "el próximo lunes", "el 5 de mayo", "mañana a las 5 de la tarde", "en dos horas",
           "en tres días", "navidad", "la próxima semana", "el viernes", "hoy"],
    "pt": ["amanhã", "ontem", "próxima segunda-feira", "5 de maio", "amanhã às 17 horas", "daqui a duas horas",
           "daqui a três dias", "natal", "na próxima semana", "sexta-feira", "hoje"],
}
PARTS_OF_A_DAY = {
    "en": ["tonight", "this morning", "this afternoon", "this evening", "tomorrow morning", "tomorrow afternoon",
           "yesterday morning", "friday night", "last night", "monday evening"],
    "fr": ["ce matin", "ce soir", "cet après-midi", "demain matin", "demain soir", "demain après-midi",
           "vendredi soir", "hier soir", "lundi matin", "samedi après-midi"],
    "de": ["heute abend", "heute nachmittag", "morgen früh", "morgen abend", "morgen nachmittag", "gestern abend",
           "gestern nachmittag", "am freitag abend", "am montag nachmittag", "am samstag abend"],
    "es": ["esta mañana", "esta tarde", "esta noche", "mañana por la mañana", "mañana por la tarde",
           "mañana por la noche", "ayer por la tarde", "el viernes por la noche", "el lunes por la mañana",
           "el sábado por la tarde"],
}
UNTIL = {
    "en": [("until friday", "friday"), ("until easter", "easter"), ("until tomorrow", "tomorrow"),
           ("until may", "may"), ("until next week", "next week"), ("until 5 pm", "5 pm"),
           ("until tomorrow at 5 pm", "tomorrow at 5 pm"), ("until the 5th of may", "the 5th of may"),
           ("before christmas", "christmas"), ("before friday", "friday"),
           ("until tonight", "tonight"), ("before tomorrow morning", "tomorrow morning")],
    "de": [("bis freitag", "freitag"), ("bis morgen", "morgen"), ("bis 17 uhr", "17 uhr"),
           ("bis zum 5. mai", "5. mai"), ("bis montag", "montag"), ("bis sonntag", "sonntag"),
           ("bis samstag", "samstag"), ("bis dienstag", "dienstag"), ("bis 18 uhr", "18 uhr"), ("bis mai", "mai")],
    "fr": [("jusqu'à vendredi", "vendredi"), ("jusqu'à demain", "demain"), ("jusqu'à 17 heures", "17 heures"),
           ("avant noël", "noël"), ("jusqu'à lundi", "lundi"), ("jusqu'à dimanche", "dimanche"),
           ("jusqu'à samedi", "samedi"), ("jusqu'à mardi", "mardi"), ("jusqu'à 18 heures", "18 heures"),
           ("jusqu'à jeudi", "jeudi")],
}
LISBON = ANCHOR.replace(tzinfo=gettz("Europe/Lisbon"))


def pairs(table):
    return [(lang, phrase) for lang, phrases in table.items() for phrase in phrases]


@pytest.mark.parametrize("lang,phrase", pairs(DAYS_AND_CLOCKS))
def test_a_day_or_a_clock_time_starts_at_the_same_moment(lang, phrase, page):
    found = extract_timespan(phrase, lang, ANCHOR, refuse=EVERY_KIND)
    start = found.span.start_datetime
    assert ovos_date_parser.extract_datetime(phrase, lang, ANCHOR) == [start, found.remainder]
    assert page["moment"](found.span, ANCHOR) == start
    assert ovos_date_parser.extract_datetime(phrase, lang, LISBON)[0] == start.replace(tzinfo=LISBON.tzinfo)


@pytest.mark.parametrize("hour", [10, 23])
@pytest.mark.parametrize("lang,phrase", pairs(PARTS_OF_A_DAY))
def test_a_part_of_a_day_needs_moment(lang, phrase, hour, page):
    anchor = ANCHOR.replace(hour=hour)
    span = extract_timespan(phrase, lang, anchor, refuse=EVERY_KIND).span
    old = ovos_date_parser.extract_datetime(phrase, lang, anchor)[0]
    assert old == page["moment"](span, anchor)
    assert old != span.start_datetime


@pytest.mark.parametrize("lang,phrase", pairs(UNTIL))
def test_until_starts_at_the_anchor(lang, phrase, page):
    text, date = phrase
    assert page["moment"](extract_timespan(text, lang, ANCHOR).span, ANCHOR) == ANCHOR
    old = ovos_date_parser.extract_datetime(text, lang, ANCHOR)[0]
    assert old == page["moment"](extract_timespan(date, lang, ANCHOR).span, ANCHOR)


def test_the_hours_that_the_page_names():
    # noon and midnight are clocks; "tonight" is the middle of 21:00 to 24:00
    # and "tomorrow morning" the middle of 06:00 to 12:00
    for phrase, day, hour, minute in (("tomorrow at noon", 12, 12, 0), ("until tonight", 11, 22, 30),
                                      ("before tomorrow morning", 12, 9, 0)):
        date = re.sub("^(until|before) ", "", phrase)
        expected = datetime(2026, 3, day, hour, minute)
        assert ovos_date_parser.extract_datetime(phrase, "en", ANCHOR)[0] == expected
        assert chronologia.moment(extract_timespan(date, "en", ANCHOR).span, ANCHOR) == expected


@pytest.mark.parametrize("phrase,start,middle", [("tomorrow at 6 pm for 3 hours", (18, 0), (19, 30)),
                                                 ("tomorrow at noon for 6 hours", (12, 0), (15, 0))])
def test_a_clock_with_the_hours_of_a_part_of_a_day(phrase, start, middle):
    assert chronologia.moment(extract_timespan(phrase, "en", ANCHOR).span, ANCHOR) == datetime(2026, 3, 12, *start)
    assert ovos_date_parser.extract_datetime(phrase, "en", ANCHOR)[0] == datetime(2026, 3, 12, *middle)


@pytest.mark.parametrize("lang,phrase", pairs(DAYS_AND_CLOCKS))
def test_no_answer_of_chronologia_has_a_time_zone(lang, phrase):
    assert extract_timespan(phrase, lang, LISBON).span.start_datetime.tzinfo is None
    assert all(m.span.start_datetime.tzinfo is None for m in extract_timespans(phrase, lang, LISBON))
    spans = ovos_date_parser.extract_datetime_spans(phrase, lang, ANCHOR)
    assert spans and all(span.value.tzinfo for span in spans)


DURATIONS = {
    "en": ["5 minutes", "set a timer for 5 minutes", "two hours and 30 minutes", "a week", "half an hour", "an hour",
           "ten seconds", "three days", "90 seconds", "two weeks"],
    "de": ["5 minuten", "zwei stunden und 30 minuten", "eine halbe stunde", "eine stunde", "zehn sekunden",
           "drei tage", "90 sekunden", "zwei wochen", "eine woche", "20 minuten"],
    "fr": ["5 minutes", "deux heures et 30 minutes", "une demi-heure", "une heure", "dix secondes", "trois jours",
           "90 secondes", "deux semaines", "une semaine", "20 minutes"],
}


@pytest.mark.parametrize("lang,phrase", pairs(DURATIONS))
def test_a_length_reads_the_same(lang, phrase):
    found = extract_duration(phrase, lang)
    assert ovos_date_parser.extract_duration(phrase, lang) == (found.duration, found.remainder)


def clock_words(lang, dt, **options):
    return words(spoken_time(lang, dt.hour, dt.minute, **options))


NOON, MIDNIGHT = datetime(2026, 3, 11, 12, 0), datetime(2026, 3, 11, 0, 0)
BOTH = ["bg", "bs", "cs", "en", "et", "fa", "fi", "hr", "hu", "id", "ms", "ru", "sk", "sl", "tr"]


@pytest.mark.parametrize("lang,given,lost", [(lang, [NOON, MIDNIGHT], []) for lang in BOTH]
                         + [(lang, [MIDNIGHT], []) for lang in ("de", "nl", "pl")]
                         + [(lang, [MIDNIGHT], [NOON]) for lang in ("ar", "nb", "nn", "sv")]
                         + [("da", [NOON], [MIDNIGHT])])
def test_period_gives_noon_and_midnight_back(lang, given, lost):
    phrase = {} if lang in ("sk", "hr", "bs", "bg") else {"style": "phrase"}
    for dt in given:
        old = words(ovos_date_parser.nice_time(dt, lang))
        assert old != clock_words(lang, dt, clock="12h", **phrase)
        assert old == clock_words(lang, dt, clock="12h", period=True, **phrase)
    for dt in lost:
        assert words(ovos_date_parser.nice_time(dt, lang)) != clock_words(lang, dt, clock="12h", period=True, **phrase)


def test_the_ukrainian_clock():
    letter = str.maketrans("\u02bc", "'")
    for dt in DATES:
        for ampm in (False, True):
            old = ovos_date_parser.nice_time(dt, "uk", use_ampm=ampm)
            new = spoken_time("uk", dt.hour, dt.minute, clock="12h", style="digits", period=ampm).translate(letter)
            assert (old == new) == ((dt.hour, dt.minute) not in ((0, 0), (12, 0)))
    for minute in range(60):
        with pytest.raises(UnsupportedForm):
            spoken_time("uk", 0, minute, clock="24h")


def digits(text):
    return [int(number) for number in re.findall(r"\d+", text)]


@pytest.mark.parametrize("lang", ["en", "de", "fr", "it", "nl", "es", "pt"])
@pytest.mark.parametrize("dt", DATES)
def test_a_screen_shows_the_same_digits(lang, dt):
    for day, options in ((True, {"clock": "24h"}), (False, {"clock": "12h", "period": False})):
        old = ovos_date_parser.nice_time(dt, lang, speech=False, use_24hour=day)
        assert digits(old) == digits(written_time(lang, dt.hour, dt.minute, **options))
        strings = ovos_date_parser.get_date_strings(dt, lang, date_format="DMY", time_format="full" if day else "half")
        assert digits(strings["time_string"]) == digits(old)
    date = written_date(lang, day=dt.day, month=dt.month, year=dt.year, order="DMY")
    assert digits(strings["date_string"]) == digits(date)
    assert strings["weekday_string"].casefold() == written_date(lang, weekday=dt.weekday(), width="long").casefold()
    assert strings["month_string"].casefold() == written_date(lang, month=dt.month, width="long").casefold()
    assert int(strings["day_string"]) == dt.day and strings["year_string"] == str(dt.year)
    assert int(ovos_date_parser.nice_day(dt, lang, include_month=False)) == dt.day
    long_day = written_date(lang, day=dt.day, month=dt.month, width="long", **({"order": "DMY"} if lang == "en" else {}))
    assert words(ovos_date_parser.nice_day(dt, lang).lstrip("0")) == words(long_day)


def date_words(lang, dt, standalone=True):
    return words(spoken_date(lang, day=dt.day, month=dt.month, year=dt.year, weekday=dt.weekday(), standalone=standalone))


@pytest.mark.parametrize("lang", ["ast", "cs", "de", "en", "es", "fr", "gl", "it", "nl", "oc", "pt", "ro", "tr"])
def test_the_words_of_a_date_are_the_same(lang):
    for dt in DATES:
        assert date_words(lang, dt) == words(ovos_date_parser.nice_date(dt, lang))
        assert words(spoken_date(lang, weekday=dt.weekday())) == words(ovos_date_parser.nice_weekday(dt, lang))
        assert words(spoken_date(lang, month=dt.month)) == words(ovos_date_parser.nice_month(dt, lang))
        assert words(spoken_year(lang, dt.year)) == words(ovos_date_parser.nice_year(dt, lang))
    assert any(date_words("de", dt, standalone=False) != date_words("de", dt) for dt in DATES)


def test_an_english_year_after_2000_gets_an_and():
    for year in range(2001, 2010):
        new = words(spoken_year("en", year))
        assert new[2] == "and" and new[:2] + new[3:] == words(ovos_date_parser.nice_year(datetime(year, 1, 1), "en"))


@pytest.mark.parametrize("lang", ["bg", "bs", "et", "fi", "hr", "kab"])
def test_a_year_in_digits_becomes_words(lang):
    for dt in DATES:
        assert digits(ovos_date_parser.nice_date(dt, lang)) == [dt.year]
        assert not digits(" ".join(date_words(lang, dt)))


@pytest.mark.parametrize("lang", ["en", "de", "es", "fr", "it"])
def test_the_words_of_a_length_are_the_same(lang):
    for seconds in LENGTHS:
        assert words(spoken_duration(lang, seconds)) == words(ovos_date_parser.nice_duration(seconds, lang))
        assert written_duration(lang, seconds) == ovos_date_parser.nice_duration(seconds, lang, speech=False)
    assert ovos_date_parser.nice_duration(0, lang) == ""
    assert spoken_duration(lang, timedelta(hours=-3)) == spoken_duration(lang, timedelta(hours=3))


def test_the_forms_that_the_page_calls_missing():
    for lang in ("an", "oc"):
        with pytest.raises(UnsupportedForm):
            written_date(lang, day=12, month=3, width="long")
    for lang in ("an", "kab", "ms"):
        with pytest.raises(UnsupportedForm):
            spoken_year(lang, 44, era="bc")
    with pytest.raises(ValueError):
        spoken_year("da", 44, era="ad")
    assert ovos_date_parser.nice_year(datetime(44, 1, 1), "da", ad=True).endswith("e.kr.")
    assert ovos_date_parser.nice_relative_time(ANCHOR - timedelta(hours=3), ANCHOR, "en") == "now"
    with pytest.raises(KeyError):
        ovos_date_parser.nice_relative_time(ANCHOR - timedelta(hours=3), ANCHOR, "de")


def test_the_import_warns_with_the_address_of_the_page():
    probe = subprocess.run([sys.executable, "-W", "always::DeprecationWarning", "-c", "import ovos_date_parser"],
                           capture_output=True, text=True, check=True)
    lines = [line for line in probe.stderr.splitlines() if "ovos-date-parser is deprecated" in line]
    assert len(lines) == 1
    assert lines[0].startswith("<string>:1: DeprecationWarning")
    assert lines[0].endswith("ovos-date-parser/blob/dev/docs/migration.md")
