import unittest
from datetime import datetime
from ovos_date_parser import (nice_year, nice_weekday, nice_month, nice_day,
                              nice_date, nice_time)


class TestNiceDateTimeOC(unittest.TestCase):
    def setUp(self):
        self.test_date = datetime(2023, 6, 5, 17, 30)  # Monday, June 5, 2023, 17:30
        self.test_now = datetime(2023, 6, 5)  # Same day as test_date

    def test_nice_year_oc(self):
        self.assertEqual(nice_year(self.test_date, "oc"), "dos mila vint e tres")
        self.assertEqual(nice_year(self.test_date, "oc", bc=True), "dos mila vint e tres a.C.")
        # "e" survives after hundreds: "mila cent cinc"
        self.assertEqual(nice_year(datetime(1105, 1, 1), "oc"), "mila cent cinc")
        self.assertEqual(nice_year(datetime(2018, 1, 1), "oc"), "dos mila dètz-e-uèch")

    def test_nice_weekday_oc(self):
        self.assertEqual(nice_weekday(self.test_date, "oc"), "diluns")

    def test_nice_month_oc(self):
        self.assertEqual(nice_month(self.test_date, "oc"), "junh")

    def test_nice_day_oc(self):
        self.assertEqual(nice_day(self.test_date, "oc", date_format='DMY'), "5 junh")
        self.assertEqual(nice_day(self.test_date, "oc", date_format='MDY'), "junh 5")
        self.assertEqual(nice_day(self.test_date, "oc", include_month=False), "5")

    def test_nice_date_oc(self):
        self.assertEqual(nice_date(self.test_date, "oc", self.test_now), "uèi")
        future_date = datetime(2023, 6, 6)
        self.assertEqual(nice_date(future_date, "oc", self.test_now), "deman")
        past_date = datetime(2023, 6, 4)
        self.assertEqual(nice_date(past_date, "oc", self.test_now), "ièr")

    def test_nice_date_oc_full_forms(self):
        # "de" before the year, not a comma; lowercase month names
        self.assertEqual(nice_date(datetime(2023, 6, 20), "oc"),
                         "dimars, vint de junh de dos mila vint e tres")
        # same month, different year: the month still names the day
        self.assertEqual(nice_date(datetime(2024, 6, 20), "oc", self.test_now),
                         "dijòus, vint de junh de dos mila vint e quatre")
        # different month, same year: month part, no year
        self.assertEqual(nice_date(datetime(2023, 8, 20), "oc", self.test_now),
                         "dimenge, vint d'agost")
        # vowel-initial months take "d'" (abril, agost, octòbre)
        self.assertEqual(nice_date(datetime(2024, 4, 20), "oc"),
                         "dissabte, vint d'abril de dos mila vint e quatre")
        self.assertEqual(nice_date(datetime(2023, 10, 20), "oc"),
                         "divendres, vint d'octòbre de dos mila vint e tres")
        # consonant-initial months keep "de"
        self.assertEqual(nice_date(datetime(2023, 7, 20), "oc"),
                         "dijòus, vint de julhet de dos mila vint e tres")
        # same month, different year: the month names the day of the year
        self.assertEqual(nice_date(datetime(2019, 6, 20), "oc", datetime(2018, 6, 15)),
                         "dijòus, vint de junh de dos mila dètz-e-nòu")

    def test_nice_time_oc(self):
        self.assertEqual(nice_time(self.test_date, "oc", speech=True, use_24hour=True),
                         "dètz-e-sèt oras trenta")
        self.assertEqual(nice_time(self.test_date, "oc", speech=True, use_24hour=False),
                         "cinc oras e mièja")
        self.assertEqual(nice_time(self.test_date, "oc", speech=False, use_24hour=True), "17:30")
        self.assertEqual(nice_time(self.test_date, "oc", speech=False, use_24hour=False), "5:30")

    def test_nice_time_idioms(self):
        # quarter past: "una ora e un quart"
        self.assertEqual(nice_time(datetime(2023, 6, 5, 13, 15), "oc"), "una ora e un quart")
        # quarter to names the next hour: 1:45 -> "doas oras manca un quart"
        self.assertEqual(nice_time(datetime(2023, 6, 5, 1, 45), "oc"),
                         "doas oras manca un quart")
        # noon and midnight
        self.assertEqual(nice_time(datetime(2023, 6, 5, 12, 0), "oc"), "miègjorn")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 0, 0), "oc"), "mièjanuèch")

    def test_nice_time_noon_midnight_24h(self):
        # 24-hour speech names noon and midnight too, never "zèro oras"
        self.assertEqual(nice_time(datetime(2023, 6, 5, 0, 0), "oc", use_24hour=True),
                         "mièjanuèch")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 12, 0), "oc", use_24hour=True),
                         "miègjorn")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 0, 30), "oc", use_24hour=True),
                         "mièjanuèch e mièg")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 12, 30), "oc", use_24hour=True),
                         "miègjorn e mièg")
        # odd minutes at noon/midnight still speak as numbers
        self.assertEqual(nice_time(datetime(2023, 6, 5, 12, 7), "oc", use_24hour=True),
                         "miègjorn e sèt")
        # other hours keep the ordinary form
        self.assertEqual(nice_time(datetime(2023, 6, 5, 9, 30), "oc", use_24hour=True),
                         "nòu oras trenta")

    def test_nice_time_half_idiom(self):
        # "e mièg" only at noon and midnight; elsewhere "e mièja"
        self.assertEqual(nice_time(datetime(2023, 6, 5, 0, 30), "oc"), "mièjanuèch e mièg")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 12, 30), "oc"), "miègjorn e mièg")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 17, 30), "oc"), "cinc oras e mièja")

    def test_nice_time_ampm(self):
        self.assertEqual(nice_time(datetime(2023, 6, 5, 9, 5), "oc", use_ampm=True),
                         "nòu oras e cinc del matin")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 15, 0), "oc", use_ampm=True),
                         "tres oras de l'après-miègjorn")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 20, 0), "oc", use_ampm=True),
                         "uèch oras del ser")
        self.assertEqual(nice_time(datetime(2023, 6, 5, 23, 0), "oc", use_ampm=True),
                         "onze oras de la nuèch")


if __name__ == '__main__':
    unittest.main()
