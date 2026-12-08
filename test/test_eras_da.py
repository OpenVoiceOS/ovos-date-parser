"""Natural-language tests for Danish era/epoch extraction.

Same epoch definitions as test_eras_en.py (cited in
ovos_date_parser/eras.py); the phrasing under test is Danish:
"f.Kr./e.Kr." (før/efter Kristus, Retskrivningsordbogen), "før/efter vor
tidsregning" (the secular form), "anno 1660" (the everyday Danish way to
name a year), "år før nu"/BP (radiocarbon), and the Danish
punctuation-ordinal convention ("3. århundrede").
"""
import unittest
from datetime import date, datetime, timezone

from ovos_date_parser import AstroDate
from ovos_date_parser.eras_da import extract_era_date_da


def d(text):
    out = extract_era_date_da(text)
    return out and out[0]


def remainder(text):
    out = extract_era_date_da(text)
    return out and out[1]


class TestFoerKristus(unittest.TestCase):
    def test_abbreviations(self):
        self.assertEqual(d("44 f.Kr."), AstroDate(-43))
        self.assertEqual(d("44 f. Kr."), AstroDate(-43))
        self.assertEqual(d("1 f.Kr."), AstroDate(0))
        self.assertEqual(d("500 f.v.t."), AstroDate(-499))

    def test_spelled_out(self):
        self.assertEqual(d("44 før Kristus"), AstroDate(-43))
        self.assertEqual(d("44 før Kristi fødsel"), AstroDate(-43))
        self.assertEqual(d("500 før vor tidsregning"), AstroDate(-499))
        self.assertEqual(d("fireogfyrre f.Kr."), AstroDate(-43))
        self.assertEqual(d("to tusind f.Kr."), AstroDate(-1999))

    def test_sentences(self):
        self.assertEqual(d("julius cæsar blev myrdet 44 f.Kr."),
                         AstroDate(-43))
        self.assertEqual(remainder("julius cæsar blev myrdet 44 f.Kr."),
                         "julius cæsar blev myrdet")
        self.assertEqual(d("rom blev grundlagt 753 f.Kr."), AstroDate(-752))
        self.assertEqual(d("i år 44 f.Kr."), AstroDate(-43))


class TestEfterKristus(unittest.TestCase):
    def test_abbreviations(self):
        self.assertEqual(d("500 e.Kr."), date(500, 1, 1))
        self.assertEqual(d("500 e. Kr."), date(500, 1, 1))
        self.assertEqual(d("500 e.v.t."), date(500, 1, 1))

    def test_spelled_out(self):
        self.assertEqual(d("79 efter Kristus"), date(79, 1, 1))
        self.assertEqual(d("500 efter vor tidsregning"), date(500, 1, 1))

    def test_anno(self):
        self.assertEqual(d("anno 1660"), date(1660, 1, 1))
        self.assertEqual(d("anno domini 800"), date(800, 1, 1))

    def test_sentences(self):
        self.assertEqual(d("pompeji blev ødelagt 79 e.Kr."), date(79, 1, 1))
        self.assertEqual(remainder("pompeji blev ødelagt 79 e.Kr."),
                         "pompeji blev ødelagt")

    def test_evt_is_not_an_era(self):
        # "evt." means "eventuelt" in Danish and must never read as an era.
        self.assertIsNone(extract_era_date_da("vi ses kl 5 evt."))
        self.assertIsNone(extract_era_date_da("500 evt."))


class TestDybtAar(unittest.TestCase):
    def test_bare_year_out_of_range(self):
        self.assertEqual(d("i året 12000"), AstroDate(12000))
        self.assertEqual(d("året 100000"), AstroDate(100000))

    def test_representable_year_falls_through(self):
        self.assertIsNone(extract_era_date_da("i året 1996"))
        self.assertIsNone(extract_era_date_da("i år 2025"))


class TestAarFoerNu(unittest.TestCase):
    def test_bp(self):
        self.assertEqual(d("100 år før nu"), date(1850, 1, 1))
        self.assertEqual(d("2000 år før nu"), AstroDate(-50))
        self.assertEqual(d("10000 BP"), AstroDate(-8050))
        self.assertEqual(d("14000 b.p."), AstroDate(-12050))

    def test_sentences(self):
        self.assertEqual(d("prøven blev dateret til 12000 år før nu"),
                         AstroDate(-10050))


class TestFasteEpoker(unittest.TestCase):
    def test_unix(self):
        self.assertEqual(d("unixtid 0"),
                         datetime(1970, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(d("unix-tidsstempel 1000000000").date(),
                         date(2001, 9, 9))

    def test_juliansk_dag(self):
        self.assertEqual(d("juliansk dag 2451545"), date(2000, 1, 1))
        self.assertEqual(d("juliansk dato 2440588"), date(1970, 1, 1))
        jd0 = d("juliansk dag 0")
        self.assertEqual((jd0.year, jd0.month, jd0.day), (-4713, 11, 24))

    def test_anno_mundi(self):
        self.assertEqual(d("anno mundi 5786"), date(2025, 9, 23))


class TestAarhundredeAartusinde(unittest.TestCase):
    def test_aarhundrede(self):
        self.assertEqual(d("3. århundrede f.Kr.").year, -299)
        self.assertEqual(d("1. århundrede f.Kr."), AstroDate(-99, 1, 1))
        self.assertEqual(d("rom voksede i det 3. århundrede f.Kr.").year,
                         -299)

    def test_aartusinde(self):
        self.assertEqual(d("2. årtusinde f.Kr.").year, -1999)
        self.assertEqual(d("skriften opstod i det 4. årtusinde f.Kr.").year,
                         -3999)


class TestFlertydighedsVaern(unittest.TestCase):
    def test_plain_dates_do_not_trigger(self):
        for text in ("i morgen klokken 8", "fredag", "5. marts",
                     "om 3 dage", "her er ingen dato", "i år", ""):
            self.assertIsNone(extract_era_date_da(text))

    def test_garbage_never_raises(self):
        for text in ("f.Kr.", "e.Kr.", "bp", "i året",
                     "århundrede f.Kr.", "999999999999999999 f.Kr."):
            extract_era_date_da(text)  # must not raise

    def test_extremes(self):
        self.assertEqual(extract_era_date_da("0 f.Kr.")[0], date(1, 1, 1))
        self.assertEqual(d("999999999 f.Kr."), AstroDate(-999999998))


if __name__ == "__main__":
    unittest.main()
