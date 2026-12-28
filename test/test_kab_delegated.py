"""Kabyle clock times come from chronologia and keep the 12-hour reading
with the presentative "d"; the oracle below is written from the cited
tables, not from the code under test."""
import unittest
from datetime import datetime

from ovos_date_parser import nice_time

_TAGS = ("kab", "kab-DZ")
# Hour nouns: kab.wikipedia ("ɣef lxemsa n tmeddit", "ɣef tlata n tmeddit"),
# Tatoeba, Dallet 1982, and athmanemokraoui (PR 846) answers 4, 6, 14.
_HOURS = {1: "lweḥda", 2: "ssaɛtin", 3: "tlata", 4: "ṛṛebɛa", 5: "lxemsa",
          6: "ssetta", 7: "ssebɛa", 8: "ttmanya", 9: "ttesɛa", 10: "lɛecṛa",
          11: "leḥdac", 12: "ttnac"}
# A plain minute count after "u" takes the noun "n ddqayeq": kab.wikipedia
# "ɣef lxemsa u xemsin n ddqayeq" (Tafsut n Yimaziɣen, rev 116328).
# "u ṛbeɛ", "d wezgen", "ɣir ..." and whole hours take no noun.
# Feminine counts for the minutes: languagesandnumbers.com "Counting in
# Kabyle" (11 to 19, tens) and fr.wiktionary "Cardinaux en kabyle" (13).
_UNITS = {1: "waḥed", 2: "tnayn", 3: "tlata", 4: "ṛebɛa", 5: "xemsa",
          6: "setta", 7: "sebɛa", 8: "tmanya", 9: "tesɛa"}
_TEENS = {11: "ḥḍac", 12: "tnac", 13: "telṭac", 14: "ṛbeɛṭac",
          15: "xemseṭṭac", 16: "seṭṭac", 17: "sbeɛṭac", 18: "tmenṭac",
          19: "tseɛṭac"}
_TENS = {2: "ɛecrin", 3: "tlatin", 4: "ṛebɛin", 5: "xemsin"}


def _minute(m):
    if m < 10:
        return {1: "yiwet", 2: "snat"}.get(m, _UNITS[m] if m != 3 else "tlata")
    if m == 10:
        return "ɛecṛa"
    if m < 20:
        return _TEENS[m]
    tens, units = divmod(m, 10)
    return _TENS[tens] if not units else f"{_UNITS[units]} u {_TENS[tens]}"


def _oracle(h, m, ampm):
    hour = h % 12 or 12
    if m == 45:
        text = f"{_HOURS[hour % 12 + 1]} ɣir ṛṛbeɛ"
    elif m in (40, 50, 55):
        text = f"{_HOURS[hour % 12 + 1]} ɣir {_minute(60 - m)}"
    else:
        text = _HOURS[hour] + {0: "", 15: " u ṛbeɛ", 30: " d wezgen"}.get(
            m, f" u {_minute(m)} n ddqayeq" if m else "")
    text = "d " + text
    if not ampm:
        return text
    # CLDR kab: am from 00:00, pm from 12:00 ("n tṣebḥit", "n tmeddit");
    # answer 3 and kab.wikipedia: exactly 12:00 "n uzal", 00:00 "n yiḍ"
    if (h, m) == (0, 0):
        return text + " n yiḍ"
    if (h, m) == (12, 0):
        return text + " n uzal"
    return text + (" n tmeddit" if h >= 12 else " n tṣebḥit")


class TestKabyleDelegated(unittest.TestCase):
    def test_every_minute_equals_oracle(self):
        for tag in _TAGS:
            for h in range(24):
                for m in range(60):
                    dt = datetime(2024, 1, 5, h, m)
                    for use_24hour in (False, True):
                        for ampm in (False, True):
                            with self.subTest(tag=tag, h=h, m=m,
                                              use_24hour=use_24hour,
                                              ampm=ampm):
                                self.assertEqual(
                                    nice_time(dt, tag, True, use_24hour,
                                              ampm), _oracle(h, m, ampm))

    def test_display_is_unchanged(self):
        dt = datetime(2024, 1, 5, 13, 5)
        self.assertEqual(nice_time(dt, "kab", speech=False), "13:05")
        self.assertEqual(nice_time(dt, "kab", speech=False, use_24hour=True),
                         "13:05")

    def test_native_speaker_examples(self):
        # athmanemokraoui answers 7, 8, 11, 3, 13
        at = lambda h, m, **kw: nice_time(datetime(2024, 1, 5, h, m), "kab",
                                          **kw)
        self.assertEqual(at(9, 55), "d lɛecṛa ɣir xemsa")
        self.assertEqual(at(10, 15), "d lɛecṛa u ṛbeɛ")
        self.assertEqual(at(1, 30), "d lweḥda d wezgen")
        self.assertEqual(at(12, 0, use_ampm=True), "d ttnac n uzal")
        self.assertEqual(at(10, 0, use_ampm=True), "d lɛecṛa n tṣebḥit")


if __name__ == "__main__":
    unittest.main()
