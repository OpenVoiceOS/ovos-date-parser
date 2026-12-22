"""Swedish clock times come from chronologia. The oracle below is written from
the cited rules, not from the code under test.

Språktidningen, Språkrådet, "Halv tio i stället för halv över nio"
(2023-09-12): "fem i halv", "fem över halv", "tjugo i tio". Wiktionary "kvart över".
The 12-hour clock names the 5-minute grid with the phrase ("fem över", "tio
över", "tjugo över", "tio i", "fem i" besides the quarter and half forms;
de.wikibooks "Schwedisch: Uhrzeit" oldid 721858) and counts the other minutes
("21 minuter över", "9 minuter i halv": Språktidningen). No saved source rules
the minutes 1, 21, 31 to 34, 36 to 39 and 59, nor 00:00 and 12:00 ("middag" is
the meal: Wiktionary sv); they keep the text and day period of the writer
before chronologia. CLDR 49 sv dayPeriodRuleSet: night1 00:00
to 05:00, morning1 05:00 to 10:00, morning2 10:00 to 12:00, afternoon1 12:00
to 18:00, evening1 18:00 to 24:00, midnight at 00:00; the names are "på
natten", "på morgonen", "på förmiddagen", "på eftermiddagen", "på kvällen",
"midnatt".
"""
import unittest
from datetime import datetime

from ovos_date_parser import nice_date, nice_date_time, nice_time, nice_year

_TAGS = ("sv", "sv-SE", "sv-FI")
_UNITS = ["noll", "ett", "två", "tre", "fyra", "fem", "sex", "sju", "åtta",
          "nio", "tio", "elva", "tolv", "tretton", "fjorton", "femton",
          "sexton", "sjutton", "arton", "nitton"]
_TENS = {2: "tjugo", 3: "trettio", 4: "fyrtio", 5: "femtio"}


def _number(n):
    if n < 20:
        return _UNITS[n]
    tens, units = divmod(n, 10)
    return _TENS[tens] + (_UNITS[units] if units else "")


def _hour12(h):
    return _UNITS[h % 12 or 12]


def _period_name(h, m):
    if (h, m) == (0, 0):
        return "midnatt"
    if h < 5:
        return "på natten"
    if h < 10:
        return "på morgonen"
    if h < 12:
        return "på förmiddagen"
    if h < 18:
        return "på eftermiddagen"
    return "på kvällen"


# No source rules these minutes, so the text and the day period stay what
# the writer before chronologia said
_LEGACY_MINUTES = {1, 21, 31, 32, 33, 34, 36, 37, 38, 39, 59}


def _legacy_period_name(h):
    if h < 3 or h >= 22:
        return "på natten"
    if h < 12:
        return "på morgonen"
    return "på eftermiddagen" if h < 18 else "på kvällen"


def _legacy_minutes_text(h, m):
    if m < 30:
        word = "minut" if m == 1 else "minuter"
        return f"{_number(m)} {word} över {_hour12(h)}"
    return f"{_number(60 - m)} minuter i {_hour12(h + 1)}"


def _oracle_12h(h, m):
    nxt = _hour12(h + 1)
    phrases = {5: f"fem över {_hour12(h)}",
               10: f"tio över {_hour12(h)}", 15: f"kvart över {_hour12(h)}",
               20: f"tjugo över {_hour12(h)}", 25: f"fem i halv {nxt}",
               30: f"halv {nxt}", 35: f"fem över halv {nxt}",
               40: f"tjugo i {nxt}", 45: f"kvart i {nxt}",
               50: f"tio i {nxt}", 55: f"fem i {nxt}"}
    if (h, m) == (0, 0):
        return "midnatt"
    if (h, m) == (12, 0):
        return "middag"
    if m == 0:
        return _hour12(h)
    if m in phrases:
        return phrases[m]
    if m in _LEGACY_MINUTES:
        return _legacy_minutes_text(h, m)
    if 2 <= m <= 29:
        return f"{_number(m)} minuter över {_hour12(h)}"
    return f"{_number(60 - m)} minuter i {nxt}"


def _oracle_12h_ampm(h, m):
    text = _oracle_12h(h, m)
    if (h, m) in ((0, 0), (12, 0)):
        return text
    if m in _LEGACY_MINUTES:
        return f"{text} {_legacy_period_name(h)}"
    return f"{text} {_period_name(h, m)}"


def _oracle_24h(h, m):
    hour = "ett" if h == 1 else _number(h)
    if h == 0 and m == 0:
        return "noll"
    return hour if m == 0 else f"{hour} {'noll ' if m < 10 else ''}{_number(m)}"


class TestSwedishDelegated(unittest.TestCase):
    def test_every_minute_equals_oracle(self):
        for tag in _TAGS:
            for h in range(24):
                for m in range(60):
                    dt = datetime(2024, 1, 5, h, m)
                    with self.subTest(tag=tag, h=h, m=m):
                        self.assertEqual(nice_time(dt, tag),
                                         _oracle_12h(h, m))
                        self.assertEqual(nice_time(dt, tag, use_ampm=True),
                                         _oracle_12h_ampm(h, m))
                        for ampm in (False, True):
                            self.assertEqual(
                                nice_time(dt, tag, use_24hour=True,
                                          use_ampm=ampm), _oracle_24h(h, m))

    def test_display_is_unchanged(self):
        dt = datetime(2024, 1, 5, 13, 5)
        self.assertEqual(nice_time(dt, "sv", speech=False), "01:05")
        self.assertEqual(nice_time(dt, "sv", speech=False, use_24hour=True),
                         "13:05")
        self.assertEqual(nice_time(dt, "sv", speech=False, use_ampm=True),
                         "01:05 PM")

    def test_sprakradet_examples(self):
        at = lambda h, m: nice_time(datetime(2024, 1, 5, h, m), "sv")
        self.assertEqual(at(9, 30), "halv tio")
        self.assertEqual(at(9, 25), "fem i halv tio")
        self.assertEqual(at(9, 35), "fem över halv tio")
        self.assertEqual(at(9, 40), "tjugo i tio")
        self.assertEqual(at(9, 15), "kvart över nio")

    def test_noon_and_midnight_keep_the_legacy_words(self):
        at = lambda h, **kw: nice_time(datetime(2024, 1, 5, h, 0), "sv", **kw)
        for kw in ({}, {"use_ampm": True}):
            self.assertEqual(at(0, **kw), "midnatt")
            self.assertEqual(at(12, **kw), "middag")

    def test_unsourced_minutes_keep_the_legacy_reading(self):
        at = lambda h, m, **kw: nice_time(datetime(2024, 1, 5, h, m), "sv",
                                          **kw)
        self.assertEqual(at(13, 1), "ett minut över ett")
        self.assertEqual(at(13, 21), "tjugoett minuter över ett")
        self.assertEqual(at(13, 34), "tjugosex minuter i två")
        self.assertEqual(at(4, 59, use_ampm=True),
                         "ett minuter i fem på morgonen")

    def test_exact_reading_is_the_24h_clock(self):
        # Språktidningen forecasts exact readings such as "arton och tjugofem
        # (18.25)"; chronologia writes the 24-hour reading without "och"
        self.assertEqual(nice_time(datetime(2024, 1, 5, 18, 25), "sv",
                                   use_24hour=True), "arton tjugofem")



class TestSwedishYearsDelegated(unittest.TestCase):
    """Swedish years come from chronologia (CLDR RBNF sv
    %spellout-numbering-year, as test_dates_sv_year.py); the era text
    "före Kristus" is the CLDR sv eraName."""

    def test_year_is_delegated(self):
        from ovos_date_parser._delegate import delegated_writer
        for tag in _TAGS:
            with self.subTest(tag=tag):
                self.assertEqual(
                    delegated_writer("year", tag, datetime(1988, 5, 1)),
                    "nittonhundraåttioåtta")

    def test_bc_years_keep_the_era_text(self):
        for tag in _TAGS:
            with self.subTest(tag=tag):
                self.assertEqual(nice_year(datetime(1988, 5, 1), tag, bc=True),
                                 "nittonhundraåttioåtta före Kristus")
                self.assertEqual(nice_year(datetime(1, 1, 1), tag, bc=True),
                                 "ett före Kristus")

    def test_year_inside_the_date(self):
        self.assertTrue(nice_date(datetime(2018, 5, 1), "sv-SE").endswith(
            "tjugohundraarton"))
        self.assertTrue(nice_date_time(datetime(1988, 5, 1, 9, 0), "sv").count(
            "nittonhundraåttioåtta"))


if __name__ == "__main__":
    unittest.main()


class TestSwedishLegacyMinutes(unittest.TestCase):
    """The 12-hour minutes that no source rules keep the text of the retired
    dates_sv.nice_time_sv. Expected words are typed from the Swedish number
    names, not read from the code."""

    WORDS = {1: "ett", 2: "två", 3: "tre", 4: "fyra", 5: "fem", 6: "sex",
             7: "sju", 8: "åtta", 9: "nio", 10: "tio", 11: "elva", 12: "tolv",
             21: "tjugoett", 22: "tjugotvå", 23: "tjugotre", 24: "tjugofyra",
             26: "tjugosex", 27: "tjugosju", 28: "tjugoåtta", 29: "tjugonio"}

    @staticmethod
    def period(hour):
        if hour >= 22 or hour < 3:
            return "på natten"
        if hour >= 18:
            return "på kvällen"
        if hour >= 12:
            return "på eftermiddagen"
        return "på morgonen"

    def expected(self, hour, minute):
        if minute < 30:
            unit = "minut över" if minute == 1 else "minuter över"
            return f"{self.WORDS[minute]} {unit} {self.WORDS[hour % 12 or 12]}"
        nxt = (hour + 1) % 12 or 12
        return f"{self.WORDS[60 - minute]} minuter i {self.WORDS[nxt]}"

    def test_all_legacy_rows(self):
        from ovos_date_parser import nice_time
        minutes = (1, 21, 31, 32, 33, 34, 36, 37, 38, 39, 59)
        rows = 0
        for lang in ("sv", "sv-SE", "sv-FI"):
            for hour in range(24):
                for minute in minutes:
                    dt = datetime(2024, 3, 5, hour, minute)
                    text = self.expected(hour, minute)
                    self.assertEqual(nice_time(dt, lang), text)
                    self.assertEqual(nice_time(dt, lang, use_ampm=True),
                                     f"{text} {self.period(hour)}")
                    rows += 2
        self.assertEqual(rows, 3 * 528)

    def test_year_sample(self):
        from ovos_date_parser import nice_year
        for year, text in ((1, "ett"), (21, "tjugoett"),
                           (1984, "nittonhundraåttiofyra"),
                           (2024, "tjugohundratjugofyra")):
            self.assertEqual(nice_year(datetime(year, 1, 1), "sv"), text)
            self.assertEqual(nice_year(datetime(year, 1, 1), "sv", bc=True),
                             f"{text} före Kristus")

    def test_module_is_gone(self):
        import importlib.util
        self.assertIsNone(importlib.util.find_spec("ovos_date_parser.dates_sv"))
