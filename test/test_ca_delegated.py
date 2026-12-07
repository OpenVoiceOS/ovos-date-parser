"""The Catalan clock after the retirement of dates_ca.py. Expected words are
typed from the Catalan number names and clock registers, not read from the
code."""
import importlib.util
import unittest
from datetime import datetime

from ovos_date_parser import TimeVariantCA, nice_time

LANGS = ("ca", "ca-ES", "CA", "ca_es")
MINUTES = ("un", "dos", "tres", "quatre", "cinc", "sis", "set", "vuit", "nou",
           "deu", "onze", "dotze", "tretze", "catorze")

# (hour, minute, use_24hour, use_ampm, text) of the default watch register
WATCH = [
    # every minute that chronologia writes, 12-hour, with and without period
    *((3, m, False, False, f"les tres i {word}")
      for m, word in enumerate(MINUTES, 1)),
    *((15, m, False, True, f"les tres i {word} de la tarda")
      for m, word in enumerate(MINUTES, 1)),
    *((8, m, False, True, f"les vuit i {word} del matí")
      for m, word in enumerate(MINUTES, 1)),
    # hours 1 and 2 are feminine, 12 and 0 read "dotze"
    (1, 5, False, False, "la una i cinc"),
    (13, 5, False, False, "la una i cinc"),
    (2, 7, False, False, "les dues i set"),
    (14, 7, False, False, "les dues i set"),
    (0, 10, False, False, "les dotze i deu"),
    (12, 10, False, False, "les dotze i deu"),
    # whole hours and the minutes 15 to 59
    (0, 0, False, False, "les dotze en punt"),
    (12, 0, False, False, "les dotze en punt"),
    (3, 0, False, False, "les tres en punt"),
    (3, 15, False, False, "les tres i quinze"),
    (3, 21, False, False, "les tres i vint-i-un"),
    (3, 30, False, False, "les tres i trenta"),
    (3, 45, False, False, "les tres i quaranta-cinc"),
    (3, 59, False, False, "les tres i cinquanta-nou"),
    # the day periods and their boundaries
    (0, 0, False, True, "les dotze en punt de la nit"),
    (0, 5, False, True, "les dotze i cinc de la nit"),
    (1, 5, False, True, "la una i cinc de la matinada"),
    (5, 14, False, True, "les cinc i catorze de la matinada"),
    (6, 1, False, True, "les sis i un del matí"),
    (11, 14, False, True, "les onze i catorze del matí"),
    (11, 59, False, True, "les onze i cinquanta-nou del matí"),
    (12, 0, False, True, "les dotze en punt del migdia"),
    (12, 1, False, True, "les dotze i un del migdia"),
    (12, 59, False, True, "les dotze i cinquanta-nou del migdia"),
    (13, 5, False, True, "la una i cinc de la tarda"),
    (14, 5, False, True, "les dues i cinc de la tarda"),
    (18, 10, False, True, "les sis i deu de la tarda"),
    (19, 3, False, True, "les set i tres del vespre"),
    (20, 14, False, True, "les vuit i catorze del vespre"),
    (21, 5, False, True, "les nou i cinc de la nit"),
    (22, 5, False, True, "les deu i cinc de la nit"),
    (23, 2, False, True, "les onze i dos de la nit"),
    # 24-hour
    (0, 0, True, False, "les zero"),
    (1, 0, True, False, "la una"),
    (2, 5, True, False, "les dues i cinc"),
    (12, 0, True, False, "les dotze"),
    (13, 15, True, False, "les tretze i quinze"),
    (21, 1, True, False, "les vint-i-una i un"),
    (22, 30, True, False, "les vint-i-dues i trenta"),
    (23, 59, True, False, "les vint-i-tres i cinquanta-nou"),
]

# (variant, hour, minute, text)
REGISTERS = (
    (TimeVariantCA.BELL, 9, 0, "les nou en punt del matí"),
    (TimeVariantCA.BELL, 9, 5, "les nou i cinc minuts del matí"),
    (TimeVariantCA.BELL, 9, 7, "mig quart de deu del matí"),
    (TimeVariantCA.BELL, 9, 15, "un quart de deu del matí"),
    (TimeVariantCA.BELL, 9, 16, "un quart i un minut de deu del matí"),
    (TimeVariantCA.BELL, 9, 20, "un quart i cinc minuts de deu del matí"),
    (TimeVariantCA.BELL, 9, 22, "un quart i mig de deu del matí"),
    (TimeVariantCA.BELL, 9, 30, "dos quarts de deu del matí"),
    (TimeVariantCA.BELL, 9, 45, "tres quarts de deu del matí"),
    (TimeVariantCA.BELL, 16, 15, "un quart de cinc de la tarda"),
    (TimeVariantCA.BELL, 12, 15, "un quart d'una de la tarda"),
    (TimeVariantCA.BELL, 13, 30, "dos quarts de dues de la tarda"),
    (TimeVariantCA.BELL, 11, 45, "tres quarts de dotze del migdia"),
    (TimeVariantCA.BELL, 1, 0, "la una en punt de la matinada"),
    (TimeVariantCA.FULL_BELL, 9, 0, "les nou en punt del matí"),
    (TimeVariantCA.FULL_BELL, 9, 3, "les nou tocades del matí"),
    (TimeVariantCA.FULL_BELL, 1, 3, "la una tocada de la matinada"),
    (TimeVariantCA.FULL_BELL, 9, 10, "mig quart passat de deu del matí"),
    (TimeVariantCA.FULL_BELL, 9, 15, "un quart de deu del matí"),
    (TimeVariantCA.FULL_BELL, 9, 30, "dos quarts de deu del matí"),
    (TimeVariantCA.FULL_BELL, 9, 45, "tres quarts de deu del matí"),
    (TimeVariantCA.FULL_BELL, 9, 59, "les deu del matí"),
    (TimeVariantCA.SPANISH_LIKE, 1, 0, "la una"),
    (TimeVariantCA.SPANISH_LIKE, 12, 0, "les dotze"),
    (TimeVariantCA.SPANISH_LIKE, 4, 10, "les quatre i deu"),
    (TimeVariantCA.SPANISH_LIKE, 4, 15, "les quatre i quart"),
    (TimeVariantCA.SPANISH_LIKE, 4, 30, "les quatre i mitja"),
    (TimeVariantCA.SPANISH_LIKE, 4, 45, "les cinc menys quart"),
    (TimeVariantCA.SPANISH_LIKE, 4, 50, "les cinc menys deu"),
)


class TestCatalanClockTable(unittest.TestCase):

    def test_watch(self):
        rows = 0
        for lang in LANGS:
            for hour, minute, h24, ampm, text in WATCH:
                with self.subTest(lang=lang, hour=hour, minute=minute,
                                  h24=h24, ampm=ampm):
                    self.assertEqual(
                        nice_time(datetime(2024, 3, 5, hour, minute), lang,
                                  True, h24, ampm), text)
                rows += 1
        self.assertEqual(rows, 4 * len(WATCH))

    def test_registers(self):
        for lang in LANGS:
            for variant, hour, minute, text in REGISTERS:
                with self.subTest(lang=lang, variant=variant, hour=hour,
                                  minute=minute):
                    self.assertEqual(
                        nice_time(datetime(2024, 3, 5, hour, minute), lang,
                                  variant=variant), text)

    def test_variant_names(self):
        dt = datetime(2024, 3, 5, 9, 15)
        self.assertEqual(nice_time(dt, "ca", variant="quarts"),
                         "un quart de deu del matí")
        self.assertEqual(nice_time(dt, "ca", variant="standard"),
                         "les nou i quart")
        self.assertEqual(nice_time(dt, "ca", variant="FULL_BELL"),
                         "un quart de deu del matí")
        self.assertEqual(nice_time(dt, "ca", variant="unknown"),
                         "les nou i quinze")

    def test_display(self):
        dt = datetime(2024, 3, 5, 14, 1)
        self.assertEqual(nice_time(dt, "ca", False, True), "14:01")


HOURS = ("les dotze", "la una", "les dues", "les tres", "les quatre",
         "les cinc", "les sis", "les set", "les vuit", "les nou", "les deu",
         "les onze")
PERIODS = ("de la nit",) + ("de la matinada",) * 5 + ("del matí",) * 6 + (
    "del migdia",) + ("de la tarda",) * 6 + ("del vespre",) * 2 + (
    "de la nit",) * 3


class TestCatalanEveryHour(unittest.TestCase):

    def test_minutes_1_to_14_every_hour(self):
        self.assertEqual(len(PERIODS), 24)
        for lang in LANGS:
            for hour in range(24):
                for minute, word in enumerate(MINUTES, 1):
                    text = f"{HOURS[hour % 12]} i {word}"
                    dt = datetime(2024, 3, 5, hour, minute)
                    with self.subTest(lang=lang, hour=hour, minute=minute):
                        self.assertEqual(nice_time(dt, lang), text)
                        self.assertEqual(nice_time(dt, lang, use_ampm=True),
                                         f"{text} {PERIODS[hour]}")


class TestCatalanModuleGone(unittest.TestCase):

    def test_module_is_gone(self):
        self.assertIsNone(importlib.util.find_spec("ovos_date_parser.dates_ca"))


if __name__ == "__main__":
    unittest.main()
