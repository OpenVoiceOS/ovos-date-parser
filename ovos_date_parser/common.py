import datetime
import json
import os.path
import re
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path
from typing import Optional

from chronologia import Reason
from linguatag import closest_lang, standardize_lang

from ovos_number_parser import pronounce_number

#: every chronologia Reason: a reading with a second sense stays unread
REFUSED_REASONS = frozenset(Reason)


#: the languages that have a writer: a ``dates_<code>`` module or a ``res``
#: folder with a ``date_time.json`` or a ``date_words.json``
_PACKAGE = Path(__file__).parent
_WRITER_LANGS = frozenset(
    {path.stem.removeprefix("dates_") for path in _PACKAGE.glob("dates_*.py")}
    | {path.parent.name for path in (_PACKAGE / "res").glob("*/date_time.json")}
    | {path.parent.name for path in (_PACKAGE / "res").glob("*/date_words.json")}
    # chronologia writes these, and no file of the package names them
    | {"an"})


@lru_cache(maxsize=4096)
def primary_language(lang: str) -> str:
    """The language subtag of ``lang`` in canonical form: "PT_br" is "pt"
    and "iw" is "he"."""
    return standardize_lang(lang.strip()).partition("-")[0]


@lru_cache(maxsize=4096)
def writer_lang(lang: str) -> Optional[str]:
    """The language of ``_WRITER_LANGS`` that writes ``lang``, or None:
    "PT_BR" is "pt", "no" is "nb" and "fil" has none."""
    return closest_lang(primary_language(lang), sorted(_WRITER_LANGS))


@lru_cache(maxsize=None)
def _load_words(code: str) -> dict:
    p = f"{os.path.dirname(__file__)}/res/{code}/date_words.json"
    if not os.path.isfile(p):
        raise NotImplementedError(f"Unsupported language: {code} - please translate {p}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def _display_data() -> dict:
    with open(_PACKAGE / "res" / "display_time.json", encoding="utf-8") as f:
        return json.load(f)


def _display_time(dt: datetime.datetime, use_24hour: bool, use_ampm: bool,
                  ampm_words: Optional[tuple], pad_hour: bool = False) -> str:
    """The clock as digits. ``ampm_words`` is (am, pm); None means the
    language shows the 24-hour clock only."""
    if use_24hour or ampm_words is None:
        return f"{dt.hour:02d}:{dt.minute:02d}"
    hour = dt.hour % 12 or 12
    text = f"{hour:02d}" if pad_hour else str(hour)
    text += f":{dt.minute:02d}"
    if use_ampm:
        text += " " + ampm_words[dt.hour >= 12]
    return text


def display_time(dt: datetime.datetime, lang: str, use_24hour: bool,
                 use_ampm: bool) -> Optional[str]:
    """The display form of ``dt`` for a language in ``res/display_time.json``,
    or None when the language keeps its own writer."""
    data = _display_data()
    code = writer_lang(lang)
    if code not in data:
        return None
    entry = data[code]
    if entry is None:
        return _display_time(dt, use_24hour, use_ampm, None)
    if "periods" in entry:
        # the day period follows the clock on both clocks: "03:15 uhr morgens"
        hour = dt.hour if use_24hour else dt.hour % 12 or 12
        pad = use_24hour or entry.get("pad_hour", True)
        text = f"{hour:02d}" if pad else str(hour)
        text += f":{dt.minute:02d}{entry['suffix']}"
        if use_ampm and (not use_24hour or entry.get("periods_on_24h", True)):
            text += " " + [word for start, word in entry["periods"]
                           if start <= dt.hour][-1]
        return text
    return _display_time(dt, use_24hour, use_ampm,
                         (entry["am"], entry["pm"]), entry["pad_hour"])


def _words(lang: str) -> dict:
    return _load_words(writer_lang(lang) or lang)


def _translate_word(keyword: str, lang: str) -> str:
    return _words(lang)[keyword]


def _operands(number) -> tuple:
    """The whole number and the visible fraction digits of ``number`` as
    ``pronounce_number`` speaks it, rounded half up to three places. The
    fraction is an int, the CLDR operand f, or None when nothing is spoken
    after the whole number: 2.2 is (2, 2), 1.05 is (1, 5) and 12.0 is (12, None)."""
    if isinstance(number, int):
        return abs(number), None
    spoken = Decimal(str(abs(number))).quantize(Decimal("0.001"), ROUND_HALF_UP)
    whole, _, fraction = f"{spoken:f}".partition(".")
    fraction = fraction.rstrip("0")
    return int(whole), int(fraction) if fraction else None


def _plural_category(number, rule: dict) -> str:
    """The plural category of ``number`` under ``rule``, else "other".

    ``rule`` maps a category to a condition on the whole number
    ("integer") and one on the visible fraction digits ("fraction"). A
    condition lists the last digits and the last two digits that put the
    operand in the category, as in the CLDR plural rules of hr and bs:
    ``{"one": {"integer": {"last_digit": [1], "not_last_two": [11]}}}``,
    or the operands it holds exactly: ``{"integer": {"equals": [1]}}``.
    A number with a spoken fraction takes the fraction condition."""
    whole, fraction = _operands(number)
    part, operand = ("integer", whole) if fraction is None else ("fraction", fraction)
    for category, conditions in rule.items():
        cond = conditions.get(part)
        if cond and (operand in cond.get("equals", ())
                     or operand % 10 in cond.get("last_digit", ())
                     and operand % 100 not in cond.get("not_last_two", ())):
            return category
    return "other"


def _unit_word(unit: str, count, lang: str, prefix: str = "") -> str:
    """The noun of ``unit`` for ``count``. A language whose date_words.json
    has a "plural_rule" and "plural_forms" takes the form of the count's
    plural category; the others take the singular for 1 and the plural
    otherwise. With ``prefix`` "duration_", the "duration_plural_rule" and
    "duration_plural_forms" of the language come first."""
    words = _words(lang)
    for key in (prefix, ""):
        if key + "plural_rule" in words:
            category = _plural_category(count, words[key + "plural_rule"])
            return words[key + "plural_forms"][unit][category]
    return words[unit if count == 1 else unit + "s"]


def _agree(number_words: str, unit: str, count, lang: str,
           prefix: str = "") -> str:
    """Give the words of a spelled whole ``count`` the gender of ``unit``,
    from the "feminine_units" and "feminine_numerals" of date_words.json. A
    count with a fraction keeps the words ``pronounce_number`` gives. With
    ``prefix`` "duration_", the "duration_feminine_units" of the language
    come first."""
    words = _words(lang)
    units = words.get(prefix + "feminine_units", words.get("feminine_units", ()))
    if unit not in units or _operands(count)[1] is not None:
        return number_words
    feminine = words["feminine_numerals"]
    return " ".join(feminine.get(word, word) for word in number_words.split(" "))


def nice_relative_time_generic(lang, when, relative_to):
    """Create a relative phrase to roughly describe a datetime

    Examples are "25 seconds", "tomorrow", "7 days".

    Args:
        lang (str): BCP-47 language code
        when (datetime): Local timezone
        relative_to (datetime): Baseline for relative time
    Returns:
        str: Relative description of the given time
    """
    lang = lang.strip()
    delta = when - relative_to

    seconds = delta.total_seconds()
    if seconds < 1:
        # "now" of ast, az, ca, cs, da, de, es, eu, fa, gl, hu, it, nl, pl, ru,
        # sl, sv and uk: CLDR 48 dateFields.json, second, relative-type-0
        try:
            return _translate_word("now", lang)
        except NotImplementedError:
            nice = pronounce_number(0, lang=lang)
            return f"{nice} " + _translate_word("seconds", lang)

    if seconds < 90:
        return _relative_count(seconds, "second", lang)

    minutes = int((delta.total_seconds() + 30) // 60)  # +30 to round minutes
    if minutes < 90:
        return _relative_count(minutes, "minute", lang)

    hours = int((minutes + 30) // 60)  # +30 to round hours
    if hours < 36:
        return _relative_count(hours, "hour", lang)

    # TODO: "2 weeks", "3 months", "4 years", etc
    days = int((hours + 12) // 24)  # +12 to round days
    return _relative_count(days, "day", lang)


def _relative_count(count, unit: str, lang: str) -> str:
    """``count`` of ``unit`` as ``nice_relative_time`` says it. A language
    whose date_words.json has "relative_units" takes that one noun for every
    count, and its "relative_one" template for the count 1."""
    words = _words(lang)
    if "relative_units" in words:
        noun = words["relative_units"][unit]
        if count == 1:
            return words["relative_one"].format(unit=noun)
        return f"{pronounce_number(count, lang=lang)} {noun}"
    nice = _agree(_count(count, unit, lang), unit, count, lang)
    return f"{nice} " + _unit_word(unit, count, lang)


def suffixed(word: str, key: str, lang: str) -> str:
    """``word`` with the suffix that the "``key``" table of date_words.json
    gives for its last letter, or for "" when the letter has no row."""
    endings = _words(lang)[key]
    return word + endings.get(word[-1], endings[""])


#: One of a unit takes the form that agrees with the unit's gender, not the
#: numeral said alone ("eins", "uno", "ett"). The forms are the "1:" rules of
#: CLDR 49 RBNF %spellout-cardinal-masculine, -feminine, -neuter, -common and
#: -reale. The genders are the CLDR 49 units genders of duration-day, -hour,
#: -minute and -second, or a dictionary where CLDR names another noun or no
#: gender: SAOB "DAG ... r." (sv), Bokmålsordboka "minutt" n3 (article
#: 38590) and "sekund" n3, the unit of time (article 50558) (nb), Real
#: Academia Galega "hora: substantivo feminino" (gl), Речник на българския
#: език (bg). Italian elides "una" before a vowel,
#: "una ora -> un'ora" (Treccani, Enciclopedia dell'Italiano, "elisione").
_ONE_BEFORE_UNIT = {
    "bg": {"day": "един", "hour": "един", "minute": "една", "second": "една"},
    "ca": {"day": "un", "hour": "una", "minute": "un", "second": "un"},
    "cs": {"day": "jeden", "hour": "jedna", "minute": "jedna", "second": "jedna"},
    "da": {"day": "en", "hour": "en", "minute": "et", "second": "et"},
    "de": {"day": "ein", "hour": "eine", "minute": "eine", "second": "eine"},
    "el": {"day": "μία", "hour": "μία", "minute": "ένα", "second": "ένα"},
    "es": {"day": "un", "hour": "una", "minute": "un", "second": "un"},
    "fr": {"day": "un", "hour": "une", "minute": "une", "second": "une"},
    "gl": {"day": "un", "hour": "unha", "minute": "un", "second": "un"},
    "it": {"day": "un", "hour": "un'", "minute": "un", "second": "un"},
    "nb": {"minute": "ett", "second": "ett"},
    "pl": {"hour": "jedna", "minute": "jedna", "second": "jedna"},
    "pt": {"day": "um", "hour": "uma", "minute": "um", "second": "um"},
    "sk": {"day": "jeden", "hour": "jedna", "minute": "jedna", "second": "jedna"},
    "sl": {"day": "en", "hour": "ena", "minute": "ena", "second": "ena"},
    "sv": {"day": "en", "hour": "en", "minute": "en", "second": "en"},
}


def _count(number, unit, lang):
    """Say ``number`` as it stands before ``unit`` in ``lang``."""
    one = _ONE_BEFORE_UNIT.get(writer_lang(lang), {}).get(unit)
    if number == 1 and one:
        return one
    return pronounce_number(number, lang)


def duration_count(count: int, unit: str, lang: str) -> str:
    """``count`` of ``unit`` as ``nice_duration`` says it. A count in the
    "duration_unspoken_counts" of date_words.json is said by the noun alone."""
    word = _unit_word(unit, count, lang, "duration_")
    if count in _words(lang).get("duration_unspoken_counts", ()):
        return word
    number = _agree(_count(count, unit, lang), unit, count, lang, "duration_")
    # an elided "un'" joins its noun with no space
    return number + word if number.endswith("'") else f"{number} {word}"


def nice_duration_generic(lang, duration, speech=True):
    """ Convert duration in seconds to a nice spoken timespan

    Examples:
       duration = 60  ->  "1:00" or "one minute"
       duration = 163  ->  "2:43" or "two minutes forty three seconds"

    Args:
        lang (str): BCP-47 language code
        duration: time, in seconds
        speech (bool): format for speech (True) or display (False)

    Returns:
        str: timespan as a string
    """
    lang = lang.strip()
    if isinstance(duration, datetime.timedelta):
        duration = duration.total_seconds()

    # Do traditional rounding: 2.5->3, 3.5->4, plus this
    # helps in a few cases of where calculations generate
    # times like 2:59:59.9 instead of 3:00. A language with
    # "duration_rounding": "truncate" drops the fraction.
    try:
        truncate = _words(lang).get("duration_rounding") == "truncate"
    except NotImplementedError:  # no date_words.json: the display still works
        truncate = False
    if not truncate:
        duration += 0.5

    days = int(duration // 86400)
    hours = int(duration // 3600 % 24)
    minutes = int(duration // 60 % 60)
    seconds = int(duration % 60)

    if speech:
        parts = [duration_count(count, unit, lang)
                 for count, unit in ((days, "day"), (hours, "hour"),
                                     (minutes, "minute"), (seconds, "second"))
                 if count > 0]
        out = _words(lang).get("duration_joiner", " ").join(parts) if parts else ""
    else:
        # M:SS, MM:SS, H:MM:SS, Dd H:MM:SS format
        out = ""
        if days > 0:
            out = str(days) + "d "
        if hours > 0 or days > 0:
            out += str(hours) + ":"
        if minutes < 10 and (hours > 0 or days > 0):
            out += "0"
        out += str(minutes) + ":"
        if seconds < 10:
            out += "0"
        out += str(seconds)

    return out
