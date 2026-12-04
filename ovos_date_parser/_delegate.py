"""Map the arguments of a legacy writer to a ``chronologia.spoken`` call.

``delegated_writer`` returns the spoken text, or None when the caller must
take its legacy per-language path: chronologia has no writer for the tag, it
raises UnsupportedForm, or the shape is not in ``DELEGATED``.
"""
from datetime import datetime
from functools import lru_cache
from typing import Optional

from chronologia import spoken
from linguatag import default_region

from ovos_date_parser.common import primary_language

#: The shapes that chronologia writes, by language and region ("pt" and
#: "pt-PT" are "pt-PT"). A language joins a set only after its parity run has
#: no difference that a cited rule does not explain.
_PT = frozenset({"pt-PT", "pt-BR"})
_IT = frozenset({"it-IT", "it-CH"})
_NL = frozenset({"nl-NL", "nl-BE"})
_DE = frozenset({"de-DE", "de-AT", "de-CH"})
DELEGATED = {
    "time_24h": _PT,
    # legacy says "treze"; chronologia says "treze horas"
    "time_24h_hour": frozenset(),
    "time_clock": _PT | _IT,
    "time_phrase": frozenset({"pt-PT"}),
    # es-MX and es-AR say "primero" for the day 1; legacy says "uno"
    "date": _PT | _IT | _NL | _DE | {"es-ES"},
    "year": _PT | _IT | _NL | _DE | {"es-ES", "es-MX", "es-AR"},
}

#: The ordinal day of a date with no article before it takes the strong
#: declension in German ("Dienstag, einundzwanzigster Mai").
_DECLENSION = dict.fromkeys(_DE, "strong")

#: Languages whose date names the month of a day on or before the reference
#: day in the same month ("lunedì, primo gennaio", "Montag, erster Januar");
#: the others drop it.
_PAST_NAMES_MONTH = _IT | _DE

#: Languages whose date names the month of every day ("dinsdag, drie mei").
_ALWAYS_NAMES_MONTH = _NL

#: Years whose chronologia text differs from the legacy text by more than a
#: rule explains. Italian: legacy "mille e sessantasei", chronologia
#: "millesessantasei". German: legacy "hundertsieben" and "tausendvierzig",
#: chronologia "einhundertsieben" and "eintausendvierzig". Dutch: legacy
#: "negentien eenenzeventig" and "een", chronologia "negentienhonderdeenenzeventig"
#: and "één".
_IT_YEARS = (range(1001, 1100),)
_DE_YEARS = (range(100, 200), range(1000, 1100))
_NL_YEARS = (range(1, 2), range(1001, 1002), range(1100, 2000),
             range(2001, 2002), range(2100, 10000))
_LEGACY_YEARS = {"it-IT": _IT_YEARS, "it-CH": _IT_YEARS,
                 "de-DE": _DE_YEARS, "de-AT": _DE_YEARS, "de-CH": _DE_YEARS,
                 "nl-NL": _NL_YEARS, "nl-BE": _NL_YEARS}


@lru_cache(maxsize=1024)
def chronologia_tag(shape: str, lang: str) -> Optional[str]:
    """The tag to give ``chronologia.spoken`` for ``shape``, or None when the
    legacy path must answer. A region with no row in ``DELEGATED`` (pt-AO,
    it-SM) takes the language reading, as the legacy writers do."""
    regions = frozenset().union(*DELEGATED.values())
    for tag in (lang.strip(), primary_language(lang)):
        if not spoken.writes(tag):
            continue
        region = _region_key(tag)
        if region in DELEGATED[shape]:
            return tag
        if region in regions:
            return None
    return None


def _region_key(tag: str) -> str:
    return f"{primary_language(tag)}-{default_region(tag)}"


def delegated_writer(shape: str, lang: str, dt: datetime, *,
                     now: Optional[datetime] = None,
                     include_weekday: bool = True,
                     use_24hour: bool = False,
                     use_ampm: bool = False,
                     bc: bool = False) -> Optional[str]:
    """The text of ``shape`` ("time", "date" or "year") for ``dt``. A year
    outside 1 to 9999 (an AstroDate before the era) is a legacy shape."""
    if shape == "time":
        if not use_24hour:
            shape = "time_phrase"
        else:
            shape = "time_24h" if dt.minute else "time_24h_hour"
    lang = chronologia_tag(shape, lang)
    if lang is None:
        return None
    try:
        if shape in ("time_24h", "time_24h_hour"):
            return spoken.spoken_time(lang, dt.hour, dt.minute)
        if shape == "time_phrase":
            return spoken.spoken_time(lang, dt.hour, dt.minute, clock="12h",
                                      style="phrase", period=use_ampm)
        if bc or not 1 <= dt.year <= 9999:
            return None
        if any(dt.year in years
               for years in _LEGACY_YEARS.get(_region_key(lang), ())):
            return None
        if shape == "year":
            return spoken.spoken_year(lang, dt.year)
        # "today", "tomorrow" and "yesterday" are legacy words
        if now is not None and abs((dt.date() - now.date()).days) <= 1:
            return None
        if now is None:
            fields = dict(day=dt.day, month=dt.month, year=dt.year)
        else:
            fields = dict(day=dt.day)
            region = _region_key(lang)
            if (dt.month != now.month or dt.year != now.year
                    or region in _ALWAYS_NAMES_MONTH
                    or (dt.day <= now.day and region in _PAST_NAMES_MONTH)):
                fields["month"] = dt.month
            if dt.year != now.year:
                fields["year"] = dt.year
        date = spoken.spoken_date(lang, **fields,
                                  declension=_DECLENSION.get(_region_key(lang)))
        if include_weekday:
            return f"{spoken.spoken_date(lang, weekday=dt.weekday())}, {date}"
        return date
    except spoken.UnsupportedForm:
        return None
