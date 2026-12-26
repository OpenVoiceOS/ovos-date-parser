"""Every chronologia reader call refuses a reading that carries a Reason."""
import sys
import unittest
from datetime import datetime
from unittest import mock

import chronologia
from chronologia import Reason

import ovos_date_parser
from ovos_date_parser import extract_datetime, holidays

ANCHOR = datetime(2026, 1, 10, 12, 0)


class TestCallSitesPassRefuse(unittest.TestCase):
    def _record(self):
        calls = []
        real = chronologia.extract_timespan

        def spy(*args, **kwargs):
            caller = sys._getframe(1)
            calls.append((caller.f_code.co_name, caller.f_lineno,
                          kwargs.get("refuse")))
            return real(*args, **kwargs)
        return calls, spy

    def test_extract_datetime(self):
        calls, spy = self._record()
        with mock.patch.object(ovos_date_parser, "extract_timespan", spy):
            extract_datetime("a reunião é a 25 de abril", "pt", ANCHOR)
        self.assertEqual([c[2] for c in calls], [frozenset(chronologia.Reason)])

    def test_holiday_calls(self):
        calls, spy = self._record()
        with mock.patch.object(chronologia, "extract_timespan", spy):
            for text in ("christmas at 8 pm", "two days after christmas",
                         "3 days before easter"):
                holidays.extract_holiday_date(text, "en", ANCHOR)
                holidays.extract_holiday_span(text, "en", ANCHOR)
                holidays._holiday_answer(text, "en", ANCHOR)
        every = frozenset(chronologia.Reason)
        # three readers refuse every kind: _holiday_alone (two) and
        # _offset_answer (one); one more call reads the reasons of the
        # whole text and so refuses nothing
        refusing = {c[:2] for c in calls if c[2] == every}
        reading_reasons = {c[:2] for c in calls if c[2] is None}
        self.assertEqual(len(refusing), 3)
        self.assertEqual({name for name, _ in reading_reasons},
                         {"_holiday_alone"})
        self.assertEqual(len(reading_reasons), 1)
        self.assertEqual({c[2] for c in calls}, {every, None})


class TestLocationNameStaysUnread(unittest.TestCase):
    def test_avenue_name_is_not_a_date(self):
        self.assertIsNone(
            extract_datetime("moro na avenida 25 de abril", "pt", ANCHOR))

    def test_bridge_name_is_not_a_date(self):
        self.assertIsNone(
            extract_datetime("a ponte 25 de abril", "pt", ANCHOR))

    def test_plain_date_still_reads(self):
        self.assertEqual(
            extract_datetime("a reunião é a 25 de abril", "pt", ANCHOR)[0],
            datetime(2026, 4, 25, 0, 0))


if __name__ == "__main__":
    unittest.main()
