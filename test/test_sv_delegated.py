"""Swedish clock times come from chronologia. The oracle below is written from
the cited rules, not from the code under test.

Språktidningen, Språkrådet, "Halv tio i stället för halv över nio"
(2023-09-12): "fem i halv", "fem över halv", "tjugo i tio". Wiktionary "kvart över".
The 12-hour clock names the 5-minute grid with the phrase ("fem över", "tio
över", "tjugo över", "tio i", "fem i" besides the quarter and half forms), counts
2 to 29 minutes past the hour and 41 to 58 minutes to the next hour ("N
minuter över/i"; de.wikibooks "Schwedisch: Uhrzeit" oldid 721858) and reads
1, 31 to 34, 36 to 39 and 59 minutes as digits. CLDR 49 sv dayPeriodRuleSet: night1 00:00
to 05:00, morning1 05:00 to 10:00, morning2 10:00 to 12:00, afternoon1 12:00
to 18:00, evening1 18:00 to 24:00, midnight at 00:00; the names are "på
natten", "på morgonen", "på förmiddagen", "på eftermiddagen", "på kvällen",
"midnatt".
"""
import unittest
from datetime import datetime

from ovos_date_parser import nice_time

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


def _oracle_12h(h, m):
    nxt = _hour12(h + 1)
    phrases = {0: _hour12(h), 5: f"fem över {_hour12(h)}",
               10: f"tio över {_hour12(h)}", 15: f"kvart över {_hour12(h)}",
               20: f"tjugo över {_hour12(h)}", 25: f"fem i halv {nxt}",
               30: f"halv {nxt}", 35: f"fem över halv {nxt}",
               40: f"tjugo i {nxt}", 45: f"kvart i {nxt}",
               50: f"tio i {nxt}", 55: f"fem i {nxt}"}
    if m in phrases:
        return phrases[m]
    if 2 <= m <= 29:
        count = "tjugoen" if m == 21 else _number(m)
        return f"{count} minuter över {_hour12(h)}"
    if 41 <= m <= 58:
        return f"{_number(60 - m)} minuter i {nxt}"
    return f"{_hour12(h)} {'noll ' if m < 10 else ''}{_number(m)}"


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
                        text = _oracle_12h(h, m)
                        self.assertEqual(nice_time(dt, tag), text)
                        self.assertEqual(
                            nice_time(dt, tag, use_ampm=True),
                            _period_name(h, m) if (h, m) == (0, 0)
                            else f"{text} {_period_name(h, m)}")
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

    def test_noon_and_midnight(self):
        # CLDR sv midnight "midnatt"; no source gives "middag" for 12:00
        # (Wiktionary: "middag" is the meal, "mitt på dagen" the time)
        at = lambda h, **kw: nice_time(datetime(2024, 1, 5, h, 0), "sv", **kw)
        self.assertEqual(at(0, use_ampm=True), "midnatt")
        self.assertEqual(at(0), "tolv")
        self.assertEqual(at(12), "tolv")
        self.assertEqual(at(12, use_ampm=True), "tolv på eftermiddagen")

    def test_exact_reading_is_the_24h_clock(self):
        # Språktidningen forecasts exact readings such as "arton och tjugofem
        # (18.25)"; chronologia writes the 24-hour reading without "och"
        self.assertEqual(nice_time(datetime(2024, 1, 5, 18, 25), "sv",
                                   use_24hour=True), "arton tjugofem")


if __name__ == "__main__":
    unittest.main()
