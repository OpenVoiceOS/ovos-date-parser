import unittest
from datetime import datetime, timedelta

from ovos_date_parser import (
    nice_year, nice_weekday, nice_month, nice_day, nice_date,
    nice_time, nice_date_time,
)

# A Tuesday
REF = datetime(2018, 6, 5)


class TestAragoneseAnchors(unittest.TestCase):
    """Biquipedia "Nombre d'os días d'a semana", "Mes" and CLDR an, in
    lowercase (Ortografía de l'aragonés 9.6 a))."""

    def test_weekdays(self):
        expected = ["luns", "martes", "miercres", "chueves",
                    "viernes", "sabado", "dominche"]
        for i, name in enumerate(expected):
            # 2018-06-04 is a Monday
            self.assertEqual(nice_weekday(datetime(2018, 6, 4 + i), "an"), name)

    def test_months(self):
        expected = {
            1: "chinero", 2: "febrero", 3: "marzo", 4: "abril",
            5: "mayo", 6: "chunyo", 7: "chuliol", 8: "agosto",
            9: "setiembre", 10: "octubre", 11: "noviembre", 12: "aviento",
        }
        for m, name in expected.items():
            self.assertEqual(nice_month(datetime(2018, m, 1), "an"), name)

    def test_full_date(self):
        # weekday, day "de" month "de" year
        out = nice_date(datetime(2018, 6, 5), "an")
        self.assertTrue(out.startswith("martes,"))
        self.assertIn("de chunyo de", out)

    def test_date_connector_elision(self):
        # "de" elides to "d'" before a vowel-initial month, else stays "de"
        self.assertIn("d'abril", nice_date(datetime(2018, 4, 2), "an"))
        self.assertIn("d'agosto", nice_date(datetime(2018, 8, 2), "an"))
        self.assertIn("d'octubre", nice_date(datetime(2018, 10, 2), "an"))
        self.assertIn("de chinero", nice_date(datetime(2018, 1, 2), "an"))
        self.assertIn("d'aviento", nice_date(datetime(2018, 12, 2), "an"))
        # the connector before the year is always "de"
        self.assertNotIn("d'2018", nice_date(datetime(2018, 4, 2), "an"))

    def test_date_relative_now_drops_same_year(self):
        now = datetime(2018, 6, 1)
        out = nice_date(datetime(2018, 6, 5), "an", now=now)
        # same month and year -> just weekday + day
        self.assertEqual(out, "martes, cinco")


class TestAragoneseClock(unittest.TestCase):
    """Gobierno de Aragón, "El aragonés en el aula 1", p. 67, for the whole
    hour and the minutes 10, 15, 30, 40 and 45; the legacy text for the hour
    1 and the other minutes, which no source reads."""

    def _t(self, h, m):
        return nice_time(datetime(2018, 1, 1, h, m), "an")

    def test_on_the_hour(self):
        self.assertEqual(self._t(1, 0), "Ye la una")
        self.assertEqual(self._t(2, 0), "as dos oradas")
        self.assertEqual(self._t(3, 0), "as tres oradas")

    def test_half_past_counts_to_next(self):
        self.assertEqual(self._t(4, 30), "meya ta as cinco")
        self.assertEqual(self._t(7, 30), "meya ta as ueito")

    def test_quarters(self):
        self.assertEqual(self._t(4, 15), "o cuarto d'as cuatro")
        self.assertEqual(self._t(4, 45), "o cuarto ta as cinco")

    def test_loose_minutes(self):
        self.assertEqual(self._t(4, 10), "diez d'as cuatro")
        self.assertEqual(self._t(4, 50), "Son las cinco menos diez")

    def test_wraparound_to_one_and_twelve(self):
        self.assertEqual(self._t(11, 45), "o cuarto ta as doce")
        self.assertEqual(self._t(12, 45), "Son los tres cuartos pa las una")

    def test_display_form(self):
        self.assertEqual(
            nice_time(datetime(2018, 1, 1, 4, 30), "an", speech=False), "4:30")

    def test_date_time_combines(self):
        out = nice_date_time(datetime(2018, 6, 5, 4, 30), "an")
        self.assertIn(", meya ta as cinco", out)
        self.assertIn("de chunyo", out)

    def test_bad_time_input_raises(self):
        for bad in (None, "nope", 123):
            with self.assertRaises((AttributeError, TypeError)):
                nice_time(bad, "an")


class TestAragoneseAdversarial(unittest.TestCase):

    def test_bad_input_raises(self):
        for bad in (None, "not a date", 12345, [], {}):
            with self.assertRaises((AttributeError, TypeError, KeyError)):
                nice_weekday(bad, "an")

    def test_lang_code_variants_route(self):
        for code in ("an", "an-ES", "AN"):
            self.assertEqual(nice_weekday(REF, code), "martes")

    def test_leap_day(self):
        self.assertEqual(nice_month(datetime(2020, 2, 29), "an"), "febrero")
        self.assertEqual(nice_day(datetime(2020, 2, 29), "an"), "29 de febrero")

    def test_bc_year(self):
        self.assertTrue(nice_year(datetime(44, 3, 15), "an", bc=True).endswith("a.C."))

    def test_full_year_date_sweep_never_crashes(self):
        dt = datetime(2019, 1, 1)
        seen = 0
        while dt.year == 2019:
            out = nice_date(dt, "an")
            self.assertTrue(out)
            self.assertRegex(out, r",")  # weekday prefix + comma
            seen += 1
            dt = dt + timedelta(days=1)
        self.assertEqual(seen, 365)


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------------------
# extract_datetime and extract_duration with lang="an"
#
# Temporal vocabulary is grounded in downloaded canonical sources:
#   ~/AgentWorkspaces/papers/linguistics/an/wiktionary_hue.html,
#   ~/AgentWorkspaces/papers/linguistics/an/glosbe_hoy.html    (hoy -> hue/güe)
#   ~/AgentWorkspaces/papers/linguistics/an/wiktionary_ahiere.html,
#   ~/AgentWorkspaces/papers/linguistics/an/glosbe_ayer.html   (ayer -> ahiere)
#   ~/AgentWorkspaces/papers/linguistics/an/glosbe_manana.html (mañana -> demá)
#   ~/AgentWorkspaces/papers/linguistics/an/glosbe_semana.html (semana)
#   ~/AgentWorkspaces/papers/linguistics/an/glosbe_proximo.html(próximo->vinient)
#   ~/AgentWorkspaces/papers/linguistics/an/glosbe_pasado.html (pasado -> pasau)
#
# The anchor is a Tuesday (2017-06-27 13:04). Past markers must resolve
# strictly backwards.
import ovos_date_parser as _odp

_ANCHOR = datetime(2017, 6, 27, 13, 4)  # Tuesday


def _dt(y, mo, d, h=0, mi=0, s=0):
    return datetime(y, mo, d, h, mi, s)


class TestAragoneseExtractRouting(unittest.TestCase):
    def test_routes_an(self):
        self.assertEqual(
            _odp.extract_datetime("manyana", "an", anchorDate=_ANCHOR)[0],
            _dt(2017, 6, 28))

    def test_routes_an_region(self):
        self.assertEqual(
            _odp.extract_datetime("ahiere", "an-ES", anchorDate=_ANCHOR)[0],
            _dt(2017, 6, 26))

    def test_duration_routes_an(self):
        dur, _rem = _odp.extract_duration("aguardar 3 horas y 20 minutos", "an")
        self.assertEqual(dur.total_seconds(), 3 * 3600 + 20 * 60)
