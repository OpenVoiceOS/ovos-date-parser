import unittest
from datetime import datetime

from ovos_date_parser import (nice_date, nice_date_time, nice_day,
                              nice_month, nice_time, nice_weekday, nice_year)


class TestNiceDateTimeRO(unittest.TestCase):
    def setUp(self):
        # Monday, June 5, 2023, 17:30
        self.test_date = datetime(2023, 6, 5, 17, 30)
        self.test_now = datetime(2023, 6, 5)

    def test_nice_year_ro(self):
        self.assertEqual(nice_year(self.test_date, "ro"),
                         "două mii douăzeci și trei")
        self.assertEqual(nice_year(datetime(1984, 1, 1), "ro"),
                         "o mie nouă sute optzeci și patru")
        self.assertEqual(nice_year(datetime(2000, 1, 1), "ro"), "două mii")
        self.assertEqual(nice_year(self.test_date, "ro", bc=True),
                         "două mii douăzeci și trei î.Hr.")

    def test_nice_weekday_ro(self):
        self.assertEqual(nice_weekday(self.test_date, "ro"), "luni")
        self.assertEqual(nice_weekday(datetime(2023, 6, 6), "ro"), "marți")
        self.assertEqual(nice_weekday(datetime(2023, 6, 10), "ro"), "sâmbătă")
        self.assertEqual(nice_weekday(datetime(2023, 6, 11), "ro"), "duminică")

    def test_nice_month_ro(self):
        self.assertEqual(nice_month(self.test_date, "ro"), "iunie")
        self.assertEqual(nice_month(datetime(2023, 1, 1), "ro"), "ianuarie")
        self.assertEqual(nice_month(datetime(2023, 11, 1), "ro"), "noiembrie")

    def test_nice_day_ro(self):
        self.assertEqual(nice_day(self.test_date, "ro", date_format='DMY'),
                         "5 iunie")
        self.assertEqual(nice_day(self.test_date, "ro", date_format='MDY'),
                         "iunie 5")
        self.assertEqual(nice_day(self.test_date, "ro", include_month=False),
                         "5")

    def test_nice_date_ro(self):
        self.assertEqual(nice_date(self.test_date, "ro", self.test_now), "azi")
        self.assertEqual(nice_date(datetime(2023, 6, 6), "ro", self.test_now),
                         "mâine")
        self.assertEqual(nice_date(datetime(2023, 6, 4), "ro", self.test_now),
                         "ieri")
        self.assertEqual(nice_date(datetime(2018, 6, 5), "ro"),
                         "marți, cinci iunie două mii optsprezece")
        # the first of the month is "întâi"
        self.assertEqual(nice_date(datetime(2018, 5, 1), "ro"),
                         "marți, întâi mai două mii optsprezece")

    def test_nice_date_time_ro(self):
        self.assertEqual(
            nice_date_time(datetime(2018, 6, 5, 17, 30), "ro",
                           now=self.test_now),
            "marți, cinci iunie două mii optsprezece la ora "
            "cinci și jumătate")


class TestNiceTimeRO(unittest.TestCase):
    def test_exact_hours(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 0), "ro"), "opt fix")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 1, 0), "ro"), "unu fix")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 12, 0), "ro"),
                         "douăsprezece fix")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 14, 0), "ro"),
                         "două fix")

    def test_quarter_and_half(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 15), "ro"),
                         "opt și un sfert")
        # half past semantics: 8:30 belongs to eight
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 30), "ro"),
                         "opt și jumătate")
        # "fără" = minus: 8:45 is quarter to nine
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 45), "ro"),
                         "nouă fără un sfert")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 9, 40), "ro"),
                         "zece fără douăzeci")

    def test_minutes(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 10), "ro"),
                         "opt și zece")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 22), "ro"),
                         "opt și douăzeci și două")
        # Krieb-Stoian 2026 p. 292: "Este ora trei fără douăzeci şi trei de
        # minute" (2:37), "Este ora şase fără două minute" (17:58)
        self.assertEqual(nice_time(datetime(2023, 6, 5, 2, 37), "ro"),
                         "trei fără douăzeci și trei")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 17, 58), "ro"),
                         "șase fără două")

    def test_ampm(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 0), "ro",
                                   use_ampm=True), "opt dimineața")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 15, 0), "ro",
                                   use_ampm=True), "trei după-amiaza")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 19, 30), "ro",
                                   use_ampm=True),
                         "șapte și jumătate seara")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 1, 0), "ro",
                                   use_ampm=True), "unu noaptea")

    def test_24hour(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 13, 30), "ro",
                                   use_24hour=True),
                         "treisprezece treizeci")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 8, 5), "ro",
                                   use_24hour=True), "opt zero cinci")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 22, 0), "ro",
                                   use_24hour=True),
                         "douăzeci și două fix")

    def test_display(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 17, 30), "ro",
                                   speech=False), "5:30")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 17, 30), "ro",
                                   speech=False, use_24hour=True),
                         "17:30")


if __name__ == "__main__":
    unittest.main()
