"""Bokmål clock times come from chronologia; midnight and noon keep the
legacy words."""
import random
import unittest
from datetime import datetime

from chronologia import spoken

from ovos_date_parser import nice_time

_RNG = random.Random(11)
_SAMPLE = sorted(_RNG.sample([(h, m) for h in range(24) for m in range(60)
                              if (h, m) not in ((0, 0), (12, 0))], 30))
_TAGS = ("nb", "nb-NO", "no", "no-NO")


def _dt(h, m):
    return datetime(2024, 1, 5, h, m)


class TestBokmalDelegated(unittest.TestCase):
    def test_24h_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE + [(0, 0), (12, 0), (14, 0)]:
                for ampm in (False, True):
                    with self.subTest(tag=tag, h=h, m=m):
                        self.assertEqual(
                            nice_time(_dt(h, m), tag, True, True, ampm),
                            spoken.spoken_time("nb", h, m))

    def test_phrase_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE:
                with self.subTest(tag=tag, h=h, m=m):
                    self.assertEqual(
                        nice_time(_dt(h, m), tag),
                        spoken.spoken_time("nb", h, m, clock="12h",
                                           style="phrase", period=False))

    def test_period_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE + [(0, 0)]:
                with self.subTest(tag=tag, h=h, m=m):
                    self.assertEqual(
                        nice_time(_dt(h, m), tag, use_ampm=True),
                        spoken.spoken_time("nb", h, m, clock="12h",
                                           style="phrase", period=True))

    def test_cited_rows(self):
        # NTNU LearnNow "Klokka": 12.20 = ti på halv ett, 12.35 = fem over halv ett
        self.assertEqual(nice_time(_dt(0, 20), "nb"), "ti på halv ett")
        self.assertEqual(nice_time(_dt(0, 35), "nb"), "fem over halv ett")
        # Bokmålsordboka "halv": "klokka er halv ti, altså 09.30"
        self.assertEqual(nice_time(_dt(9, 30), "nb"), "halv ti")
        # CLDR 49 nb dayPeriods: night1 00:00-06:00, morning2 10:00-12:00,
        # evening1 18:00-24:00
        self.assertEqual(nice_time(_dt(4, 15), "no", use_ampm=True),
                         "kvart over fire på natten")
        self.assertEqual(nice_time(_dt(10, 15), "nb", use_ampm=True),
                         "kvart over ti på formiddagen")
        self.assertEqual(nice_time(_dt(23, 45), "nb", use_ampm=True),
                         "kvart på tolv på kvelden")

    def test_midnight_and_noon_words(self):
        # CLDR 49 nb dayPeriods midnight "midnatt"; no source for "middag"
        self.assertEqual(nice_time(_dt(0, 0), "nb"), "midnatt")
        self.assertEqual(nice_time(_dt(0, 0), "no-NO", use_ampm=True), "midnatt")
        self.assertEqual(nice_time(_dt(12, 0), "nb"), "middag")
        self.assertEqual(nice_time(_dt(12, 0), "no", use_ampm=True), "middag")

    def test_24h_equals_legacy(self):
        # the text of dates_nb.nice_time_nb on origin/dev
        self.assertEqual(nice_time(_dt(14, 5), "nb", True, True), "fjorten null fem")
        self.assertEqual(nice_time(_dt(1, 0), "nb", True, True), "ett")
        self.assertEqual(nice_time(_dt(0, 0), "nb", True, True), "null")


if __name__ == "__main__":
    unittest.main()
