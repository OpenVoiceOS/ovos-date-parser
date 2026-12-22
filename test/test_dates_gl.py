import unittest
from datetime import datetime

from ovos_date_parser import nice_month, nice_time, nice_weekday


class TestVocabularyGL(unittest.TestCase):
    """Galician weekday and month names must not leak Spanish/Portuguese forms."""

    def test_months(self):
        expected = ["xaneiro", "febreiro", "marzo", "abril", "maio", "xuño",
                    "xullo", "agosto", "setembro", "outubro", "novembro",
                    "decembro"]
        self.assertEqual([nice_month(datetime(2026, i, 1), "gl")
                          for i in range(1, 13)], expected)

    def test_nice_weekday(self):
        # 2026-07-13 is a Monday
        for i in range(7):
            self.assertEqual(nice_weekday(datetime(2026, 7, 13 + i), "gl"),
                             ["luns", "martes", "mércores", "xoves",
                              "venres", "sábado", "domingo"][i])

    def test_nice_month(self):
        self.assertEqual(nice_month(datetime(2026, 6, 1), "gl"), "xuño")
        self.assertEqual(nice_month(datetime(2026, 12, 1), "gl"), "decembro")


class TestNiceTimeGL(unittest.TestCase):

    def test_half_past(self):
        dt = datetime(2026, 7, 17, 15, 30)
        self.assertEqual(nice_time(dt, "gl", use_24hour=False), "as tres e media")
        self.assertEqual(nice_time(dt, "gl", use_24hour=False, use_ampm=True),
                         "as tres e media da tarde")

    def test_quarter_past(self):
        dt = datetime(2026, 7, 17, 7, 15)
        self.assertEqual(nice_time(dt, "gl", use_24hour=False), "as sete e cuarto")

    def test_midnight_and_noon(self):
        self.assertEqual(nice_time(datetime(2026, 7, 17, 0, 0), "gl"),
                         "as doce en punto")
        self.assertEqual(nice_time(datetime(2026, 7, 17, 12, 0), "gl"),
                         "as doce en punto")


if __name__ == '__main__':
    unittest.main()
