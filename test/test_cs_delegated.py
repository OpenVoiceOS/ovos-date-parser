"""The Czech clock and year after the retirement of dates_cs.py. Expected
words are typed from the Czech number names, not read from the code."""
import importlib.util
import unittest
from datetime import datetime

from ovos_date_parser import nice_date, nice_time, nice_year

LANGS = ("cs", "cs-CZ", "CS", "cs_cz")

# (hour, minute, use_24hour, use_ampm, text)
CLOCK = (
    # minute classes, 12-hour
    (3, 0, False, False, "tři hodin"),
    (3, 1, False, False, "tři oh jedna"),
    (3, 9, False, False, "tři oh devět"),
    (3, 10, False, False, "tři deset"),
    (3, 15, False, False, "čtvrt po tři"),
    (3, 19, False, False, "tři devatenáct"),
    (3, 20, False, False, "tři dvacet"),
    (3, 21, False, False, "tři dvacet jedna"),
    (3, 30, False, False, "půl po tři"),
    (3, 37, False, False, "tři třicet sedm"),
    (3, 40, False, False, "tři čtyřicet"),
    (3, 45, False, False, "třičtvrtě na čtyři"),
    (3, 52, False, False, "tři padesát dva"),
    (3, 59, False, False, "tři padesát devět"),
    # hours 0, 1, 2, 12, 13, 14, 12-hour
    (0, 0, False, False, "půlnoc"),
    (12, 0, False, False, "poledne"),
    (1, 0, False, False, "jedna hodin"),
    (13, 0, False, False, "jedna hodin"),
    (0, 5, False, False, "dvanáct oh pět"),
    (12, 10, False, False, "dvanáct deset"),
    (13, 25, False, False, "jedna dvacet pět"),
    (2, 25, False, False, "dva dvacet pět"),
    (14, 25, False, False, "dva dvacet pět"),
    (11, 45, False, False, "třičtvrtě na dvanáct"),
    (23, 45, False, False, "třičtvrtě na dvanáct"),
    # 24-hour
    (0, 0, True, False, "nula nula sto"),
    (1, 0, True, False, "nula jedna sto"),
    (0, 5, True, False, "nula nula nula pět"),
    (0, 11, True, False, "nula nula jedenáct"),
    (9, 30, True, False, "nula devět třicet"),
    (10, 0, True, False, "deset sto"),
    (10, 1, True, False, "deset nula jedna"),
    (12, 0, True, False, "dvanáct sto"),
    (13, 0, True, False, "třináct sto"),
    (13, 15, True, False, "třináct patnáct"),
    (13, 21, True, False, "třináct dvacet jedna"),
    (21, 1, True, False, "dvacet jedna nula jedna"),
    (22, 10, True, False, "dvacet dva deset"),
    (23, 59, True, False, "dvacet tři padesát devět"),
    # 12-hour with a.m. and p.m., and the boundary at 12:00
    (0, 0, False, True, "půlnoc"),
    (12, 0, False, True, "poledne"),
    (1, 0, False, True, "jedna a.m."),
    (13, 0, False, True, "jedna p.m."),
    (0, 30, False, True, "půl po dvanáct a.m."),
    (11, 10, False, True, "jedenáct deset a.m."),
    (11, 59, False, True, "jedenáct padesát devět a.m."),
    (12, 1, False, True, "dvanáct oh jedna p.m."),
    (12, 10, False, True, "dvanáct deset p.m."),
    (14, 20, False, True, "dva dvacet p.m."),
    (23, 45, False, True, "třičtvrtě na dvanáct p.m."),
)

YEARS = {
    1: "jedna",
    1000: "tisíc",
    1999: "tisíc devět set devadesát devět",
    2000: "dva tisíce",
    2024: "dva tisíce dvacet čtyři",
    9999: "devět tisíc devět set devadesát devět",
}


class TestCzechClockTable(unittest.TestCase):

    def test_clock(self):
        rows = 0
        for lang in LANGS:
            for hour, minute, h24, ampm, text in CLOCK:
                with self.subTest(lang=lang, hour=hour, minute=minute,
                                  h24=h24, ampm=ampm):
                    self.assertEqual(
                        nice_time(datetime(2024, 3, 5, hour, minute), lang,
                                  True, h24, ampm), text)
                rows += 1
        self.assertEqual(rows, 4 * len(CLOCK))

    def test_display(self):
        dt = datetime(2024, 3, 5, 14, 1)
        self.assertEqual(nice_time(dt, "cs", False, True), "14:01")
        self.assertEqual(nice_time(dt, "cs", False, False, True), "2:01 PM")


class TestCzechYearTable(unittest.TestCase):

    def test_year(self):
        for lang in LANGS:
            for year, text in YEARS.items():
                dt = datetime(year, 6, 1)
                self.assertEqual(nice_year(dt, lang), text)
                self.assertEqual(nice_year(dt, lang, True), text + " př. n. l.")

    def test_year_in_date(self):
        self.assertEqual(nice_date(datetime(2024, 6, 1), "cs", None, False),
                         "prvního června dva tisíce dvacet čtyři")


class TestCzechModuleGone(unittest.TestCase):

    def test_module_is_gone(self):
        self.assertIsNone(importlib.util.find_spec("ovos_date_parser.dates_cs"))


if __name__ == "__main__":
    unittest.main()
