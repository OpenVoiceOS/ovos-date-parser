"""A Danish weekday beside a calendar date is part of the date, not an
offset from the anchor.

"4. juli på en søndag" asks whether 4 July is a Sunday. 4 July 2027 is a Sunday,
so the weekday belongs to the date and does not stay in the remainder. The
anchor is a Friday: two days to Sunday must not move the date.
"""
import unittest
from datetime import datetime

from ovos_date_parser import extract_datetime

ANCHOR = datetime(2026, 10, 23, 12, 0)


class TestWeekdayBesideDate(unittest.TestCase):
    def test_question_about_the_weekday_of_a_date(self):
        got = extract_datetime("4. juli på en søndag", lang="da-DK",
                               anchorDate=ANCHOR)
        # next 4 July after 2026-10-23 is in 2027
        self.assertEqual(got[0], datetime(2027, 7, 4))
        self.assertNotIn("søndag", got[1])

    def test_is_the_date_a_weekday(self):
        got = extract_datetime("er den 4. juli en søndag", lang="da-DK",
                               anchorDate=ANCHOR)
        self.assertEqual(got[0], datetime(2027, 7, 4))
        self.assertNotIn("søndag", got[1])

    def test_weekday_before_the_date(self):
        got = extract_datetime("søndag 4. juli", lang="da-DK", anchorDate=ANCHOR)
        self.assertEqual(got[0], datetime(2027, 7, 4))

    def test_bare_weekday_is_unchanged(self):
        got = extract_datetime("på søndag", lang="da-DK", anchorDate=ANCHOR)
        self.assertEqual(got[0], datetime(2026, 10, 25))

    def test_date_alone_is_unchanged(self):
        got = extract_datetime("4. juli", lang="da-DK", anchorDate=ANCHOR)
        self.assertEqual(got[0], datetime(2027, 7, 4))


if __name__ == "__main__":
    unittest.main()
