import unittest
from datetime import datetime

from ovos_date_parser import (nice_date, nice_day, nice_month, nice_time,
                              nice_weekday, nice_year)


class TestNiceDateTimeGL(unittest.TestCase):
    def setUp(self):
        self.test_date = datetime(2023, 6, 5, 17, 30)  # Monday, June 5, 2023, 17:30
        self.test_now = datetime(2023, 6, 5)  # Same day as test_date

    def test_nice_year_gl(self):
        # no "e" after "mil": DOG 2020, Decreto 13/2020, "dez de febreiro de
        # dous mil vinte"
        self.assertEqual(nice_year(self.test_date, "gl"), "dous mil vinte e tres")
        self.assertEqual(nice_year(self.test_date, "gl", bc=True),
                         "dous mil vinte e tres a.C.")

    def test_nice_weekday_gl(self):
        self.assertEqual(nice_weekday(self.test_date, "gl"), "luns")

    def test_nice_month_gl(self):
        self.assertEqual(nice_month(self.test_date, "gl"), "xuño")

    def test_nice_day_gl(self):
        # Universidade de Vigo, "En galego sen dúbida" 2013: "do 15 de xaneiro"
        self.assertEqual(nice_day(self.test_date, "gl", date_format='DMY'), "5 de xuño")
        self.assertEqual(nice_day(self.test_date, "gl", date_format='MDY'), "xuño 5")
        self.assertEqual(nice_day(self.test_date, "gl", include_month=False), "5")

    def test_nice_date_gl(self):
        self.assertEqual(nice_date(self.test_date, "gl", self.test_now), "hoxe")
        future_date = datetime(2023, 6, 6)
        self.assertEqual(nice_date(future_date, "gl", self.test_now), "mañá")
        past_date = datetime(2023, 6, 4)
        self.assertEqual(nice_date(past_date, "gl", self.test_now), "onte")

    def test_nice_time_gl(self):
        self.assertEqual(nice_time(self.test_date, "gl", speech=True, use_24hour=True), "as dezasete trinta")
        self.assertEqual(nice_time(self.test_date, "gl", speech=True, use_24hour=False), "as cinco e media")
        self.assertEqual(nice_time(self.test_date, "gl", speech=False, use_24hour=True), "17:30")
        self.assertEqual(nice_time(self.test_date, "gl", speech=False, use_24hour=False), "5:30")


if __name__ == '__main__':
    unittest.main()
