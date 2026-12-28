import unittest
from datetime import datetime

from ovos_date_parser import (nice_date, nice_day, nice_month, nice_time,
                              nice_weekday, nice_year)


class TestNiceDateTimeAST(unittest.TestCase):
    def setUp(self):
        self.test_date = datetime(2023, 6, 5, 17, 30)  # Monday, June 5, 2023, 17:30
        self.test_now = datetime(2023, 6, 5)  # Same day as test_date

    def test_nice_year_ast(self):
        # no "y" after "mil": ALLA Gramática (2001) p. 128, "1.020 mil venti"
        self.assertEqual(nice_year(self.test_date, "ast"), "dos mil ventitrés")
        self.assertEqual(nice_year(self.test_date, "ast", bc=True),
                         "dos mil ventitrés a.C.")

    def test_nice_weekday_ast(self):
        # lowercase: ALLA Gramática I.3; "el llunes", "los llunes"
        self.assertEqual(nice_weekday(self.test_date, "ast"), "llunes")

    def test_nice_month_ast(self):
        self.assertEqual(nice_month(self.test_date, "ast"), "xunu")

    def test_nice_day_ast(self):
        # Unicode CLDR ast MMMMd "d MMMM" with the format month "de xunu"
        self.assertEqual(nice_day(self.test_date, "ast", date_format='DMY'), "5 de xunu")
        self.assertEqual(nice_day(datetime(2023, 4, 5), "ast"), "5 d'abril")
        self.assertEqual(nice_day(self.test_date, "ast", date_format='MDY'), "xunu 5")
        self.assertEqual(nice_day(self.test_date, "ast", include_month=False), "5")

    def test_nice_date_ast(self):
        self.assertEqual(nice_date(self.test_date, "ast", self.test_now), "güei")
        future_date = datetime(2023, 6, 6)
        self.assertEqual(nice_date(future_date, "ast", self.test_now), "mañana")
        past_date = datetime(2023, 6, 4)
        self.assertEqual(nice_date(past_date, "ast", self.test_now), "ayeri")

    def test_nice_time_ast(self):
        self.assertEqual(nice_time(self.test_date, "ast", speech=True, use_24hour=True), "les diecisiete trenta")
        self.assertEqual(nice_time(self.test_date, "ast", speech=True, use_24hour=False), "les cinco y media")
        self.assertEqual(nice_time(self.test_date, "ast", speech=False, use_24hour=True), "17:30")
        self.assertEqual(nice_time(self.test_date, "ast", speech=False, use_24hour=False), "5:30")
        # the whole hour is bare: ALLA Gramática p. 179, "son les dos"
        one = datetime(2023, 6, 5, 13, 0)
        self.assertEqual(nice_time(one, "ast", speech=True, use_24hour=False), "la una")
        # quarter past / quarter to
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 15), "ast", use_24hour=False), "les ocho y cuartu")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 7, 45), "ast", use_24hour=False), "les ocho menos cuartu")
        # am/pm day periods
        self.assertEqual(nice_time(datetime(2023, 6, 5, 9, 30), "ast", use_ampm=True), "les nueve y media de la mañana")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 22, 30), "ast", use_ampm=True), "les diez y media de la nueche")


if __name__ == '__main__':
    unittest.main()
