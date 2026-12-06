"""Danish clock times come from chronologia; noon and midnight keep the
legacy words."""
import random
import unittest
from datetime import datetime

from chronologia import spoken

from ovos_date_parser import nice_time

_RNG = random.Random(7)
_SAMPLE = sorted(_RNG.sample([(h, m) for h in range(24) for m in range(60)
                              if (h, m) not in ((0, 0), (12, 0))], 30))
_TAGS = ("da", "da-DK")


def _dt(h, m):
    return datetime(2024, 1, 5, h, m)


class TestDanishDelegated(unittest.TestCase):
    def test_24h_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE + [(0, 0), (12, 0), (14, 0)]:
                for ampm in (False, True):
                    with self.subTest(tag=tag, h=h, m=m):
                        self.assertEqual(
                            nice_time(_dt(h, m), tag, True, True, ampm),
                            spoken.spoken_time("da", h, m))

    def test_phrase_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE:
                with self.subTest(tag=tag, h=h, m=m):
                    self.assertEqual(
                        nice_time(_dt(h, m), tag),
                        spoken.spoken_time("da", h, m, clock="12h",
                                           style="phrase", period=False))

    def test_period_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE + [(12, 0)]:
                with self.subTest(tag=tag, h=h, m=m):
                    self.assertEqual(
                        nice_time(_dt(h, m), tag, use_ampm=True),
                        spoken.spoken_time("da", h, m, clock="12h",
                                           style="phrase", period=True))

    def test_cited_rows(self):
        # Studieskolen "Hvad er klokken?"
        self.assertEqual(nice_time(_dt(8, 30), "da"), "halv ni")
        self.assertEqual(nice_time(_dt(8, 25), "da"), "fem i halv ni")

    def test_midnight_and_noon_words(self):
        # CLDR da dayPeriod midnight "midnat"; Studieskolen "middag" (noon)
        self.assertEqual(nice_time(_dt(0, 0), "da"), "midnat")
        self.assertEqual(nice_time(_dt(0, 0), "da-DK", use_ampm=True), "midnat")
        self.assertEqual(nice_time(_dt(12, 0), "da"), "middag")
        self.assertEqual(nice_time(_dt(12, 0), "da", use_ampm=True), "middag")

    def test_24h_equals_legacy(self):
        # the text of dates_da.nice_time_da on origin/dev
        self.assertEqual(nice_time(_dt(14, 5), "da", True, True), "fjorten nul fem")
        self.assertEqual(nice_time(_dt(1, 0), "da", True, True), "et")
        self.assertEqual(nice_time(_dt(0, 0), "da", True, True), "nul")


if __name__ == "__main__":
    unittest.main()
