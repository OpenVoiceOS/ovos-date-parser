"""nice_date says today, tomorrow and yesterday for those three days only."""
import unittest
from datetime import datetime, timedelta

from ovos_date_parser import nice_date

# each language with words for the three days; an and fy always write the date
LANGS = ("ar", "ast", "az", "bg", "bs", "ca", "cs", "da", "de", "el", "en",
         "es", "et", "eu", "fa", "fi", "fr", "gl", "he", "hr", "hu", "it",
         "kab", "nb", "nl", "nn", "oc", "pl", "pt", "ro", "ru", "sk", "sl",
         "sv", "tr", "uk")
# month ends (leap day included), year end, year start, month start, mid-month
ANCHORS = (datetime(2025, 1, 31), datetime(2025, 5, 31), datetime(2024, 2, 29),
           datetime(2024, 12, 31), datetime(2025, 1, 1), datetime(2025, 6, 1),
           datetime(2025, 6, 18))
OTHER_DAYS = (-366, -365, -31, -30, -2, 2, 30, 31, 365, 366)


class TestRelativeDays(unittest.TestCase):

    def test_every_language(self):
        for lang in LANGS:
            # mid-month: no change of month or year is near
            middle = datetime(2025, 6, 18)
            words = {days: nice_date(middle + timedelta(days), lang, now=middle)
                     for days in (-1, 0, 1)}
            self.assertEqual(len(set(words.values())), 3)
            for now in ANCHORS:
                for days, word in words.items():
                    with self.subTest(lang=lang, now=now, days=days):
                        self.assertEqual(nice_date(now + timedelta(days), lang, now=now), word)
                for days in OTHER_DAYS:
                    with self.subTest(lang=lang, now=now, days=days):
                        self.assertNotIn(nice_date(now + timedelta(days), lang, now=now), words.values())

    def test_the_time_of_day_does_not_count(self):
        now = datetime(2025, 5, 31, 23, 30)
        for lang, today, tomorrow in (("el", "σήμερα", "αύριο"), ("he", "היום", "מחר")):
            with self.subTest(lang=lang):
                self.assertEqual(nice_date(datetime(2025, 5, 31, 0, 5), lang, now=now), today)
                self.assertEqual(nice_date(datetime(2025, 6, 1, 0, 5), lang, now=now), tomorrow)

    def test_greek_names_the_month_of_another_year(self):
        now = datetime(2025, 6, 18)
        self.assertEqual(nice_date(datetime(2024, 6, 18), "el", now=now),
                         "Τρίτη, δεκαοκτώ Ιουνίου δύο χιλιάδες είκοσι τέσσερα")


if __name__ == "__main__":
    unittest.main()
