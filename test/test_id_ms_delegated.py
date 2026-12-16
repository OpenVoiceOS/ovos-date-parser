"""Indonesian and Malay clock times come from chronologia and keep the
"pukul <hour> <connector> <minutes>" reading; the oracle below has its own
number words and does not call the code under test."""
import unittest
from datetime import datetime
from itertools import product

from ovos_date_parser import nice_time

_UNITS = {"id": ["nol", "satu", "dua", "tiga", "empat", "lima", "enam",
                 "tujuh", "delapan", "sembilan"],
          "ms": ["sifar", "satu", "dua", "tiga", "empat", "lima", "enam",
                 "tujuh", "lapan", "sembilan"]}
_TENS = {"id": {2: "dua puluh", 3: "tiga puluh", 4: "empat puluh",
                5: "lima puluh"},
         "ms": {2: "dua puluh", 3: "tiga puluh", 4: "empat puluh",
                5: "lima puluh"}}
# Malay "lewat": Kamus Dewan "lewat" (prpm_lewat) and the elon.io Malay page
# "pukul tujuh lewat dua puluh minit"; Indonesian "lewat" is the legacy word.
_CONNECTOR = {"id": "lewat", "ms": "lewat"}


def _number(lang, n):
    u = _UNITS[lang]
    if n < 10:
        return u[n]
    if n == 10:
        return "sepuluh"
    if n == 11:
        return "sebelas"
    if n < 20:
        return u[n - 10] + " belas"
    tens, unit = divmod(n, 10)
    return _TENS[lang][tens] + (" " + u[unit] if unit else "")


def _period(lang, hour):
    if lang == "id":
        bounds = ((11, "pagi"), (15, "siang"), (19, "sore"))
    else:
        bounds = ((12, "pagi"), (14, "tengah hari"), (19, "petang"))
    return next((w for h, w in bounds if hour < h), "malam")


def _oracle(lang, hour, minute, use_24hour, use_ampm):
    if not use_24hour and minute == 0 and hour in (0, 12):
        return "tengah malam" if hour == 0 else "tengah hari"
    h = hour if use_24hour else (hour % 12 or 12)
    text = "pukul " + _number(lang, h)
    if minute:
        text += f" {_CONNECTOR[lang]} " + _number(lang, minute)
    if use_ampm and not use_24hour:
        text += " " + _period(lang, hour)
    return text


class TestIdMsDelegated(unittest.TestCase):
    def test_every_minute(self):
        checked = 0
        for tag in ("id", "id-ID", "ms", "ms-MY"):
            for h, m, u, a in product(range(24), range(60), (False, True),
                                      (False, True)):
                dt = datetime(2024, 1, 1, h, m)
                self.assertEqual(
                    nice_time(dt, tag, use_24hour=u, use_ampm=a),
                    _oracle(tag[:2], h, m, u, a), (tag, h, m, u, a))
                checked += 1
        self.assertEqual(checked, 4 * 24 * 60 * 4)


    def test_display_is_digits(self):
        dt = datetime(2024, 1, 1, 15, 7)
        for tag in ("id", "ms"):
            self.assertEqual(nice_time(dt, tag, speech=False), "03:07")
            self.assertEqual(nice_time(dt, tag, speech=False, use_24hour=True),
                             "15:07")


def test_codes_mapped_to_german_keep_their_writer():
    """gsw, lb and ltz map to de in writer_lang but are not delegated."""
    from ovos_date_parser._delegate import chronologia_tag
    for code in ("gsw", "lb", "ltz"):
        assert chronologia_tag("time_24h", code) is None
    assert chronologia_tag("time_24h", "zsm") is not None
