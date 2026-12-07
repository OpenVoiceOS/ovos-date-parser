#
# Copyright 2017 Mycroft AI Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
import datetime
import unittest

from ovos_config.locale import get_default_tz as default_timezone

from ovos_date_parser import (
    nice_time, nice_year, nice_date, nice_date_time
)


class TestNiceDateFormat_sv(unittest.TestCase):
    def test_nice_year_sv(self):
        # ported and verified against res/sv/date_time_test.json fixtures
        # (issue #36: missing Swedish nice_year/nice_date test coverage)
        self.assertEqual(
            nice_year(datetime.datetime(1, 1, 31), "sv", bc=True),
            "ett före Kristus")
        self.assertEqual(
            nice_year(datetime.datetime(10, 1, 31), "sv", bc=True),
            "tio före Kristus")
        self.assertEqual(
            nice_year(datetime.datetime(92, 1, 31), "sv", bc=True),
            "nittiotvå före Kristus")
        self.assertEqual(
            nice_year(datetime.datetime(803, 1, 31), "sv"),
            "åttahundratre")
        self.assertEqual(
            nice_year(datetime.datetime(811, 1, 31), "sv"),
            "åttahundraelva")
        self.assertEqual(
            nice_year(datetime.datetime(454, 1, 31), "sv"),
            "fyrahundrafemtiofyra")
        self.assertEqual(
            nice_year(datetime.datetime(1005, 1, 31), "sv"),
            "ettusenfem")
        self.assertEqual(
            nice_year(datetime.datetime(1012, 1, 31), "sv"),
            "ettusentolv")
        self.assertEqual(
            nice_year(datetime.datetime(1046, 1, 31), "sv"),
            "ettusenfyrtiosex")
        self.assertEqual(
            nice_year(datetime.datetime(1807, 1, 31), "sv"),
            "artonhundrasju")
        self.assertEqual(
            nice_year(datetime.datetime(1717, 1, 31), "sv"),
            "sjuttonhundrasjutton")
        self.assertEqual(
            nice_year(datetime.datetime(1988, 1, 31), "sv"),
            "nittonhundraåttioåtta")
        self.assertEqual(
            nice_year(datetime.datetime(2009, 1, 31), "sv"),
            "tjugohundranio")
        self.assertEqual(
            nice_year(datetime.datetime(2018, 1, 31), "sv"),
            "tjugohundraarton")
        self.assertEqual(
            nice_year(datetime.datetime(2021, 1, 31), "sv"),
            "tjugohundratjugoett")
        self.assertEqual(
            nice_year(datetime.datetime(2030, 1, 31), "sv"),
            "tjugohundratrettio")
        self.assertEqual(
            nice_year(datetime.datetime(2100, 1, 31), "sv"),
            "tjugoetthundra")
        self.assertEqual(
            nice_year(datetime.datetime(1000, 1, 31), "sv"),
            "ettusen")
        self.assertEqual(
            nice_year(datetime.datetime(2000, 1, 31), "sv"),
            "tjugohundra")
        self.assertEqual(
            nice_year(datetime.datetime(3120, 1, 31), "sv", bc=True),
            "trettioetthundratjugo före Kristus")
        self.assertEqual(
            nice_year(datetime.datetime(3241, 1, 31), "sv", bc=True),
            "trettiotvåhundrafyrtioett före Kristus")
        self.assertEqual(
            nice_year(datetime.datetime(5200, 1, 31), "sv"),
            "femtiotvåhundra")
        self.assertEqual(
            nice_year(datetime.datetime(1100, 1, 31), "sv"),
            "elvahundra")
        self.assertEqual(
            nice_year(datetime.datetime(2100, 1, 31), "sv"),
            "tjugoetthundra")

    def test_nice_date_sv(self):
        # ported and verified against res/sv/date_time_test.json fixtures
        self.assertEqual(
            nice_date(datetime.datetime(2017, 1, 31, 0, 2, 3), "sv", now=None),
            "tisdag, den trettiförsta januari, tjugohundrasjutton")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2017, 1, 1, 0, 2, 3)),
            "söndag, den fjärde februari, tjugohundraarton")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2018, 1, 1, 0, 2, 3)),
            "söndag, den fjärde februari")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2018, 2, 1, 0, 2, 3)),
            "söndag, den fjärde")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2018, 2, 3, 0, 2, 3)),
            "imorgon")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2018, 2, 4, 0, 2, 3)),
            "idag")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2018, 2, 5, 0, 2, 3)),
            "igår")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2018, 2, 6, 0, 2, 3)),
            "söndag, den fjärde februari")
        self.assertEqual(
            nice_date(datetime.datetime(2018, 2, 4, 0, 2, 3), "sv", now=datetime.datetime(2019, 2, 6, 0, 2, 3)),
            "söndag, den fjärde februari, tjugohundraarton")

    def test_nice_date_time_sv(self):
        # ported and verified against res/sv/date_time_test.json fixtures
        self.assertEqual(
            nice_date_time(datetime.datetime(2017, 1, 31, 13, 22, 3), "sv",
                           now=None, use_24hour=False, use_ampm=True),
            "tisdag, den trettiförsta januari, tjugohundrasjutton klockan tjugotvå minuter över ett på eftermiddagen")
        self.assertEqual(
            nice_date_time(datetime.datetime(2017, 1, 31, 13, 22, 3), "sv",
                           now=None, use_24hour=True, use_ampm=False),
            "tisdag, den trettiförsta januari, tjugohundrasjutton klockan tretton tjugotvå")

    def test_convert_times_sv(self):
        dt = datetime.datetime(2017, 1, 31, 13, 22, 3, tzinfo=default_timezone())

        self.assertEqual(nice_time(dt, lang="sv-se"),
                         "tjugotvå minuter över ett")
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "tjugotvå minuter över ett på eftermiddagen")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False),
                         "01:22")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_ampm=True),
                         "01:22 PM")
        self.assertEqual(nice_time(dt, lang="sv-se",
                                   speech=False, use_24hour=True),
                         "13:22")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True, use_ampm=True),
                         "13:22")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=True),
                         "tretton tjugotvå")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=False),
                         "tretton tjugotvå")

        dt = datetime.datetime(2017, 1, 31, 13, 0, 3, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "ett")
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "ett på eftermiddagen")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False),
                         "01:00")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_ampm=True),
                         "01:00 PM")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True),
                         "13:00")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True, use_ampm=True),
                         "13:00")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=True),
                         "tretton")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=False),
                         "tretton")

        dt = datetime.datetime(2017, 1, 31, 13, 2, 3, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "två minuter över ett")
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "två minuter över ett på eftermiddagen")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False),
                         "01:02")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_ampm=True),
                         "01:02 PM")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True),
                         "13:02")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True, use_ampm=True),
                         "13:02")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=True),
                         "tretton noll två")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=False),
                         "tretton noll två")

        dt = datetime.datetime(2017, 1, 31, 0, 2, 3, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "två minuter över tolv")
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "två minuter över tolv på natten")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False),
                         "12:02")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_ampm=True),
                         "12:02 AM")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True),
                         "00:02")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True, use_ampm=True),
                         "00:02")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=True),
                         "noll noll två")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=False),
                         "noll noll två")

        dt = datetime.datetime(2017, 1, 31, 12, 15, 9, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "kvart över tolv")
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "kvart över tolv på eftermiddagen")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False),
                         "12:15")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_ampm=True),
                         "12:15 PM")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True),
                         "12:15")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True, use_ampm=True),
                         "12:15")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=True),
                         "tolv femton")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=False),
                         "tolv femton")

        dt = datetime.datetime(2017, 1, 31, 19, 40, 49, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "tjugo i åtta")
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "tjugo i åtta på kvällen")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False),
                         "07:40")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_ampm=True),
                         "07:40 PM")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True),
                         "19:40")
        self.assertEqual(nice_time(dt, lang="sv-se", speech=False,
                                   use_24hour=True, use_ampm=True),
                         "19:40")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=True),
                         "nitton fyrtio")
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True,
                                   use_ampm=False),
                         "nitton fyrtio")

        dt = datetime.datetime(2017, 1, 31, 1, 15, 00, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se", use_24hour=True),
                         "ett femton")

        dt = datetime.datetime(2017, 1, 31, 1, 35, 00, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"),
                         "fem över halv två")

        dt = datetime.datetime(2017, 1, 31, 1, 45, 00, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "kvart i två")

        dt = datetime.datetime(2017, 1, 31, 4, 50, 00, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "tio i fem")

        dt = datetime.datetime(2017, 1, 31, 5, 55, 00, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "fem i sex")

        dt = datetime.datetime(2017, 1, 31, 5, 30, 00, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "halv sex på morgonen")

    def test_idiomatic_times_sv(self):
        # "halv fyra" is 3:30 in Swedish (half TO four), not 4:30
        dt = datetime.datetime(2017, 1, 31, 3, 30, 0, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "halv fyra")

        # quarter past / quarter to
        dt = datetime.datetime(2017, 1, 31, 7, 15, 0, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "kvart över sju")
        dt = datetime.datetime(2017, 1, 31, 16, 45, 0, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "kvart i fem")

        # part-of-day for an explicit evening hour
        dt = datetime.datetime(2017, 1, 31, 19, 0, 0, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "sju på kvällen")

        # midnight and noon
        dt = datetime.datetime(2017, 1, 31, 0, 0, 0, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se", use_ampm=True),
                         "midnatt")
        dt = datetime.datetime(2017, 1, 31, 12, 0, 0, tzinfo=default_timezone())
        self.assertEqual(nice_time(dt, lang="sv-se"), "tolv")


if __name__ == "__main__":
    unittest.main()
