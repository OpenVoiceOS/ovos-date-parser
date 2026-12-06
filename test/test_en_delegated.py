"""English clock times come from chronologia; midnight and noon keep the
legacy words in the phrase."""
import random
import unittest
from datetime import datetime

from chronologia import spoken

from ovos_date_parser import nice_time

_RNG = random.Random(11)
_SAMPLE = sorted(_RNG.sample([(h, m) for h in range(24) for m in range(60)
                              if (h, m) not in ((0, 0), (12, 0))], 30))
_TAGS = ("en", "en-US", "en-GB", "en-AU", "en-IN", "en-CA", "en-IE", "en-NZ",
         "en-ZA")


def _dt(h, m):
    return datetime(2024, 1, 5, h, m)


class TestEnglishDelegated(unittest.TestCase):
    def test_24h_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE + [(0, 0), (12, 0), (14, 0)]:
                for ampm in (False, True):
                    with self.subTest(tag=tag, h=h, m=m):
                        self.assertEqual(
                            nice_time(_dt(h, m), tag, True, True, ampm),
                            spoken.spoken_time(tag, h, m))

    def test_phrase_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE:
                with self.subTest(tag=tag, h=h, m=m):
                    self.assertEqual(
                        nice_time(_dt(h, m), tag),
                        spoken.spoken_time(tag, h, m, clock="12h",
                                           style="phrase", period=False))

    def test_period_equals_chronologia(self):
        for tag in _TAGS:
            for h, m in _SAMPLE:
                with self.subTest(tag=tag, h=h, m=m):
                    self.assertEqual(
                        nice_time(_dt(h, m), tag, use_ampm=True),
                        spoken.spoken_time(tag, h, m, clock="12h",
                                           style="phrase", period=True))

    def test_cited_rows(self):
        # OALD "past", "to", "quarter"; UK page "twenty-two minutes to six"
        self.assertEqual(nice_time(_dt(17, 38), "en-GB"),
                         "twenty-two minutes to six")
        self.assertEqual(nice_time(_dt(9, 18), "en-US"),
                         "eighteen minutes past nine")
        self.assertEqual(nice_time(_dt(15, 45), "en"), "quarter to four")
        # Editor's Manual: "18:09 = eighteen-oh-nine"
        self.assertEqual(nice_time(_dt(18, 9), "en", True, True),
                         "eighteen oh nine")
        # CLDR 49 en day periods: afternoon1 12:00-18:00, evening1 18:00-21:00,
        # night1 21:00-24:00; the period follows the clock time in a "to" phrase
        self.assertEqual(nice_time(_dt(17, 35), "en", use_ampm=True),
                         "twenty-five to six in the afternoon")
        self.assertEqual(nice_time(_dt(20, 40), "en-AU", use_ampm=True),
                         "twenty to nine in the evening")
        self.assertEqual(nice_time(_dt(23, 45), "en-IN", use_ampm=True),
                         "quarter to twelve at night")

    def test_midnight_and_noon_words(self):
        # OALD "midnight": "12 o'clock at night"; "noon": "12 o'clock in the
        # middle of the day"
        for tag in _TAGS:
            for ampm in (False, True):
                with self.subTest(tag=tag, ampm=ampm):
                    self.assertEqual(nice_time(_dt(0, 0), tag, use_ampm=ampm),
                                     "midnight")
                    self.assertEqual(nice_time(_dt(12, 0), tag, use_ampm=ampm),
                                     "noon")

    def test_display_unchanged(self):
        self.assertEqual(nice_time(_dt(13, 22), "en", speech=False), "1:22")
        self.assertEqual(nice_time(_dt(13, 22), "en-GB", speech=False,
                                   use_24hour=True), "13:22")


if __name__ == "__main__":
    unittest.main()
