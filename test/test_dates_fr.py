"""French datetime extraction: natural phrasing, clock notation and edge cases.

Anchors verified against French usage (24-hour clock, "1er" for the first of
the month), not pinned from engine output.
"""
import unittest
from datetime import datetime

import pytest

from ovos_config.locale import get_default_tz as default_timezone

import ovos_date_parser as _odp

ANCHOR = datetime(2117, 9, 3, 13, 30)  # a fixed non-midnight anchor
# A whole spoken hour ("3 heures") reads on the 24-hour clock (OQLF BDL 21516),
# so it is the next 03:00; fractional forms ("trois heures et quart") keep the
# next twelve-hour reading (ruling 17).
TZ = default_timezone()


def extract(text, lang="fr", anchor=ANCHOR):
    res = _odp.extract_datetime(text, lang=lang, anchorDate=anchor)
    if res is not None and res[0] is not None and res[0].tzinfo is None:
        res = [res[0].replace(tzinfo=TZ), res[1]]
    return res


def dt(y, mo, d, h=0, mi=0):
    return datetime(y, mo, d, h, mi, tzinfo=TZ)


class TestClockNotation(unittest.TestCase):
    """The "h" hour separator is the standard French clock notation."""

    def test_bare_hour_h_suffix(self):
        self.assertEqual(extract("20h")[0], dt(2117, 9, 3, 20))

    def test_a_hour_h_suffix(self):
        self.assertEqual(extract("à 20h")[0], dt(2117, 9, 3, 20))

    def test_hour_minute_h_separator(self):
        self.assertEqual(extract("20h30")[0], dt(2117, 9, 3, 20, 30))

    def test_spelled_hours(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("à trois heures")[0].hour, 3)


class TestSpacedClockNotation(unittest.TestCase):
    """French typography puts a space before the "h" ("20 h 30"), and so does
    speech-to-text; it is the same clock as "20h30"."""

    def test_a_hour_spaced_h(self):
        self.assertEqual(extract("à 18 h")[0], dt(2117, 9, 3, 18))

    def test_bare_hour_spaced_h(self):
        self.assertEqual(extract("20 h")[0], dt(2117, 9, 3, 20))

    def test_hour_minute_spaced_h(self):
        self.assertEqual(extract("20 h 30")[0], dt(2117, 9, 3, 20, 30))

    def test_tomorrow_spaced_h(self):
        self.assertEqual(extract("demain à 20 h")[0], dt(2117, 9, 4, 20))

    def test_tomorrow_spaced_h_minutes(self):
        self.assertEqual(extract("demain à 20 h 30")[0],
                         dt(2117, 9, 4, 20, 30))

    def test_spaced_h_evening(self):
        self.assertEqual(extract("demain à 8 h du soir")[0],
                         dt(2117, 9, 4, 20))

    def test_spaced_h_morning(self):
        self.assertEqual(extract("demain à 7 h du matin")[0],
                         dt(2117, 9, 4, 7))

    def test_spaced_h_quarter(self):
        self.assertEqual(extract("demain à 9 h et quart")[0],
                         dt(2117, 9, 4, 9, 15))

    def test_spaced_h_in_sentence(self):
        date, rest = extract("rappelle-moi de sortir le chien demain à 20 h")
        self.assertEqual(date, dt(2117, 9, 4, 20))
        # words outside the date stay in the remainder as written
        self.assertEqual(rest, "rappelle-moi de sortir le chien")

    def test_spaced_h_same_as_joined(self):
        for spaced, joined in [("à 18 h", "à 18h"), ("20 h 30", "20h30"),
                               ("demain à 20 h", "demain à 20h"),
                               ("demain à 20 h", "demain à 20 heures")]:
            with self.subTest(spaced=spaced):
                self.assertEqual(extract(spaced)[0], extract(joined)[0])

    def test_spaced_h_offset(self):
        self.assertEqual(extract("dans 2 h")[0], dt(2117, 9, 3, 15, 30))

    def test_fr_ca(self):
        self.assertEqual(extract("demain à 20 h", lang="fr-ca")[0],
                         dt(2117, 9, 4, 20))

    def test_lone_h_is_not_a_time(self):
        self.assertIsNone(extract("la bombe h"))


class TestMidnightHourZero(unittest.TestCase):
    """Hour 0 is midnight on the 24-hour clock. "0 h" and "0 heures" are the
    written forms of "minuit", so each one gives the instant "minuit" gives.
    A clock time with no date is the next one after the anchor: at 13:30 on
    3 September, midnight is 00:00 on 4 September.
    """

    def test_a_zero_h(self):
        self.assertEqual(extract("à 0 h")[0], dt(2117, 9, 4, 0))

    def test_a_zero_heures(self):
        self.assertEqual(extract("à 0 heures")[0], dt(2117, 9, 4, 0))

    def test_bare_zero_h(self):
        self.assertEqual(extract("0 h")[0], dt(2117, 9, 4, 0))

    def test_zero_h_is_the_minuit_instant(self):
        midnight = dt(2117, 9, 4, 0)
        self.assertEqual(extract("minuit")[0], midnight)
        self.assertEqual(extract("à 0 h")[0], midnight)

    def test_two_digit_zero_h(self):
        self.assertEqual(extract("à 00 h")[0], dt(2117, 9, 4, 0))

    def test_minuit_in_sentence_is_the_next_midnight(self):
        res = extract("réveille-moi à minuit")
        self.assertEqual(res[0], dt(2117, 9, 4, 0))
        self.assertEqual(res[1], "réveille-moi")

    def test_in_zero_hours_is_now(self):
        self.assertEqual(extract("dans 0 heures")[0], dt(2117, 9, 3, 13, 30))

    def test_in_zero_minutes_is_now(self):
        self.assertEqual(extract("dans 0 minutes")[0], dt(2117, 9, 3, 13, 30))

    def test_zero_h_with_minutes(self):
        self.assertEqual(extract("à 0 h 30")[0], dt(2117, 9, 4, 0, 30))

    def test_zero_h_quarter(self):
        self.assertEqual(extract("à 0 h et quart")[0], dt(2117, 9, 4, 0, 15))

    def test_zero_h_minus_minutes_wraps_to_previous_hour(self):
        self.assertEqual(extract("à 0 h moins 20")[0], dt(2117, 9, 3, 23, 40))

    def test_zero_h_minus_quarter_wraps_to_previous_hour(self):
        self.assertEqual(extract("à 0 h moins le quart")[0],
                         dt(2117, 9, 3, 23, 45))

    def test_two_digit_zero_h_minus_quarter_wraps_to_previous_hour(self):
        # "00 h" reaches the hour 0 through the two-digit spelling
        self.assertEqual(extract("à 00 h moins le quart")[0],
                         dt(2117, 9, 3, 23, 45))

    def test_two_digit_zero_h_minus_minutes_wraps_to_previous_hour(self):
        self.assertEqual(extract("à 00 h moins 20")[0], dt(2117, 9, 3, 23, 40))

    def test_tomorrow_zero_h(self):
        # the remainder is the assertion that carries the load here: a build
        # that cannot read "0 h" still dates this right and strands the clock
        res = extract("demain à 0 h")
        self.assertEqual(res[0], dt(2117, 9, 4, 0))
        self.assertEqual(res[1], "")

    def test_zero_h_in_sentence_is_consumed(self):
        res = extract("réveille-moi à 0 h")
        self.assertEqual(res[0], dt(2117, 9, 4, 0))
        self.assertEqual(res[1], "réveille-moi")

    def test_zero_h_minutes_with_date_keeps_the_minutes(self):
        res = extract("à 0 h 30 demain")
        self.assertEqual(res[0], dt(2117, 9, 4, 0, 30))
        self.assertEqual(res[1], "")

    def test_twenty_four_h_reads_midnight(self):
        self.assertEqual(extract("à 24 h")[0], dt(2117, 9, 4, 0))

    def test_non_zero_hour_minus_quarter(self):
        self.assertEqual(extract("à 20 h moins le quart")[0],
                         dt(2117, 9, 3, 19, 45))


class TestOrdinalFirstOfMonth(unittest.TestCase):
    """"1er" is the ordinary way to say the first day of a month."""

    def test_premier_janvier(self):
        self.assertEqual(extract("1er janvier")[0], dt(2118, 1, 1))

    def test_le_premier_janvier(self):
        self.assertEqual(extract("le 1er janvier")[0], dt(2118, 1, 1))

    def test_premier_janvier_with_time(self):
        self.assertEqual(extract("1er janvier à 20h")[0], dt(2118, 1, 1, 20))

    def test_plain_day_month(self):
        self.assertEqual(extract("15 juillet")[0], dt(2118, 7, 15))


class TestRelativeOffsets(unittest.TestCase):
    """Relative offsets keep the anchor time of day."""

    def test_in_hours(self):
        self.assertEqual(extract("dans 3 heures")[0], dt(2117, 9, 3, 16, 30))

    def test_in_minutes(self):
        self.assertEqual(extract("dans 10 minutes")[0], dt(2117, 9, 3, 13, 40))


class TestAdversarial(unittest.TestCase):
    """Malformed digit-leading tokens must not crash the extractor."""

    def test_digit_letter_tokens(self):
        for token in ["10sept", "7d", "5m", "20h99z"]:
            with self.subTest(token=token):
                # must not raise; a non-time gibberish token yields no match
                extract(token)

    def test_slash_date_tokens(self):
        for token in ["15/06/20", "3/0/0", "0/0/0"]:
            with self.subTest(token=token):
                extract(token)

    def test_empty_and_gibberish(self):
        self.assertIsNone(extract(""))
        self.assertIsNone(extract("   "))
        self.assertIsNone(extract("azerty qwerty"))

    def test_impossible_hour_no_crash(self):
        res = extract("à 99h")
        if res is not None and res[0] is not None:
            self.assertNotEqual(res[0].hour, 99)

    def test_impossible_dates_return_none(self):
        for token in ["30 février", "31 avril", "30 février 2020",
                      "février 30", "31 avril 2020"]:
            with self.subTest(token=token):
                self.assertIsNone(extract(token))

    def test_valid_dates_still_parse(self):
        self.assertEqual(extract("15 juillet 2020")[0], dt(2020, 7, 15))


class TestYesterdayWords(unittest.TestCase):
    """"hier": le jour qui précède immédiatement celui où l'on est
    (Larousse, papers/linguistics/french/larousse_hier.html).  Regression
    for the three-way differential lead: "hier"/"avant-hier" returned
    None while "ontem"/"ayer" worked in the sibling languages."""

    def test_hier(self):
        self.assertEqual(extract("hier")[0], dt(2117, 9, 2))
        self.assertEqual(extract("avant-hier")[0], dt(2117, 9, 1))

    def test_in_sentences(self):
        res = extract("que s'est-il passé hier")
        self.assertEqual(res[0], dt(2117, 9, 2))
        res = extract("le match d'avant-hier")
        self.assertEqual(res[0], dt(2117, 9, 1))

    def test_hier_with_time(self):
        self.assertEqual(extract("hier à 17 heures")[0],
                         dt(2117, 9, 2, 17, 0))

    def test_symmetry_with_demain(self):
        # demain/hier must be symmetric around the anchor day
        self.assertEqual((extract("demain")[0] - extract("hier")[0]).days, 2)


class TestBareDurationNotClock(unittest.TestCase):
    """A bare "N heures"/"Nh" with no preposition before it is a duration,
    not a clock time, unless a marker word ("à", "dans"...) introduces it
    or it opens the sentence as its own clock notation ("20h")."""

    def test_un_film_de_n_heures(self):
        self.assertIsNone(extract("un film de 2 heures"))

    def test_un_film_de_nh(self):
        self.assertIsNone(extract("un film de 2h"))

    def test_pendant_n_heures(self):
        self.assertIsNone(extract("pendant 3 heures"))

    def test_il_reste_n_heures(self):
        self.assertIsNone(extract("il reste 3 heures"))

    def test_n_heures_de_travail(self):
        self.assertIsNone(extract("3 heures de travail"))

    def test_chapitre_n_heures(self):
        self.assertIsNone(extract("mets le chapitre 3 heures"))

    def test_marker_still_reads_as_clock(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("à 3 heures")[0], dt(2117, 9, 4, 3))

    def test_offset_marker_still_works(self):
        self.assertEqual(extract("dans 3 heures")[0], dt(2117, 9, 3, 16, 30))

    def test_sentence_initial_h_notation_still_a_clock(self):
        self.assertEqual(extract("20h")[0], dt(2117, 9, 3, 20))

    def test_sentence_initial_spelled_hour_still_a_clock(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("20 heures")[0], dt(2117, 9, 3, 20))
        self.assertEqual(extract("3 heures")[0], dt(2117, 9, 4, 3))

    def test_sentence_initial_number_word_hour_still_a_clock(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("dix heures")[0], dt(2117, 9, 4, 10))
        self.assertEqual(extract("trois heures")[0], dt(2117, 9, 4, 3))
        self.assertEqual(extract("vingt heures")[0], dt(2117, 9, 3, 20))

    def test_sentence_initial_bare_h_with_trailing_words_is_duration(self):
        self.assertIsNone(extract("2h de route"))
        self.assertIsNone(extract("2 h de route"))

    def test_il_est_n_heures_still_a_clock(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("il est 3 heures")[0], dt(2117, 9, 4, 3))
        self.assertEqual(extract("il est trois heures")[0], dt(2117, 9, 4, 3))

    def test_il_est_n_heures_with_trailing_word_still_a_clock(self):
        date, rest = extract("il est 20 heures pile")
        self.assertEqual(date, dt(2117, 9, 3, 20))
        self.assertEqual(rest, "il est pile")

    def test_cest_n_heures_still_a_clock(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("c'est 3 heures")[0], dt(2117, 9, 4, 3))


class TestUnaccentedAMarker(unittest.TestCase):
    """Typed French often leaves the accent off "à": "réveille-moi a 7h".
    The plain "a" introduces the hour like "à", unless it is the verb
    "avoir" ("il y a 7 heures", "elle a 2h de route")."""

    def test_a_before_bare_h(self):
        self.assertEqual(extract("a 7h")[0], dt(2117, 9, 4, 7))
        self.assertEqual(extract("réveille-moi a 7h"),
                         extract("réveille-moi à 7h"))

    def test_a_before_hour_and_minutes(self):
        self.assertEqual(extract("a 19h30"), [dt(2117, 9, 3, 19, 30), ""])
        self.assertEqual(extract("a 19 h 30")[0], dt(2117, 9, 3, 19, 30))

    def test_a_before_spelled_hour(self):
        # Whole hour + heures reads on the 24-hour clock (chronologia clock_word_24h; OQLF BDL 21516).
        self.assertEqual(extract("a 7 heures")[0], dt(2117, 9, 4, 7))

    def test_a_after_a_day(self):
        self.assertEqual(extract("demain a 7h")[0], dt(2117, 9, 4, 7))

    def test_il_y_a_is_still_a_duration(self):
        for text in ("il y a 7 heures", "il y a 7h"):
            res = extract(text)
            self.assertFalse(res and res[0] == dt(2117, 9, 4, 7), text)

    @pytest.mark.xfail(strict=True,
                       reason="https://github.com/TigreGotico/chronologia/issues/1035")
    def test_avoir_with_a_pronoun_is_not_a_marker(self):
        self.assertIsNone(extract("elle a 2h de route"))
        self.assertIsNone(extract("il a 3 heures de retard"))


if __name__ == "__main__":
    unittest.main()
