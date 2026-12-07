"""Norwegian Nynorsk (nn) date/time tests.

Covers the happy path, adversarial input (empty, malformed, boundary,
contract-violating) and a round-trip sweep of 250 duration values for
minutes and hours plus a full-day quarter-hour clock sweep. Anchors are
verified against Nynorskordboka and Språkrådet, not pinned from engine
output.
"""
import unittest
from datetime import datetime, timedelta

import pytest
from ovos_date_parser import (extract_datetime, extract_duration, nice_date,
                              nice_day, nice_duration, nice_month,
                              nice_relative_time, nice_time, nice_weekday,
                              nice_year)

ANCHOR = datetime(2017, 6, 27, 13, 4)  # a Tuesday


class TestNiceTimeNn(unittest.TestCase):
    def test_display(self):
        self.assertEqual(
            nice_time(ANCHOR, "nn", speech=False, use_24hour=True), "13:04")

    def test_24hour_speech(self):
        self.assertEqual(nice_time(ANCHOR, "nn", use_24hour=True),
                         "tretten null fire")

    def test_one_oclock_neuter(self):
        one = datetime(2017, 6, 27, 1, 0)
        self.assertEqual(nice_time(one, "nn", use_24hour=True), "eitt")

    def test_noon_midnight(self):
        self.assertEqual(nice_time(datetime(2017, 6, 27, 12, 0), "nn"),
                         "middag")
        self.assertEqual(nice_time(datetime(2017, 6, 27, 0, 0), "nn"),
                         "midnatt")

    def test_ampm_qualifier(self):
        self.assertEqual(nice_time(ANCHOR, "nn", use_ampm=True),
                         "eitt null fire om ettermiddagen")


class TestNiceDateNn(unittest.TestCase):
    def test_weekday(self):
        self.assertEqual(nice_weekday(ANCHOR, "nn").lower(), "tysdag")
        self.assertEqual(nice_weekday(datetime(2017, 7, 1), "nn").lower(),
                         "laurdag")

    def test_month(self):
        self.assertEqual(nice_month(ANCHOR, "nn").lower(), "juni")

    def test_date_ordinal(self):
        self.assertIn("tjuesjuande", nice_date(ANCHOR, "nn"))

    def test_relative_words(self):
        self.assertEqual(nice_date(ANCHOR, "nn", now=ANCHOR), "i dag")
        self.assertEqual(
            nice_date(ANCHOR - timedelta(days=1), "nn", now=ANCHOR), "i går")
        self.assertEqual(
            nice_date(ANCHOR + timedelta(days=1), "nn", now=ANCHOR),
            "i morgon")


class TestNiceYearNn(unittest.TestCase):
    def test_years(self):
        # tens-first, decimal tens (åttifire, not fireogåtti)
        self.assertEqual(nice_year(datetime(1984, 1, 1), "nn"),
                         "nitten hundre og åttifire")
        self.assertEqual(nice_year(datetime(2021, 1, 1), "nn"),
                         "to tusen og tjueein")
        self.assertEqual(nice_year(datetime(2000, 1, 1), "nn"), "to tusen")


class TestNiceDurationNn(unittest.TestCase):
    def test_speech(self):
        self.assertEqual(nice_duration(3725, "nn"),
                         "ein time to minutt fem sekund")

    def test_display(self):
        self.assertIn(":", nice_duration(163, "nn", speech=False))

    def test_relative_time(self):
        spoken = nice_relative_time(ANCHOR + timedelta(minutes=5),
                                    relative_to=ANCHOR, lang="nn")
        self.assertTrue(spoken.strip())


class TestExtractDatetimeNn(unittest.TestCase):
    def test_tomorrow(self):
        self.assertEqual(
            extract_datetime("i morgon", "nn", anchorDate=ANCHOR)[0].date(),
            (ANCHOR + timedelta(days=1)).date())

    def test_day_after_tomorrow(self):
        self.assertEqual(
            extract_datetime("overmorgon", "nn", anchorDate=ANCHOR)[0].date(),
            (ANCHOR + timedelta(days=2)).date())

    def test_clock_time(self):
        dt, _ = extract_datetime("klokka 15:30", "nn", anchorDate=ANCHOR)
        self.assertEqual((dt.hour, dt.minute), (15, 30))

    def test_month_date(self):
        dt, _ = extract_datetime("3 mai 2020", "nn", anchorDate=ANCHOR)
        self.assertEqual((dt.year, dt.month, dt.day), (2020, 5, 3))

    def test_next_week(self):
        # a named period is the calendar unit, and the nn week starts on
        # Monday (routing ruling, class 2b)
        nn = extract_datetime("neste veke", "nn", anchorDate=ANCHOR)[0]
        self.assertEqual(nn.date(), datetime(2017, 7, 3).date())

    def test_relative_hours(self):
        dt, _ = extract_datetime("om 2 timar", "nn", anchorDate=ANCHOR)
        self.assertEqual(dt.hour, 15)

    def test_weekday(self):
        nn = extract_datetime("måndag", "nn", anchorDate=ANCHOR)[0]
        self.assertEqual(nn.weekday(), 0)


class TestExtractDurationNn(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(
            extract_duration("om 10 minutt", "nn")[0], timedelta(minutes=10))

    def test_compound(self):
        self.assertEqual(extract_duration("2 timar og 30 minutt", "nn")[0],
                         timedelta(hours=2, minutes=30))

    def test_days_weeks(self):
        self.assertEqual(extract_duration("3 dagar", "nn")[0],
                         timedelta(days=3))
        self.assertEqual(extract_duration("2 veker", "nn")[0],
                         timedelta(weeks=2))


class TestAdversarialNn(unittest.TestCase):
    def test_empty_string(self):
        self.assertIsNone(extract_datetime("", "nn", anchorDate=ANCHOR))

    def test_whitespace_only(self):
        self.assertIsNone(extract_datetime("   ", "nn", anchorDate=ANCHOR))

    @pytest.mark.xfail(strict=True,
                       reason="https://github.com/TigreGotico/chronologia/issues/990")
    def test_gibberish_no_date(self):
        self.assertIsNone(
            extract_datetime("hei korleis går det", "nn", anchorDate=ANCHOR))

    def test_out_of_range_time_not_parsed_as_clock(self):
        result = extract_datetime("25:99", "nn", anchorDate=ANCHOR)
        if result is not None:
            dt = result[0]
            self.assertLess(dt.hour, 24)
            self.assertLess(dt.minute, 60)

    def test_glued_clock_tokens_do_not_crash(self):
        # digit-leading tokens with trailing letters or slashes must not raise
        for token in ["20h", "klokka 20h", "3h30", "15/06/20", "3/0/0",
                      "0/0/0", "10sept"]:
            with self.subTest(token=token):
                extract_datetime(token, "nn", anchorDate=ANCHOR)

    def test_impossible_dates_return_none(self):
        for token in ["30 februar", "31 april", "31 april 2020"]:
            with self.subTest(token=token):
                self.assertIsNone(
                    extract_datetime(token, "nn", anchorDate=ANCHOR))

    def test_leap_day_without_year_is_the_next_leap_day(self):
        # the next 29 February after the anchor (routing ruling, class 3)
        self.assertEqual(
            extract_datetime("29 februar", "nn", anchorDate=ANCHOR)[0],
            datetime(2020, 2, 29))

    def test_bare_number_no_unit(self):
        duration, remainder = extract_duration("42", "nn")
        self.assertIsNone(duration)
        self.assertIn("42", remainder)

    def test_empty_duration(self):
        self.assertEqual(extract_duration("", "nn"), (None, ""))

    def test_zero_and_large_minutes(self):
        self.assertEqual(extract_duration("0 minutt", "nn")[0], timedelta(0))
        self.assertEqual(extract_duration("100000 minutt", "nn")[0],
                         timedelta(minutes=100000))

    def test_duration_leaves_remainder(self):
        duration, remainder = extract_duration(
            "vekk meg om 10 minutt takk", "nn")
        self.assertEqual(duration, timedelta(minutes=10))
        self.assertIn("takk", remainder)


class TestRoundTripNn(unittest.TestCase):
    """Sweep 250 duration values through the digit-form extractor and
    assert an exact round-trip."""

    def test_minutes_sweep(self):
        for n in range(1, 251):
            got, _ = extract_duration(f"{n} minutt", "nn")
            self.assertEqual(got, timedelta(minutes=n), f"{n} minutt")

    def test_hours_sweep(self):
        for n in range(1, 251):
            got, _ = extract_duration(f"{n} timar", "nn")
            self.assertEqual(got, timedelta(hours=n), f"{n} timar")

    def test_clock_sweep(self):
        # 10:mm and 11:mm have no leading zero, so ruling 23 gives them their
        # next twelve-hour reading (test_clock_without_a_leading_zero)
        for hh in (*range(0, 10), *range(12, 24)):
            for mm in (0, 15, 30, 45):
                txt = f"klokka {hh:02d}:{mm:02d}"
                dt, _ = extract_datetime(txt, "nn", anchorDate=ANCHOR)
                self.assertEqual((dt.hour, dt.minute), (hh, mm), txt)


# A digit clock with an hour from 1 to 11 and no leading zero takes the
# next of its two twelve-hour readings after the anchor (ruling 23): at
# 13:04, "klokka 10:30" is 22:30 that day.
@pytest.mark.parametrize("hh,mm", [(hh, mm) for hh in (10, 11)
                                   for mm in (0, 15, 30, 45)])
def test_clock_without_a_leading_zero(hh, mm):
    dt, _ = extract_datetime(f"klokka {hh}:{mm:02d}", "nn", anchorDate=ANCHOR)
    assert dt == datetime(2017, 6, 27, hh + 12, mm)


class TestRealSentencesNn(unittest.TestCase):
    """Natural Nynorsk sentences with the target embedded in surrounding
    words, punctuation and casing. Expected calendar values are computed
    independently from the Tuesday 2017-06-27 13:04 anchor; the linguistic
    anchors (weekday/month/ordinal words) follow Nynorskordboka."""

    def _dt(self, text):
        return extract_datetime(text, "nn", anchorDate=ANCHOR)

    def test_alarm_lone_hour_takes_the_next_reading(self):
        dt, rem = self._dt("vekk meg klokka 7")
        # a lone spoken hour takes the next twelve-hour reading after the
        # 13:04 anchor (ruling 17)
        self.assertEqual(dt, datetime(2017, 6, 27, 19, 0))
        self.assertEqual(rem, "vekk meg")

    def test_alarm_tomorrow_with_time(self):
        dt, rem = self._dt("set ein alarm klokka 07:30 i morgon")
        self.assertEqual(dt, datetime(2017, 6, 28, 7, 30))
        self.assertEqual(rem, "set ein alarm")

    def test_meeting_weekday_and_hour(self):
        dt, rem = self._dt("møtet er på fredag klokka 14")
        self.assertEqual(dt, datetime(2017, 6, 30, 14, 0))
        self.assertEqual(rem, "møtet er")

    def test_next_tuesday_in_sentence(self):
        dt, _ = self._dt("vi ses neste tysdag")
        self.assertEqual(dt.date(), datetime(2017, 7, 4).date())

    def test_ordinal_month_rolls_to_next_year(self):
        # 3 May already passed in 2017 -> next occurrence is 2018
        dt, _ = self._dt("bursdagen min er 3. mai")
        self.assertEqual(dt.date(), datetime(2018, 5, 3).date())

    def test_explicit_year_in_sentence(self):
        dt, _ = self._dt("eg reiser 15. august 2021")
        self.assertEqual(dt.date(), datetime(2021, 8, 15).date())

    @pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/chronologia/issues/1033")
    def test_tomorrow_morning_qualifier(self):
        dt, _ = self._dt("vekk meg i morgon tidleg")
        self.assertEqual(dt, datetime(2017, 6, 28, 8, 0))

    def test_duration_sentence_spoken_number(self):
        dur, rem = extract_duration(
            "kan du minne meg på det om ti minutt", "nn")
        self.assertEqual(dur, timedelta(minutes=10))
        self.assertIn("minne meg", rem)

    def test_duration_sentence_half_hours(self):
        # "ein og ein halv time" = 1.5 hours
        dur, _ = extract_duration("timeren går om ein og ein halv time", "nn")
        self.assertEqual(dur, timedelta(hours=1, minutes=30))

    def test_duration_sentence_days(self):
        dur, _ = extract_duration("vi er borte i tre dagar", "nn")
        self.assertEqual(dur, timedelta(days=3))


class TestEdgeCasesNn(unittest.TestCase):
    def test_uppercase_input(self):
        dt, _ = extract_datetime("I MORGON", "nn", anchorDate=ANCHOR)
        self.assertEqual(dt.date(), datetime(2017, 6, 28).date())

    def test_mixed_case_clock(self):
        dt, _ = extract_datetime("Klokka 15:30", "nn", anchorDate=ANCHOR)
        self.assertEqual((dt.hour, dt.minute), (15, 30))

    def test_trailing_punctuation(self):
        dt, rem = extract_datetime("vekk meg klokka 15:30!!!", "nn",
                                   anchorDate=ANCHOR)
        self.assertEqual((dt.hour, dt.minute), (15, 30))
        self.assertIn("vekk meg", rem)

    def test_leap_day(self):
        dt, _ = extract_datetime("29. februar 2020", "nn", anchorDate=ANCHOR)
        self.assertEqual(dt.date(), datetime(2020, 2, 29).date())

    def test_clock_wraparound_bounds(self):
        for txt, exp in (("klokka 00:00", (0, 0)), ("klokka 23:59", (23, 59))):
            dt, _ = extract_datetime(txt, "nn", anchorDate=ANCHOR)
            self.assertEqual((dt.hour, dt.minute), exp, txt)

    def test_lang_code_variant_nn_no(self):
        self.assertEqual(nice_time(ANCHOR, "nn-NO", use_24hour=True),
                         "tretten null fire")
        dt, _ = extract_datetime("i morgon", "nn-NO", anchorDate=ANCHOR)
        self.assertEqual(dt.date(), datetime(2017, 6, 28).date())

    def test_none_input_is_no_date(self):
        # no text is no date, on every locale
        self.assertIsNone(extract_datetime(None, "nn", anchorDate=ANCHOR))


class TestCrossContaminationNn(unittest.TestCase):
    """Bokmål-only forms must NOT be parsed by the Nynorsk engine."""

    def test_nb_tomorrow_word_rejected(self):
        self.assertIsNone(
            extract_datetime("i morgen", "nn", anchorDate=ANCHOR))

    def test_nb_weekday_rejected(self):
        self.assertIsNone(
            extract_datetime("neste tirsdag", "nn", anchorDate=ANCHOR))
        self.assertIsNone(
            extract_datetime("neste lørdag", "nn", anchorDate=ANCHOR))

    def test_nb_week_noun_rejected(self):
        # Nynorsk week is "veke"; the Bokmål "uke(r)" must not match
        self.assertIsNone(extract_duration("2 uker", "nn")[0])
        self.assertIsNone(
            extract_datetime("neste uke", "nn", anchorDate=ANCHOR))


class TestNynorskLegacyClock(unittest.TestCase):
    """The spoken clock of the retired dates_nn.nice_time_nn. Expected words
    are typed from the Nynorsk number names, not read from the code."""

    HOURS = {1: "eitt", 2: "to", 3: "tre", 4: "fire", 5: "fem", 6: "seks",
             7: "sju", 8: "åtte", 9: "ni", 10: "ti", 11: "elleve",
             12: "tolv"}

    @staticmethod
    def period(hour):
        if hour >= 22 or hour < 3:
            return "om natta"
        if hour >= 18:
            return "om kvelden"
        if hour >= 12:
            return "om ettermiddagen"
        return "om morgonen"

    def test_minute_one_reads_ein(self):
        rows = 0
        for lang in ("nn", "nn-NO", "NN", "nn_no"):
            for hour in range(24):
                dt = datetime(2024, 3, 5, hour, 1)
                twelve = f"{self.HOURS[hour % 12 or 12]} null ein"
                self.assertEqual(nice_time(dt, lang), twelve)
                self.assertEqual(nice_time(dt, lang, use_ampm=True),
                                 f"{twelve} {self.period(hour)}")
                rows += 2
        self.assertEqual(rows, 4 * 48)

    def test_24_hour_minute_one(self):
        for hour, text in ((0, "null null ein"), (1, "eitt null ein"),
                           (13, "tretten null ein"),
                           (23, "tjuetre null ein")):
            self.assertEqual(nice_time(datetime(2024, 3, 5, hour, 1), "nn",
                                       use_24hour=True), text)

    def test_period_words(self):
        for hour, text in ((2, "to tretti om natta"),
                           (7, "sju tretti om morgonen"),
                           (15, "tre tretti om ettermiddagen"),
                           (20, "åtte tretti om kvelden"),
                           (23, "elleve tretti om natta")):
            self.assertEqual(nice_time(datetime(2024, 3, 5, hour, 30), "nn",
                                       use_ampm=True), text)

    def test_midnight_and_noon(self):
        for ampm in (False, True):
            self.assertEqual(nice_time(datetime(2024, 3, 5, 0, 0), "nn",
                                       use_ampm=ampm), "midnatt")
            self.assertEqual(nice_time(datetime(2024, 3, 5, 12, 0), "nn",
                                       use_ampm=ampm), "middag")

    def test_module_is_gone(self):
        import importlib.util
        self.assertIsNone(importlib.util.find_spec("ovos_date_parser.dates_nn"))


class TestNynorskClockTable(unittest.TestCase):
    """Spoken nn clock cells, typed from the Nynorsk number words (tens
    first: "tjueein"). Rows: (hour, minute, use_24hour, use_ampm, text)."""

    ROWS = (
        # minute classes, 12-hour
        (3, 0, False, False, "tre"),
        (3, 2, False, False, "tre null to"),
        (3, 5, False, False, "tre null fem"),
        (3, 9, False, False, "tre null ni"),
        (3, 10, False, False, "tre ti"),
        (3, 15, False, False, "tre femten"),
        (3, 19, False, False, "tre nitten"),
        (3, 20, False, False, "tre tjue"),
        (3, 21, False, False, "tre tjueein"),
        (3, 30, False, False, "tre tretti"),
        (3, 37, False, False, "tre trettisju"),
        (3, 40, False, False, "tre førti"),
        (3, 45, False, False, "tre førtifem"),
        (3, 50, False, False, "tre femti"),
        (3, 59, False, False, "tre femtini"),
        # hours 1/13 and 0/12
        (1, 0, False, False, "eitt"),
        (13, 0, False, False, "eitt"),
        (1, 5, False, False, "eitt null fem"),
        (13, 21, False, False, "eitt tjueein"),
        (0, 5, False, False, "tolv null fem"),
        (12, 5, False, False, "tolv null fem"),
        (1, 0, True, False, "eitt"),
        (13, 0, True, False, "tretten"),
        (0, 0, True, False, "null"),
        (12, 0, True, False, "tolv"),
        (0, 5, True, False, "null null fem"),
        (13, 21, True, False, "tretten tjueein"),
        (12, 45, True, False, "tolv førtifem"),
        (23, 59, True, False, "tjuetre femtini"),
        (1, 30, False, True, "eitt tretti om natta"),
        (13, 30, False, True, "eitt tretti om ettermiddagen"),
        (0, 5, False, True, "tolv null fem om natta"),
        (12, 5, False, True, "tolv null fem om ettermiddagen"),
        (13, 30, True, True, "tretten tretti"),
        # period boundaries
        (2, 59, False, True, "to femtini om natta"),
        (3, 0, False, True, "tre om morgonen"),
        (5, 59, False, True, "fem femtini om morgonen"),
        (6, 0, False, True, "seks om morgonen"),
        (11, 59, False, True, "elleve femtini om morgonen"),
        (12, 1, False, True, "tolv null ein om ettermiddagen"),
        (17, 59, False, True, "fem femtini om ettermiddagen"),
        (18, 0, False, True, "seks om kvelden"),
        (21, 59, False, True, "ni femtini om kvelden"),
        (22, 0, False, True, "ti om natta"),
        (23, 59, False, True, "elleve femtini om natta"),
    )

    def test_table(self):
        for hour, minute, h24, ampm, text in self.ROWS:
            with self.subTest(hour=hour, minute=minute, h24=h24, ampm=ampm):
                self.assertEqual(
                    nice_time(datetime(2024, 3, 5, hour, minute), "nn",
                              use_24hour=h24, use_ampm=ampm), text)


if __name__ == "__main__":
    unittest.main()
