"""Natural-sentence tests for Aragonese (an) date formatting.

These exercise the formatters the way a skill actually uses them: composed
into full Aragonese sentences with surrounding words, punctuation and casing,
rather than isolated word<->value anchors.

Every expected string is built only from reference-verified Aragonese forms:
- weekdays: Biquipedia "Nombre d'os días d'a semana"/"Semana"; Wiktionary "luns"
    luns, martes, miercres, chueves, viernes, sabado, dominche
- months: Biquipedia "Mes" and Unicode CLDR an
    chinero, febrero, marzo, abril, mayo, chunyo, chuliol, agosto,
    setiembre, octubre, noviembre, aviento
- lowercase names: Ortografía de l'aragonés 9.6 a), "mierques, abril"
- no "y" after "mil": Juanpabl's test in ovos-date-parser #292, "dos mil
    vinte"
- carrier words: "Hue" (today), "ye" (is, 3rd person singular) — attested
    Aragonese, used only to place the verified date inside a real sentence.

The date connector "de" elides to "d'" before a vowel-initial month.
"""
import unittest
from datetime import datetime

from ovos_date_parser import nice_date, nice_weekday, nice_month, nice_year, nice_day

# 2018-06-04 is a Monday, so the whole week is 2018-06-04 .. 2018-06-10
WEEK = {
    "luns": datetime(2018, 6, 4),
    "martes": datetime(2018, 6, 5),
    "miercres": datetime(2018, 6, 6),
    "chueves": datetime(2018, 6, 7),
    "viernes": datetime(2018, 6, 8),
    "sabado": datetime(2018, 6, 9),
    "dominche": datetime(2018, 6, 10),
}
# first of each month in 2019
MONTH_FIRST = {
    "chinero": datetime(2019, 1, 1),
    "febrero": datetime(2019, 2, 1),
    "marzo": datetime(2019, 3, 1),
    "abril": datetime(2019, 4, 1),
    "mayo": datetime(2019, 5, 1),
    "chunyo": datetime(2019, 6, 1),
    "chuliol": datetime(2019, 7, 1),
    "agosto": datetime(2019, 8, 1),
    "setiembre": datetime(2019, 9, 1),
    "octubre": datetime(2019, 10, 1),
    "noviembre": datetime(2019, 11, 1),
    "aviento": datetime(2019, 12, 1),
}
# months whose name starts with a vowel take the elided "d'" connector
_VOWEL_MONTHS = {"abril", "agosto", "octubre", "aviento"}


class TestAragoneseWeekdaySentences(unittest.TestCase):
    """Every weekday spoken inside 'Hue ye ...' (Today is ...)."""

    def test_each_weekday_in_sentence(self):
        for name, dt in WEEK.items():
            sentence = f"Hue ye {nice_weekday(dt, 'an')}."
            self.assertEqual(sentence, f"Hue ye {name}.")

    def test_weekday_lowercased_mid_sentence(self):
        # a skill may lowercase the weekday when it is not sentence-initial
        dt = WEEK["miercres"]
        sentence = f"Nos veyemos o {nice_weekday(dt, 'an').lower()} que viene."
        self.assertEqual(sentence, "Nos veyemos o miercres que viene.")


class TestAragoneseFullDateSentences(unittest.TestCase):
    """The complete date spoken as a natural clause."""

    def test_full_date_with_weekday(self):
        sentence = f"L'acto ye o {nice_date(WEEK['martes'], 'an')}."
        self.assertEqual(
            sentence,
            "L'acto ye o martes, cinco de chunyo de dos mil deciueito.")

    def test_full_date_without_weekday(self):
        dt = MONTH_FIRST["chinero"]
        sentence = f"Naixió o {nice_date(dt, 'an', include_weekday=False)}."
        self.assertEqual(sentence, "Naixió o un de chinero de dos mil decinueu.")

    def test_relative_same_month_shortens(self):
        now = datetime(2018, 6, 1)
        dt = datetime(2018, 6, 5)
        sentence = f"Ye ta {nice_date(dt, 'an', now=now)}."
        self.assertEqual(sentence, "Ye ta martes, cinco.")

    def test_every_month_first_in_sentence(self):
        for month, dt in MONTH_FIRST.items():
            clause = nice_date(dt, "an", include_weekday=False)
            sentence = f"O mes prencipia o {clause}."
            connector = f"d'{month} de" if month in _VOWEL_MONTHS else f"de {month} de"
            self.assertIn(connector, sentence)
            self.assertTrue(sentence.endswith("."))


class TestAragoneseDayAndYearSentences(unittest.TestCase):

    def test_nice_day_in_sentence(self):
        dt = datetime(2019, 8, 15)
        sentence = f"A fiesta ye o {nice_day(dt, 'an')}."
        self.assertEqual(sentence, "A fiesta ye o 15 d'agosto.")

    def test_vowel_month_elides_connector(self):
        # "de" -> "d'" before a vowel-initial month, no space
        for month in ("abril", "agosto", "octubre"):
            clause = nice_date(MONTH_FIRST[month], "an", include_weekday=False)
            self.assertIn(f"d'{month}", clause)

    def test_year_in_sentence(self):
        dt = datetime(2020, 1, 1)
        sentence = f"Estamos en l'anyo {nice_year(dt, 'an')}."
        self.assertEqual(sentence, "Estamos en l'anyo dos mil vinte.")

    def test_bc_year_in_sentence(self):
        dt = datetime(44, 3, 15)
        sentence = f"Chulio César morió en {nice_year(dt, 'an', bc=True)}."
        self.assertEqual(sentence, "Chulio César morió en cuaranta y cuatre a.C..")
        self.assertIn(" a.C.", sentence)


class TestAragoneseEdgeCasesInContext(unittest.TestCase):

    def test_leap_day_sentence(self):
        dt = datetime(2020, 2, 29)
        sentence = f"O {nice_date(dt, 'an', include_weekday=False)} ye bisiesto."
        # nice_date pronounces the day number ("vintinueu" = 29)
        self.assertEqual(
            sentence, "O vintinueu de febrero de dos mil vinte ye bisiesto.")

    def test_lang_code_variants_route(self):
        for code in ("an", "an-ES", "AN", "an-es"):
            self.assertEqual(nice_weekday(datetime(2018, 6, 5), code), "martes")

    def test_casing_upper_and_strip(self):
        dt = datetime(2018, 6, 5)
        loud = f"  hue ye {nice_weekday(dt, 'an')}!  ".strip().upper()
        self.assertEqual(loud, "HUE YE MARTES!")

    def test_malformed_input_raises(self):
        for bad in (None, "cinco de chunio", 20180605, [], {}, 3.14):
            with self.assertRaises((AttributeError, TypeError, KeyError)):
                nice_date(bad, "an")

    def test_cross_language_uses_aragonese_not_neighbours(self):
        # Aragonese-specific spellings, never the Castilian or Frisian ones
        self.assertEqual(nice_weekday(WEEK["miercres"], "an"), "miercres")
        self.assertNotEqual(nice_weekday(WEEK["miercres"], "an"), "Miércoles")  # es
        self.assertNotEqual(nice_weekday(WEEK["miercres"], "an"), "Woansdei")   # fy
        self.assertEqual(nice_month(MONTH_FIRST["aviento"], "an"), "aviento")
        self.assertNotEqual(nice_month(MONTH_FIRST["aviento"], "an"), "Diciembre")  # es
        self.assertNotEqual(nice_month(MONTH_FIRST["aviento"], "an"), "Desimber")   # fy
        self.assertEqual(nice_month(MONTH_FIRST["chinero"], "an"), "chinero")
        self.assertNotEqual(nice_month(MONTH_FIRST["chinero"], "an"), "Enero")      # es


if __name__ == "__main__":
    unittest.main()
