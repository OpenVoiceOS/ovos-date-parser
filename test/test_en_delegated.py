"""English clock times come from chronologia and keep the digits reading
("one twenty-two") with the "a.m." and "p.m." marks; the oracle below is
written from the cited rules, not from the code under test."""
import unittest
from datetime import datetime

from ovos_date_parser import nice_time

_TAGS = ("en", "en-US", "en-GB", "en-AU", "en-IN", "en-CA", "en-IE", "en-NZ",
         "en-ZA")
_ONES = ("zero one two three four five six seven eight nine ten eleven twelve "
         "thirteen fourteen fifteen sixteen seventeen eighteen nineteen"
         ).split()
_TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty"}


def _words(n):
    if n < 20:
        return _ONES[n]
    tens, ones = divmod(n, 10)
    return _TENS[tens] + ("-" + _ONES[ones] if ones else "")


def _oracle_24h(h, m):
    # Editor's Manual: "18:09 = eighteen-oh-nine"; hyphen: Wikipedia "24-hour
    # clock" "zero five forty-three"
    hour = f"zero {_words(h)}" if h < 10 else _words(h)
    if m == 0:
        return hour + " hundred"
    return f"{hour} oh {_words(m)}" if m < 10 else f"{hour} {_words(m)}"


def _oracle_12h(h, m, ampm):
    # US notation page: "9:45 a.m. is usually pronounced 'nine forty-five'";
    # OALD "midnight", "noon", "o'clock", "quarter", "half past two"
    if (h, m) == (0, 0):
        return "midnight"
    if (h, m) == (12, 0):
        return "noon"
    hour = h % 12 or 12
    if m == 15:
        text = f"quarter past {_words(hour)}"
    elif m == 30:
        text = f"half past {_words(hour)}"
    elif m == 45:
        text = f"quarter to {_words((h + 1) % 12 or 12)}"
    elif m == 0:
        text = _words(hour) + ("" if ampm else " o'clock")
    elif m < 10:
        text = f"{_words(hour)} oh {_words(m)}"
    else:
        text = f"{_words(hour)} {_words(m)}"
    return text + (" p.m." if ampm and h >= 12 else " a.m." if ampm else "")


def _dt(h, m):
    return datetime(2024, 1, 5, h, m)


class TestEnglishDelegated(unittest.TestCase):
    def test_every_minute_equals_oracle(self):
        for tag in _TAGS:
            for h in range(24):
                for m in range(60):
                    with self.subTest(tag=tag, h=h, m=m):
                        dt = _dt(h, m)
                        self.assertEqual(nice_time(dt, tag, True, True,
                                                   False), _oracle_24h(h, m))
                        self.assertEqual(nice_time(dt, tag, True, True, True),
                                         _oracle_24h(h, m))
                        for ampm in (False, True):
                            self.assertEqual(
                                nice_time(dt, tag, True, False, ampm),
                                _oracle_12h(h, m, ampm))

    def test_cited_rows(self):
        self.assertEqual(nice_time(_dt(13, 22), "en"), "one twenty-two")
        self.assertEqual(nice_time(_dt(13, 22), "en", use_ampm=True),
                         "one twenty-two p.m.")
        self.assertEqual(nice_time(_dt(9, 45), "en-US", use_ampm=True),
                         "quarter to ten a.m.")
        self.assertEqual(nice_time(_dt(9, 5), "en-US"), "nine oh five")
        self.assertEqual(nice_time(_dt(13, 0), "en", use_ampm=True),
                         "one p.m.")
        self.assertEqual(nice_time(_dt(18, 9), "en", True, True),
                         "eighteen oh nine")
        self.assertEqual(nice_time(_dt(22, 8), "en-GB", True, True),
                         "twenty-two oh eight")

    def test_midnight_and_noon_words(self):
        for tag in _TAGS:
            for ampm in (False, True):
                with self.subTest(tag=tag, ampm=ampm):
                    self.assertEqual(nice_time(_dt(0, 0), tag, use_ampm=ampm),
                                     "midnight")
                    self.assertEqual(nice_time(_dt(12, 0), tag, use_ampm=ampm),
                                     "noon")

    def test_display_unchanged(self):
        self.assertEqual(nice_time(_dt(13, 22), "en", speech=False), "1:22")
        self.assertEqual(nice_time(_dt(13, 22), "en-GB", speech=False,
                                   use_24hour=True), "13:22")


if __name__ == "__main__":
    unittest.main()
