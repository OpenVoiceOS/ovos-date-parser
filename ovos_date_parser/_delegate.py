"""Map the arguments of a legacy writer to a ``chronologia.spoken`` call.

``delegated_writer`` returns the spoken text, or None when the caller must
take its legacy per-language path: chronologia has no writer for the tag, it
raises UnsupportedForm, or the shape is not in ``DELEGATED``.
"""
import re
from datetime import datetime
from enum import IntEnum
from functools import lru_cache
from typing import Optional

from chronologia import spoken
from linguatag import default_region, standardize_lang
from ovos_number_parser import pronounce_number
from ovos_number_parser.util import GrammaticalGender

from ovos_date_parser.common import duration_count, primary_language, writer_lang

#: The shapes that chronologia writes, by language and region ("pt" and
#: "pt-PT" are "pt-PT"). A language joins a set only after its parity run has
#: no difference that a cited rule does not explain.
_PT = frozenset({"pt-PT", "pt-BR"})
_IT = frozenset({"it-IT", "it-CH"})
_NL = frozenset({"nl-NL", "nl-BE"})
_DE = frozenset({"de-DE", "de-AT", "de-CH"})
_FR = frozenset({"fr-FR", "fr-CA", "fr-BE", "fr-CH"})
_ES = frozenset({"es-ES", "es-MX", "es-AR"})
_DA = frozenset({"da-DK"})
_NB = frozenset({"nb-NO"})
_NN = frozenset({"nn-NO"})
_KAB = frozenset({"kab-DZ"})
_SV = frozenset({"sv-SE", "sv-FI"})
_CS = frozenset({"cs-CZ"})
_ID = frozenset({"id-ID"})
_MS = frozenset({"ms-MY"})
_TR = frozenset({"tr-TR"})
_GL = frozenset({"gl-ES"})
_AN = frozenset({"an-ES"})
_RO = frozenset({"ro-RO", "ro-MD"})
_AST = frozenset({"ast-ES"})
_OC = frozenset({"oc-FR"})
_PL = frozenset({"pl-PL"})
_RU = frozenset({"ru-RU"})
_UK = frozenset({"uk-UA"})
_EU = frozenset({"eu-ES"})
_EN = frozenset({"en-US", "en-GB", "en-AU", "en-IN", "en-CA", "en-IE", "en-NZ",
                 "en-ZA"})
# fr-CH: chronologia says "huitante" for 80, legacy "quatre-vingts"
_FR_NUMBERS = _FR - {"fr-CH"}
_TIMES = _FR | _DE | _NL | _ES | _DA | _NB | _NN | _EN | _ID | _MS | _SV | _TR | _IT
DELEGATED = {
    "time_24h": _PT | _TIMES | _KAB | _GL | _AST | _AN | _OC | _RO | _PL | _RU | _CS | _UK,
    "time_24h_hour": _PT | _TIMES | _KAB | _GL | _AST | _AN | _OC | _RO | _PL | _RU | _CS | _UK,
    "time_clock": _PT | _IT,
    "time_phrase": _PT | _TIMES | _KAB | _GL | _AST | _AN | _OC | _RO | _PL | _RU | _CS | _UK,
    "time_period": _PT | _TIMES | _KAB | _GL | _AST | _AN | _OC | _RO | _PL | _RU | _CS | _UK,
    "date": (_PT | _IT | _NL | _DE | _ES | _FR_NUMBERS | _GL | _AST | _AN
             | _OC | _RO | _EU),
    "year": (_PT | _IT | _NL | _DE | _ES | _FR_NUMBERS | _SV | _GL | _AST
             | _AN | _OC | _RO | _PL | _EU | _CS),
}

#: Swedish minutes of the 12-hour reading that keep the legacy text, by
#: region. de.wikibooks "Schwedisch: Uhrzeit" oldid 721858 lists only the
#: 5-minute grid; Språktidningen 2023-09-12 gives "21 minuter över" and "9
#: minuter i halv" but no reading for the minutes 31 to 34, 36 to 39 and 59,
#: no "en" form for 21 ("tjugoett": wikibooks) and none for 1. chronologia
#: writes digits there, and "tjugoen".
_LEGACY_MINUTES = dict.fromkeys(
    _SV, frozenset({1, 21, 31, 32, 33, 34, 36, 37, 38, 39, 59}))

#: The Swedish day periods of the legacy text, by first hour.
_SV_PERIODS = ((22, "på natten"), (18, "på kvällen"), (12, "på eftermiddagen"),
               (3, "på morgonen"), (0, "på natten"))


def _swedish_legacy_clock(dt: datetime, use_ampm: bool) -> str:
    """The legacy 12-hour text of a minute in ``_LEGACY_MINUTES``: "tjugoen
    minuter över tre", "tjugofem minuter i fyra"."""
    if dt.minute < 30:
        unit = " minut över " if dt.minute == 1 else " minuter över "
        text = pronounce_number(dt.minute, lang="sv") + unit
        hour = dt.hour
    else:
        text = pronounce_number(60 - dt.minute, lang="sv") + " minuter i "
        hour = (dt.hour + 1) % 12
    if hour in (1, 13):
        text += "ett"
    else:
        text += pronounce_number(hour % 12 or 12, lang="sv")
    if use_ampm:
        text += " " + next(word for start, word in _SV_PERIODS
                           if dt.hour >= start)
    return text


#: Czech keeps the legacy text where chronologia differs and no source rules
#: the cell: the hour 2 and 22 ("dva", chronologia "dvě"), the minutes 0 to
#: 9 ("oh jedna", "nula jedna"), "čtvrt po", "půl po" and "třičtvrtě na",
#: "a.m." and "p.m." (chronologia "v noci"), and the 24-hour hours below 10
#: ("nula nula jedenáct").
_CS_QUARTERS = {15: "čtvrt po ", 30: "půl po "}


def _czech_legacy_clock(dt: datetime, use_24hour: bool, use_ampm: bool) -> str:
    def say(number):
        return pronounce_number(number, lang="cs")

    if use_24hour:
        hour = say(dt.hour) if dt.hour >= 10 else f"{say(0)} {say(dt.hour)}"
        if dt.minute == 0:
            return f"{hour} sto"
        if dt.minute < 10:
            return f"{hour} {say(0)} {say(dt.minute)}"
        return f"{hour} {say(dt.minute)}"
    if dt.minute == 0 and dt.hour in (0, 12):
        return "půlnoc" if dt.hour == 0 else "poledne"
    hour = dt.hour % 12 or 12
    if dt.minute in _CS_QUARTERS:
        text = _CS_QUARTERS[dt.minute] + say(hour)
    elif dt.minute == 45:
        text = "třičtvrtě na " + say((dt.hour + 1) % 12 or 12)
    elif dt.minute == 0:
        text = say(hour)
        if not use_ampm:
            return text + " hodin"
    elif dt.minute < 10:
        text = f"{say(hour)} oh {say(dt.minute)}"
    else:
        text = f"{say(hour)} {say(dt.minute)}"
    if use_ampm:
        text += " p.m." if dt.hour > 11 else " a.m."
    return text


def _czech_clock(lang: str, dt: datetime, use_24hour: bool,
                 use_ampm: bool) -> str:
    if use_24hour:
        if dt.hour >= 10 and dt.hour != 22 and dt.minute:
            return spoken.spoken_time(lang, dt.hour, dt.minute)
    elif (not use_ampm and dt.minute >= 10 and dt.minute not in (15, 30, 45)
            and dt.hour % 12 != 2):
        return spoken.spoken_time(lang, dt.hour, dt.minute, clock="12h")
    return _czech_legacy_clock(dt, use_24hour, use_ampm)


class TimeVariantCA(IntEnum):
    """The Catalan clock registers: DEFAULT reads the watch ("les quatre i
    quinze"), BELL and FULL_BELL count the quarters toward the next hour ("un
    quart de cinc"), SPANISH_LIKE reads "les quatre i quart"."""
    DEFAULT = 0
    BELL = 1
    FULL_BELL = 2
    SPANISH_LIKE = 3


_CA_VARIANT_NAMES = {
    "default": TimeVariantCA.DEFAULT,
    "watch": TimeVariantCA.DEFAULT,
    "standard": TimeVariantCA.SPANISH_LIKE,
    "central": TimeVariantCA.SPANISH_LIKE,
    "spanish_like": TimeVariantCA.SPANISH_LIKE,
    "quarts": TimeVariantCA.BELL,
    "bell": TimeVariantCA.BELL,
    "quarts_full": TimeVariantCA.FULL_BELL,
    "full_bell": TimeVariantCA.FULL_BELL,
}


def _catalan_variant(variant) -> TimeVariantCA:
    """A member, a member name, an alias or a value; anything else is
    DEFAULT."""
    if isinstance(variant, str):
        key = variant.strip()
        return (_CA_VARIANT_NAMES.get(key.lower())
                or TimeVariantCA.__members__.get(key.upper(),
                                                 TimeVariantCA.DEFAULT))
    if isinstance(variant, int) and variant in tuple(TimeVariantCA):
        return TimeVariantCA(variant)
    return TimeVariantCA.DEFAULT


def _ca(number: int) -> str:
    return pronounce_number(number, lang="ca")


def _catalan_hour(hour: int) -> str:
    """The hour 0 to 11 with its article; 1 and 2 are feminine."""
    return {0: "les dotze", 1: "la una", 2: "les dues"}.get(
        hour, f"les {_ca(hour)}")


def _catalan_period(table, hour: int) -> str:
    return next((text for start, text in table if hour >= start), "")


# (first hour, words); an hour with no row has no words
_CA_PERIODS = ((21, " de la nit"), (19, " del vespre"), (13, " de la tarda"),
               (12, " del migdia"), (6, " del matí"), (1, " de la matinada"),
               (0, " de la nit"))
_CA_BELL_PERIODS = ((21, " de la nit"), (19, " del vespre"),
                    (13, " de la tarda"), (12, " del migdia"), (11, ""),
                    (6, " del matí"), (1, " de la matinada"), (0, " de la nit"))
_CA_NEXT_PERIODS = ((21, " de la nit"), (20, ""), (18, " del vespre"),
                    (12, " de la tarda"), (11, " del migdia"),
                    (5, " del matí"), (1, ""), (0, " de la matinada"))
_CA_NEXT_HOUR = {0: ("de dotze", 11, " del migdia", " de la nit"),
                 1: ("d'una", 12, " de la tarda", " de la matinada"),
                 2: ("de dues", 13, " de la tarda", " de la nit"),
                 11: ("d'onze", 22, " de la nit", " del matí")}
_CA_QUARTS = ("un quart", "dos quarts", "tres quarts")
# (last minute, words) of the FULL_BELL register, from minute 7 to 58
_CA_FULL_BELL = ((8, "mig quart"), (11, "mig quart passat"),
                 (13, "mig quart ben passat"), (16, "un quart"),
                 (19, "un quart tocat"), (21, "un quart ben tocat"),
                 (23, "un quart i mig"), (26, "un quart i mig passat"),
                 (28, "un quart i mig ben passat"), (31, "dos quarts"),
                 (34, "dos quarts tocats"), (36, "dos quarts ben tocats"),
                 (38, "dos quarts i mig"), (41, "dos quarts i mig passats"),
                 (43, "dos quarts i mig ben passats"), (46, "tres quarts"),
                 (49, "tres quarts tocats"), (51, "tres quarts ben tocats"),
                 (53, "tres quarts i mig"), (56, "tres quarts i mig passats"),
                 (58, "tres quarts i mig ben passats"))
_CA_TO_NEXT_HOUR = frozenset({35, 40, 45, 50, 55})


def _catalan_to_next_hour(quarts: str, hour: int) -> str:
    """``quarts`` "de" the next hour, with the period of ``hour``."""
    following = (hour + 1) % 12
    if following in _CA_NEXT_HOUR:
        name, at, period, other = _CA_NEXT_HOUR[following]
        return f"{quarts} {name}{period if hour == at else other}"
    return (f"{quarts} de {_ca(following)}"
            + _catalan_period(_CA_NEXT_PERIODS, hour))


def _catalan_bell(dt: datetime) -> str:
    minute = dt.minute
    if minute < 15:
        if minute in (7, 8):
            return _catalan_to_next_hour("mig quart", dt.hour)
        text = _catalan_hour(dt.hour % 12)
        if minute == 0:
            text += " en punt"
        elif minute == 1:
            text += " i un minut"
        else:
            text += f" i {_ca(minute)} minuts"
        return text + _catalan_period(_CA_BELL_PERIODS, dt.hour)
    quarts, rest = _CA_QUARTS[minute // 15 - 1], minute % 15
    if rest in (7, 8):
        quarts += " i mig"
    elif rest == 1:
        quarts += " i un minut"
    elif rest:
        quarts += f" i {_ca(rest)} minuts"
    return _catalan_to_next_hour(quarts, dt.hour)


def _catalan_full_bell(dt: datetime) -> str:
    minute = dt.minute
    if 7 <= minute <= 58:
        quarts = next(text for last, text in _CA_FULL_BELL if minute <= last)
        return _catalan_to_next_hour(quarts, dt.hour)
    hour = (dt.hour + (minute == 59)) % 12
    text = _catalan_hour(hour)
    one = "a" if hour == 1 else "es"
    if minute == 0:
        text += " en punt"
    elif 1 < minute < 5:
        text += " tocad" + one
    elif minute < 7:
        text += " ben tocad" + one
    if dt.hour == 0:
        return text + (" de la matinada" if hour == 1 else " de la nit")
    if dt.hour < 6:
        return text + (" del matí" if hour == 6 else " de la matinada")
    if dt.hour < 12:
        return text + " del matí"
    if dt.hour == 12:
        return text + (" de la tarda" if hour == 1 else " del migdia")
    if dt.hour < 19:
        return text + (" del vespre" if hour == 7 else " de la tarda")
    if dt.hour < 21:
        return text + (" de la nit" if hour == 9 else " del vespre")
    return text + " de la nit"


def _catalan_spanish_like(dt: datetime) -> str:
    minute, hour = dt.minute, dt.hour
    if minute in _CA_TO_NEXT_HOUR:
        minute, hour = minute - 60, hour + 1
    if hour in (0, 12):
        text = "les dotze"
    elif hour in (1, 13):
        text = "la una"
    else:
        # the masculine "dos": "les dos i deu"
        text = "les " + _ca(hour if hour < 13 else hour - 12)
    if minute == 15:
        return text + " i quart"
    if minute == 30:
        return text + " i mitja"
    if minute == -15:
        return text + " menys quart"
    if minute > 0:
        return f"{text} i {_ca(minute)}"
    if minute < 0:
        return f"{text} {_ca(minute)}"
    return text


_CA_24H = {1: "la una", 2: "les dues", 21: "les vint-i-una",
           22: "les vint-i-dues"}


def _catalan_watch(dt: datetime, use_24hour: bool, use_ampm: bool) -> str:
    if use_24hour:
        text = _CA_24H.get(dt.hour, f"les {_ca(dt.hour)}")
        return f"{text} i {_ca(dt.minute)}" if dt.minute else text
    text = _catalan_hour(dt.hour % 12)
    text += f" i {_ca(dt.minute)}" if dt.minute else " en punt"
    if use_ampm:
        text += _catalan_period(_CA_PERIODS, dt.hour)
    return text


#: The 12-hour watch register takes chronologia for the minutes 1 to 14,
#: where "les" or "la" before its phrase equals the legacy text. With the day
#: period, the hours 13, 14, 21 and 22 keep the legacy period ("de la tarda",
#: chronologia "de la nit" and "del vespre").
_CA_PERIOD_LEGACY_HOURS = frozenset({13, 14, 21, 22})


def time_ca(dt: datetime, use_24hour: bool, use_ampm: bool,
            variant=None) -> str:
    variant = _catalan_variant(variant)
    if variant == TimeVariantCA.BELL:
        return _catalan_bell(dt)
    if variant == TimeVariantCA.FULL_BELL:
        return _catalan_full_bell(dt)
    if variant == TimeVariantCA.SPANISH_LIKE:
        return _catalan_spanish_like(dt)
    if (not use_24hour and 1 <= dt.minute <= 14
            and not (use_ampm and dt.hour in _CA_PERIOD_LEGACY_HOURS)):
        text = spoken.spoken_time("ca", dt.hour, dt.minute, clock="12h", style="phrase",
                                  period=use_ampm)
        return ("la " if text.startswith("una") else "les ") + text
    return _catalan_watch(dt, use_24hour, use_ampm)


#: Spanish: the spoken hour 12 keeps the period of the legacy writer. DPD
#: 'hora' 2.1: "No es correcta la expresión doce de la tarde, usada en lugar
#: de doce de la mañana, del día o del mediodía"; DPD 'mediodía': "doce de la
#: mañana". "de la mañana" comes first, and no source rules "del mediodía"
#: for 12:01 to 12:59 or for a phrase that names the hour 12 ("doce menos
#: cuarto"). chronologia writes "del mediodía" for the whole hour.
_PERIOD_TEXT = dict.fromkeys(_ES, {"del mediodía": "de la mañana"})
#: Italian keeps the legacy "della mattina": Treccani "mattina", "alle otto,
#: alle dieci della (o di) m.", puts it first. chronologia writes "di
#: mattina" (CLDR it).
_PERIOD_TEXT.update(dict.fromkeys(_IT, {"di mattina": "della mattina"}))

#: German hours whose day period keeps the legacy word, by region and hour.
#: Gottschewski, Uhrzeiten: "nachts: ... 22:00〜6:00 位"; CLDR de evening1
#: 18:00-24:00 ("abends"). Both sources name the hours 22 and 23, and
#: neither ranks its word first, so the legacy "nachts" stays.
_HOUR_PERIOD_TEXT = dict.fromkeys(
    _DE, {22: ("abends", "nachts"), 23: ("abends", "nachts")})
#: Brazilian hours 5 and 18 with a phrase that names the next hour keep the
#: period of the moment ("seis menos um quarto da madrugada" at 05:45), the
#: legacy text. chronologia names the period of the next hour, a design
#: ruling for pt-PT with no source; no source rules pt-BR either way.
_HOUR_PERIOD_TEXT["pt-BR"] = {5: ("da manhã", "da madrugada"),
                              18: ("da noite", "da tarde")}

#: The 12-hour minutes that take the reading of another region, by region:
#: (that region, the minutes). chronologia pt-BR has no source for the
#: quarter hours, the minutes before the hour or "em ponto" and writes digits
#: ("meia-noite e quinze"). No source rules the legacy "meia-noite e um
#: quarto" for Brazil either, so the legacy shape stays: the pt-PT reading,
#: whose number words for these minutes are the same in pt-BR. At :30 the
#: sources disagree: Cunha & Cintra 2017 p. 385 "No Brasil, em lugar de
#: meio-dia e meia (hora), diz-se normalmente meio-dia e meio" (chronologia),
#: Senado Federal, "Manual de Comunicação", "Hora": "Use meio-dia e meia (e
#: não meio-dia e meio)" (legacy), so the legacy "meio-dia e meia" stays.
_PHRASE_REGION = {
    "pt-BR": ("pt-PT", frozenset({0, 15, 30, 35, 40, 45, 50, 55}))}

#: Italian 12-hour minutes that keep the legacy words, by region and minute:
#: (the minute that chronologia reads, its words, the legacy words). Crusca
#: 24272 quotes Zingarelli, "sono le nove e tre quarti, o le dieci meno un
#: quarto", and GDLI, "E un quarto; e tre quarti [...] – Meno un quarto": both
#: put "e tre quarti" first. At :30 Crusca 48 has "le tre e mezza" and "alle
#: tre e trenta", Crusca 2968 (GDLI) "le dodici e trenta"; no source ranks
#: them, so the legacy "e trenta" stays.
_MINUTE_TEXT = dict.fromkeys(_IT, {30: (30, "e mezza", "e trenta"),
                                   45: (15, "e un quarto", "e tre quarti")})

#: Regions that read the minutes 1 to 9 with "zero" ("una e zero cinque"),
#: the legacy text. No saved source reads these minutes either way.
_ZERO_MINUTES = _IT

#: Italian hour 12 after noon without a day period keeps the legacy "dodici":
#: Crusca 2968, "alle dodici e mezza (12.30)"; Treccani "mezzogiorno", "è m. e
#: un quarto". No source ranks them.
_HOUR_TWELVE_TEXT = dict.fromkeys(_IT, ("mezzogiorno", "dodici"))

#: German quarter hours that keep the legacy word before the next hour, by
#: region and minute: the word replaces "halb" in the half-hour phrase
#: ("viertel eins", "dreiviertel eins"). openthesaurus marks both "viertel
#: nach (zwölf)" and "viertel (eins)" as regional, so the legacy form stays
#: at :15. At :45 it marks "dreiviertel (eins)" "österr., süddt.", so de-AT
#: keeps it; the other regions read "Viertel vor (eins)", unmarked.
_QUARTER_WORDS = dict.fromkeys(_DE, {15: "viertel"})
_QUARTER_WORDS["de-AT"] = {15: "viertel", 45: "dreiviertel"}

#: German hour 0 on the 12-hour clock keeps the legacy "null Uhr": Duden
#: "Mitternacht" lists "null Uhr, vierundzwanzig Uhr, zwölf Uhr nachts", the
#: legacy form first. chronologia writes "zwölf Uhr".
_HOUR_ZERO_TEXT = dict.fromkeys(_DE, ("zwölf Uhr", "null Uhr"))

#: Spanish "ayer", "hoy" and "mañana", by region and day offset. They are the
#: legacy words, and chronologia has no form for them.
_RELATIVE_DAYS = dict.fromkeys(_ES, {-1: "ayer", 0: "hoy", 1: "mañana"})
_RELATIVE_DAYS.update(dict.fromkeys(_PT, {-1: "ontem", 0: "hoje", 1: "amanhã"}))
_RELATIVE_DAYS.update(dict.fromkeys(_GL, {-1: "onte", 0: "hoxe", 1: "mañá"}))
_RELATIVE_DAYS.update(dict.fromkeys(_AST, {-1: "ayeri", 0: "güei", 1: "mañana"}))
#: Carrera 2010, "Elements bàsics de llengua occitana", p. 17, 15.3: "ièr",
#: "uèi", "deman".
_RELATIVE_DAYS.update(dict.fromkeys(_OC, {-1: "ièr", 0: "uèi", 1: "deman"}))
_RELATIVE_DAYS.update(dict.fromkeys(_RO, {-1: "ieri", 0: "azi", 1: "mâine"}))

#: Languages whose weekday and month names come from chronologia (CLDR es:
#: lowercase, as DPD 'fecha' 2.a writes them; pt: lowercase, Acordo
#: Ortográfico de 1990, Base XIX 1.º b); ast: lowercase, ALLA Gramática I.3
#: puts a capital only at the start, after a stop and on proper names, and
#: writes "el seis de xineru", "los llunes"; an: lowercase, Academia
#: Aragonesa de la Lengua, Ortografía de l'aragonés 9.6 a), "Los nombres
#: d'os días d'a semana, meses y estacions de l'anyo: mierques, abril,
#: hibierno"; ro: lowercase, Krieb-Stoian 2026 p. 19, "numele [...]
#: zilelor săptămânii şi ale lunilor anului nu se scriu cu literă mare").
_NAME_LANGS = frozenset({"an", "ast", "es", "gl", "oc", "pt", "ro"})

#: Danish noon and midnight, by (region, hour, minute, shape). CLDR da
#: dayPeriod midnight "midnat"; Studieskolen "Hvad er klokken?": "middag"
#: (noon), "Noon is 12:00". chronologia writes "tolv" and "tolv om natten".
_LEGACY_TEXT = {
    ("da-DK", 0, 0, "time_phrase"): "midnat",
    ("da-DK", 0, 0, "time_period"): "midnat",
    ("da-DK", 12, 0, "time_phrase"): "middag",
}

#: Dutch midnight without a day period: no saved source rules "Middernacht"
#: or "twaalf uur" for 00:00 (CLDR nl names midnight only with a period), so
#: the legacy text stays. With a period chronologia writes "middernacht".
for _region in _NL:
    _LEGACY_TEXT[(_region, 0, 0, "time_phrase")] = "Middernacht"

#: Swedish midnight and noon: no saved source rules the 12-hour reading of
#: 00:00 and 12:00 ("middag" is the meal, Wiktionary sv "middag"), so the
#: legacy "midnatt" and "middag" stay.
for _region in _SV:
    for _shape in ("time_phrase", "time_period"):
        _LEGACY_TEXT[(_region, 0, 0, _shape)] = "midnatt"
        _LEGACY_TEXT[(_region, 12, 0, _shape)] = "middag"

#: Galician 01:00 on the 24-hour clock keeps the legacy text: chronologia
#: writes "unha" with no source, and no source reads the hour either way.
_LEGACY_TEXT[("gl-ES", 1, 0, "time_24h_hour")] = "a unha cero cero"
#: Asturian 01:00, the same: chronologia writes the bare "una" with no source.
_LEGACY_TEXT[("ast-ES", 1, 0, "time_24h_hour")] = "la una cero cero"

#: Norwegian Bokmål midnight and noon, by (region, hour, minute, shape).
#: CLDR 49 nb dayPeriods midnight "midnatt" (chronologia writes "tolv" for the
#: phrase at 00:00). No saved source gives a word for 12:00: "middag" is the
#: legacy text.
# Spanish midnight with a period keeps the legacy "madrugada": CLDR es
# morning1 from 00:00 (madrugada) and DPD "hora" 2.1, "de la madrugada (desde
# la medianoche hasta que amanece)". DPD 2.2 "doce de la noche" glosses the
# number 0 only and does not rank the period.
_LEGACY_TEXT.update({(region, 0, 0, "time_period"): "las doce de la madrugada"
                     for region in _ES})
#: German midnight without a day period: Duden and CLDR de name 00:00
#: "Mitternacht", as chronologia writes it with a period; without one it
#: writes "zwölf Uhr".
for _region in _DE:
    _LEGACY_TEXT[(_region, 0, 0, "time_phrase")] = "Mitternacht"
_LEGACY_TEXT.update({
    ("nb-NO", 0, 0, "time_phrase"): "midnatt",
    ("nb-NO", 12, 0, "time_phrase"): "middag",
    ("nb-NO", 12, 0, "time_period"): "middag",
})

#: Norwegian Nynorsk keeps the legacy text where no saved source rules it:
#: "midnatt" and "middag" at 00:00 and 12:00, "ein" for the minute 1
#: (chronologia writes "eitt"), and the day periods with "om" (chronologia
#: writes "på natta", "på ettermiddagen", "på kvelden").
for _region in _NN:
    for _shape in ("time_phrase", "time_period"):
        _LEGACY_TEXT[(_region, 0, 0, _shape)] = "midnatt"
        _LEGACY_TEXT[(_region, 12, 0, _shape)] = "middag"
_NN_PERIODS = ((22, "om natta"), (18, "om kvelden"), (12, "om ettermiddagen"),
               (3, "om morgonen"), (0, "om natta"))


def _nynorsk_clock(lang: str, dt: datetime, use_24hour: bool,
                   use_ampm: bool) -> str:
    if use_24hour:
        text = spoken.spoken_time(lang, dt.hour, dt.minute)
    else:
        text = spoken.spoken_time(lang, dt.hour, dt.minute, clock="12h")
    if dt.minute == 1:
        text = text.removesuffix("eitt") + "ein"
    if use_ampm and not use_24hour:
        text += " " + next(word for start, word in _NN_PERIODS
                           if dt.hour >= start)
    return text

#: English midnight and noon, by (region, hour, minute, shape). OALD
#: "midnight" ("12 o'clock at night") and "noon" ("12 o'clock in the middle of
#: the day"); chronologia writes "twelve o'clock" for the phrase, and
#: "midday" at 12:00 in en-AU (CLDR en-AU).
for _region in _EN:
    for _shape in ("time_phrase", "time_period"):
        _LEGACY_TEXT[(_region, 0, 0, _shape)] = "midnight"
        _LEGACY_TEXT[(_region, 12, 0, _shape)] = "noon"

#: Indonesian and Malay midnight and noon, by (region, hour, minute, shape):
#: the legacy "tengah malam" and "tengah hari" (chronologia writes "pukul dua
#: belas" for the phrase).
for _region in _ID | _MS:
    for _shape in ("time_phrase", "time_period"):
        _LEGACY_TEXT[(_region, 0, 0, _shape)] = "tengah malam"
        _LEGACY_TEXT[(_region, 12, 0, _shape)] = "tengah hari"

#: Turkish midnight and noon without a day period, by (region, hour, minute,
#: shape): the legacy "gece yarısı" and "öğle" (CLDR tr dayPeriods name both;
#: chronologia writes them only with a period and says "on iki" without).
_LEGACY_TEXT[("tr-TR", 0, 0, "time_phrase")] = "gece yarısı"
_LEGACY_TEXT[("tr-TR", 12, 0, "time_phrase")] = "öğle"

#: The 12-hour reading by region: the style of chronologia.spoken_time, and
#: the minutes that take the "phrase" style instead. English reads the clock
#: as digits ("one twenty-two", "nine oh five": English Wikipedia "Date and
#: time notation in the United States": "9:45 a.m. is usually pronounced
#: 'nine forty-five'") and keeps "quarter" and "half" at 15, 30 and 45
#: (OALD "quarter", "half past two"). Other regions read the phrase.
_TIME_STYLES = dict.fromkeys(_EN, ("digits", {15: "phrase", 30: "phrase",
                                              45: "phrase"}))
_TIME_STYLES.update(dict.fromkeys(_ID | _MS | _TR, ("digits", {})))
#: German reads the clock as digits ("zehn Uhr fünf": Duden "Uhr", "elf Uhr
#: sieben"), the legacy shape, and the quarter and the half hour as phrases
#: (DWDS "Viertel": "Viertel ... nach, vor zehn"; DWDS "halb": "halb zwölf").
_TIME_STYLES.update(dict.fromkeys(_DE, ("digits", {15: "phrase", 30: "phrase",
                                                   45: "phrase"})))
_DEFAULT_TIME_STYLE = ("phrase", {})

#: The marks of the 12-hour clock that chronologia leaves to the caller (its
#: en spoken.json: the American "a.m." and "p.m." marks), as (before noon,
#: after noon), and the whole-hour word that a mark replaces ("one p.m.").
_AMPM_MARKS = dict.fromkeys(_EN, (" a.m.", " p.m."))
_WHOLE_HOUR_WORDS = dict.fromkeys(_EN, " o'clock")

#: Regions that read the 12-hour phrase for every clock, 24-hour or not: the
#: legacy Kabyle writer speaks the 12-hour cycle, and chronologia says that no
#: source shows the 24-hour hours in Kabyle speech ("telṭac u ..."). The
#: legacy reading shape also starts with the presentative "d" ("d lɛecṛa");
#: chronologia leaves it to the caller (athmanemokraoui, "d lɛecṛa u ṛbeɛ").
_TWELVE_HOUR_ONLY = _KAB
_CLOCK_PREFIX = dict.fromkeys(_KAB, "d ")
_CLOCK_PREFIX.update(dict.fromkeys(_TR, "saat "))

#: Regions whose prefix is dropped before a day period: Turkish "saat altı
#: otuz", but "sabah altı otuz" (CLDR tr pattern B h:mm).
_PREFIX_NOT_BEFORE_PERIOD = _TR


def _turkish_hour_zero(lang: str, minute: int) -> str:
    """The 24-hour reading of 0:MM: "saat sıfır" and the minute words of
    chronologia. It follows the pattern of Balyemez 2008 p. 89; no source
    prints an hour-0 reading, so chronologia refuses it."""
    minutes = spoken.spoken_time(lang, 1, minute).removeprefix("bir").strip()
    return ("saat sıfır " + minutes).strip()

#: Regions whose time takes the standalone reading of chronologia, with the
#: article of the hour: "las siete y cinco", "la una".
_STANDALONE_TIMES = _ES

#: Regions whose date takes the standalone reading of chronologia. German
#: gives the strong ordinal ("Dienstag, einundzwanzigster Mai"), French no
#: comma after the weekday ("jeudi sept mars").
_STANDALONE_DATES = _DE | _FR

#: Languages whose date names the month of a day on or before the reference
#: day in the same month ("lunedì, primo gennaio", "Montag, erster Januar");
#: the others drop it.
_PAST_NAMES_MONTH = _IT | _DE | _FR | _EU

#: Languages whose date names the month of every day ("dinsdag, drie mei").
_ALWAYS_NAMES_MONTH = _NL

#: Years whose chronologia text differs from the legacy text by more than a
#: rule explains. Italian: legacy "mille e sessantasei", chronologia
#: "millesessantasei".
_IT_YEARS = (range(1001, 1100),)
#: Dutch: e-ANS 7.1.1.1.2 writes the hundreds of 2100 to 9100 as compounds
#: on "-honderd" ("éénentwintighonderd" and not "tweeduizend honderd"), so
#: the legacy text stays for these eight years.
_NL_YEARS = (range(2100, 9101, 1000),)
_LEGACY_YEARS = {"it-IT": _IT_YEARS, "it-CH": _IT_YEARS,
                 "nl-NL": _NL_YEARS, "nl-BE": _NL_YEARS}


#: The Galician 12-hour clock. chronologia reads from a source only the whole
#: hour, "e cuarto" and "e media"; it writes the other minutes as digits
#: ("oito vinte e cinco"), and no saved source reads them or a "menos" form
#: either way. So the legacy shape stays: "e" and the minute, "menos" and the
#: next hour on the 5-minute grid from 35 on, and the day period of the hour
#: that the phrase names, "da mañá" up to 12 (no source sets the bounds). The
#: hour word is chronologia's, feminine like "hora" (RAG Normas 16.1
#: "dous/dúas"; RAG Dicionario "hora", "substantivo feminino").
_GL_TO_NEXT_HOUR = {35: "vinte e cinco", 40: "vinte", 45: "cuarto",
                    50: "dez", 55: "cinco"}
_GL_MINUTES = {0: "", 15: " e cuarto", 30: " e media"}
_GL_PERIODS = ((21, "da noite"), (13, "da tarde"), (6, "da mañá"),
               (0, "da madrugada"))


def _galician_article(text: str) -> str:
    """The article of the hour: "a unha", "as dúas" (the legacy shape)."""
    return ("a " if text.startswith("unha") else "as ") + text


def _galician_clock(lang: str, dt: datetime, use_ampm: bool) -> str:
    hour, minute = dt.hour, dt.minute
    if minute in _GL_TO_NEXT_HOUR:
        hour += 1
        minutes = " menos " + _GL_TO_NEXT_HOUR[minute]
    elif minute in _GL_MINUTES:
        minutes = _GL_MINUTES[minute]
    else:
        minutes = " e " + pronounce_number(minute, lang="gl")
    text = spoken.spoken_time(lang, hour % 24, 0, clock="12h",
                              style="digits") + minutes
    if use_ampm:
        text += " " + next(word for start, word in _GL_PERIODS
                           if hour >= start)
    elif not minute:
        text += " en punto"
    return _galician_article(text)


#: Aragonese number words that keep the legacy form, as (chronologia,
#: legacy). The sources disagree, and none ranks the forms: Ortografía de
#: l'aragonés 7.4 "trenta y uno", "cuaranta y cuatro"; Juanpabl's test in
#: ovos-date-parser #292 "un de chinero", "cuaranta y cuatre"; Omniglot "un /
#: uno", "quatre / quatro", "quatrecientos, quatrocientos", "siete / set";
#: an.wikipedia "as siet d'o maitín". No source writes "vintiún" or
#: "vintiuno". The other words are chronologia's: Omniglot "catorce", no "y"
#: after the hundreds (Ortografía 7.4 "ciento diez") or after "mil" (#292
#: "dos mil vinte").
_AN_WORDS = {"uno": "un", "vintiuno": "vintiún", "vintiuna": "vintiún",
             "cuatro": "cuatre", "vinticuatro": "vinticuatre",
             "cuatrocientos": "cuatrecientos",
             "siete": "siet", "decisiete": "decisiet",
             "vintisiete": "vintisiet"}
_AN_WORD = re.compile(r"\b(" + "|".join(_AN_WORDS) + r")\b")


def _aragonese_numbers(text: str) -> str:
    return _AN_WORD.sub(lambda match: _AN_WORDS[match[1]], text)


#: The Aragonese 12-hour clock. Gobierno de Aragón, "El aragonés en el aula
#: 1", p. 67, reads the whole hour "As tres oradas" and the minutes 10, 15,
#: 30, 40 and 45 as phrases ("Diez d'as cuatro", "O cuarto d'as seis", "meya
#: ta las nueu", "Vente ta as seis", "O cuarto ta las zinco"): chronologia
#: writes these. No source reads the other minutes, the hour 1 ("una orada",
#: "d'a una", "ta a una") or a day period bound, so these keep the legacy
#: text, and the clock has no day period.
_AN_PHRASE_MINUTES = frozenset({0, 10, 15, 30, 40, 45})


def _aragonese_clock(lang: str, dt: datetime) -> str:
    minute = dt.minute
    if minute in _AN_PHRASE_MINUTES:
        text = spoken.spoken_time(lang, dt.hour, minute, clock="12h",
                                  style="phrase")
        if "una" not in text.split():
            return text if minute else "as " + text
    hour = dt.hour % 12 or 12
    next_hour = hour % 12 + 1
    if minute == 30:
        return f"Ye la meya pa las {_aragonese_hour(next_hour)}"
    if minute == 45:
        return f"Son los tres cuartos pa las {_aragonese_hour(next_hour)}"
    if minute > 30:
        hour = next_hour
        minutes = " menos " + _aragonese_cardinal(lang, 60 - minute)
    else:
        minutes = " y " + _aragonese_cardinal(lang, minute) if minute else ""
    if hour == 1:
        return "Ye la una" + minutes
    return f"Son las {_aragonese_hour(hour)}" + minutes


def _aragonese_cardinal(lang: str, number: int) -> str:
    return _aragonese_numbers(spoken.spoken_year(lang, number))


def _aragonese_hour(hour: int) -> str:
    return spoken.spoken_time("an", hour, 0, clock="24h")


def _aragonese_24h(lang: str, dt: datetime) -> str:
    """The digits reading; the whole hour keeps the legacy "en punto"."""
    hour, _, minutes = spoken.spoken_time(lang, dt.hour,
                                          dt.minute).partition(" ")
    if dt.hour > 12:
        hour = _aragonese_numbers(hour)
    if not dt.minute:
        return hour + " en punto"
    return hour + " " + _aragonese_numbers(minutes)


#: The Asturian 12-hour clock. The ALLA Gramática (2001) reads the whole hour
#: bare: "son les siete", "son les dos". ast.wikipedia prose gives "y cuartu",
#: "y media" and "menos cuartu". No saved source reads the other minutes or
#: the other "menos" forms, so they keep the legacy shape: "y" and the
#: minute, "menos" and the next hour on the 5-minute grid from 35 on. The day
#: period is that of the hour the phrase names, "de la mañana" up to 12 (no
#: source sets the bounds). The hour word is chronologia's.
_AST_TO_NEXT_HOUR = {35: "venticinco", 40: "venti", 45: "cuartu", 50: "diez",
                     55: "cinco"}
_AST_MINUTES = {0: "", 15: " y cuartu", 30: " y media"}
_AST_PERIODS = ((21, "de la nueche"), (13, "de la tarde"), (6, "de la mañana"),
                (0, "de la madrugada"))


def _asturian_article(text: str) -> str:
    """The article of the hour: "la una", "les dos"."""
    return ("la " if text.startswith("una") else "les ") + text


def _asturian_clock(lang: str, dt: datetime, use_ampm: bool) -> str:
    hour, minute = dt.hour, dt.minute
    if minute in _AST_TO_NEXT_HOUR:
        hour += 1
        minutes = " menos " + _AST_TO_NEXT_HOUR[minute]
    elif minute in _AST_MINUTES:
        minutes = _AST_MINUTES[minute]
    else:
        minutes = " y " + pronounce_number(minute, lang="ast")
    text = spoken.spoken_time(lang, hour % 24, 0, clock="12h",
                              style="phrase") + minutes
    if use_ampm:
        text += " " + next(word for start, word in _AST_PERIODS
                           if hour >= start)
    return _asturian_article(text)


#: The Occitan 12-hour clock is chronologia's, after oc.wikipedia
#: "Lengadocian" (oldid 2493718): "Xh15: es/son X ora(s) (passada(s) d'/e)
#: un quart", "entre Xh31 e Xh59: es/son X+1 oras mens/manca + nombre de
#: minutas". No source reads the quarter after midnight and noon, so 00:15
#: and 12:15 keep the legacy "e quart". The day period is that of the moment,
#: with none in the hours 0 and 12 (the legacy rule; no source sets the
#: bounds). The word "de l'après-miègjorn" is that of the same page.
_OC_PERIODS = ((22, "de la nuèch"), (19, "del ser"),
               (12, "de l'après-miègjorn"), (0, "del matin"))


def _occitan_clock(lang: str, dt: datetime, use_ampm: bool) -> str:
    if dt.minute == 15 and dt.hour % 12 == 0:
        text = spoken.spoken_time(lang, dt.hour, 0, clock="12h") + " e quart"
    else:
        text = spoken.spoken_time(lang, dt.hour, dt.minute, clock="12h",
                                  style="phrase")
    if use_ampm and dt.hour % 12:
        text += " " + next(word for start, word in _OC_PERIODS
                           if dt.hour >= start)
    return text


def _occitan_24h(lang: str, dt: datetime) -> str:
    """The 24-hour reading. No source reads it; the legacy text stays where
    chronologia differs: "mièjanuèch e onze", "miègjorn e mièg" and "cinc
    oras zèro zèro"."""
    if dt.hour % 12 == 0 and dt.minute:
        minutes = ("mièg" if dt.minute == 30
                   else spoken.spoken_year(lang, dt.minute))
        return spoken.spoken_time(lang, dt.hour, 0) + " e " + minutes
    text = spoken.spoken_time(lang, dt.hour, dt.minute)
    return text if dt.minute or dt.hour % 12 == 0 else text + " zèro zèro"


#: The Romanian 12-hour minutes that keep the legacy "și" and the same hour.
#: Krieb-Stoian 2026 p. 292 prints "fără" up to 25 minutes ("patru fără
#: douăzeci şi cinci") and with "două minute", but no source prints "fără"
#: with 26 to 29 minutes, "fără una" or "fără douăzeci și una".
_RO_LEGACY_MINUTES = frozenset({31, 32, 33, 34, 39, 59})
#: The day period of a phrase with "fără" is that of the hour it names
#: ("șase fără un sfert dimineața" at 05:45), the legacy text. chronologia
#: names the period of the moment. No saved source sets the bounds.
_RO_PERIODS = ((22, "noaptea"), (18, "seara"), (12, "după-amiaza"),
               (6, "dimineața"), (0, "noaptea"))


def _romanian_clock(lang: str, dt: datetime, use_ampm: bool) -> str:
    hour, minute = dt.hour, dt.minute
    if minute in _RO_LEGACY_MINUTES:
        text = spoken.spoken_time(lang, hour, 15, clock="12h",
                                  style="phrase").removesuffix(" și un sfert")
        text += " și " + pronounce_number(minute, lang="ro",
                                          gender=GrammaticalGender.FEMININE)
    else:
        if not use_ampm or minute <= 30:
            return spoken.spoken_time(lang, hour, minute, clock="12h",
                                      style="phrase", period=use_ampm)
        text = spoken.spoken_time(lang, hour, minute, clock="12h",
                                  style="phrase")
        hour = (hour + 1) % 24
    if use_ampm:
        text += " " + next(word for start, word in _RO_PERIODS
                           if hour >= start)
    return text


#: The Polish clock. en.wikipedia "Date and time notation in Poland": "In a
#: speech hours are usually divided in quarters", "Quarters, halves and
#: "to"/"past" notation are used exclusively in speech and exclusively with
#: 12-hour times, such that 13:16 might be read as [...] kwadrans po pierwszej
#: [...] it may only be pronounced trzynasta szesnaście", "midnight is
#: expressed as dwunasta w nocy". So the 12-hour clock reads the quarter
#: hours as phrases (chronologia, after the same page and elon.io: "wpół do
#: ósmej", "kwadrans po trzeciej", "za kwadrans piąta"), and the other minutes
#: as the 24-hour digits, the legacy text. A whole hour is the bare ordinal:
#: PWN Poradnia 19038 reads "o 8.00" as "o ósmej". The whole hours 13 to 23
#: keep the 24-hour ordinal ("trzynasta"): with no day period, "pierwsza"
#: reads as 01:00, and the page says "24-hour interpretation prevails". No source reads the hour 0
#: or a day period bound, so the hour 0 keeps the legacy "po północy", the
#: phrases that name midnight (23:30, 23:45) keep the digits, and the clock
#: has no day period.
_PL_QUARTERS = frozenset({15, 30, 45})


def _polish_clock(lang: str, dt: datetime, use_24hour: bool) -> str:
    hour, minute = dt.hour, dt.minute
    if not hour:
        if not minute:
            return spoken.spoken_time(lang, 0, 0, clock="12h", style="phrase",
                                      period=True)
        return pronounce_number(minute, lang="pl") + " po północy"
    if not use_24hour and (not minute and hour <= 12
                           or minute in _PL_QUARTERS
                           and (hour, minute) not in ((23, 30), (23, 45))):
        return spoken.spoken_time(lang, hour, minute, clock="12h",
                                  style="phrase")
    return spoken.spoken_time(lang, hour, minute)


#: The Russian clock. Gramota.ru вопрос № 243028: "Время можно передать
#: словами половина девятого утра / вечера"; ruslanguage.ru "How to tell
#: the time in Russian": "Сейчас четверть десятого", "Сейчас пять минут
#: второго"; masterrussian.com "How To Tell Time In Russian": "без пяти минут
#: два (1:55)". Both pages give the rule for every minute of the half hour. No source shows the legacy
#: 12-hour digits ("час ноль пять") or "с четвертью" and "с половиной", so
#: the 12-hour minutes take the phrases of chronologia. chronologia cannot
#: write "час" after "без" (0:31 to 0:59, 12:31 to 12:59), and these minutes
#: keep the legacy text. The whole hours ("час", "девять часов") and the
#: 24-hour clock ("ноль девять ровно") keep the legacy text: the digits of
#: chronologia ("девять ноль-ноль", the minutes "одна", "две") have no saved
#: source.
_RU_HOURS = {2: "часа", 3: "часа", 4: "часа"}
_RU_PERIODS = ((18, "вечера"), (12, "дня"), (4, "утра"), (0, "ночи"))
_RU_QUARTERS = {15: " с четвертью", 30: " с половиной"}


def legacy_time_ru(dt: datetime, use_24hour: bool, use_ampm: bool) -> str:
    """The legacy Russian clock text. A date-time keeps it, because the
    phrases of chronologia do not take the case that "в" asks for."""
    hour, minute = dt.hour, dt.minute
    if use_24hour:
        text = pronounce_number(hour, lang="ru")
        if hour < 10:
            text = "ноль " + text
        if not minute:
            return text + " ровно"
        return text + (" ноль " if minute < 10 else " ") + pronounce_number(
            minute, lang="ru")
    if not minute and hour in (0, 12):
        return "полночь" if hour == 0 else "полдень"
    twelve = hour % 12 or 12
    period = " " + next(word for start, word in _RU_PERIODS
                        if hour >= start) if use_ampm else ""
    if minute == 45:
        nxt = twelve % 12 + 1
        return "без четверти " + ("час" if nxt == 1 else pronounce_number(
            nxt, lang="ru")) + period
    text = "час" if twelve == 1 else pronounce_number(twelve, lang="ru")
    if minute in _RU_QUARTERS:
        return text + _RU_QUARTERS[minute] + period
    if minute:
        return (text + (" ноль " if minute < 10 else " ")
                + pronounce_number(minute, lang="ru") + period)
    if twelve == 1 or use_ampm:
        return text + period
    return text + " " + _RU_HOURS.get(twelve, "часов")


def _russian_clock(lang: str, dt: datetime, use_24hour: bool,
                   use_ampm: bool) -> str:
    if use_24hour or not dt.minute:
        return legacy_time_ru(dt, use_24hour, use_ampm)
    try:
        return spoken.spoken_time(lang, dt.hour, dt.minute, clock="12h",
                                  style="phrase", period=use_ampm)
    except spoken.UnsupportedForm:
        return legacy_time_ru(dt, use_24hour, use_ampm)


#: The Ukrainian clock. Batiuk, "Уживання числівників для позначення часу і
#: дат" (zno.if.ua, citing СУМ-20 and Правопис): the official reading names
#: the hour with the feminine ordinal and the minutes with the cardinal
#: ("сьома п'ятнадцять", "дев'ятнадцята тридцять", "сьома година п'ять
#: хвилин"), on the 12-hour and the 24-hour clock alike; "без чверті сім" is
#: called an error. chronologia writes this. The two adverbs "опівночі" and
#: "опівдні" keep the whole hours 0 and 12 of the 12-hour clock, which
#: "дванадцята година" cannot tell apart without a day period. The page gives
#: no reading of the hour 0 on the 24-hour clock, so it keeps the legacy
#: digits ("нуль нуль двадцять один").
_UK_MIDNIGHT_NOON = {0: "опівночі", 12: "опівдні"}


def _ukrainian_clock(lang: str, dt: datetime, use_24hour: bool,
                     use_ampm: bool) -> str:
    if not use_24hour and not dt.minute and dt.hour in _UK_MIDNIGHT_NOON:
        return _UK_MIDNIGHT_NOON[dt.hour]
    if use_24hour and dt.hour == 0:
        zero = pronounce_number(0, lang="uk")
        if not dt.minute:
            return f"{zero} {zero} рівно"
        minute = pronounce_number(dt.minute, lang="uk")
        return f"{zero} {zero} {zero + ' ' if dt.minute < 10 else ''}{minute}"
    text = spoken.spoken_time(lang, dt.hour, dt.minute,
                              clock="24h" if use_24hour else "12h",
                              period=use_ampm and not use_24hour)
    # ovos-number-parser spells the apostrophe U+0027, chronologia U+02BC
    return text.replace("\u02bc", "'")


#: Arabic minutes that chronologia reads, on the 12-hour clock: the whole
#: hour, the fractions and the minutes to the next hour. Arabic Without
#: Walls, chapter 9, Chart 2: "6:35 ... السابعة إلا خمس وعشرين دقيقة", "6:50
#: ... السابعة إلا عشر دقائق", "6:55 ... السابعة إلا خمس دقائق", "10:57 ...
#: الحادية عشرة إلا ثلاث دقائق", "11:56 ... الثانية عشرة إلا أربع دقائق".
#: The other minutes keep the nominative count after "و" ("وعشرون"), as a
#: time said alone takes: chronologia writes the oblique form ("وعشرين")
#: that the chart prints only after the preposition "على".
_AR_PHRASE_MINUTES = frozenset({0, 15, 20, 30, 35, 50, 55, 56, 57})

#: All The Arabic, "How to Tell Time in Arabic": "إلاّ is used before رُبع and
#: ثُلث ... When preceded by إلاّ these words are in the indefinite
#: accusative", "الساعة الثالثةُ إلا رُبعاً", "الساعة العاشرة إلا ثُلثاً". The
#: spelling with the alif before the tanween is the legacy one; chronologia
#: puts the tanween first ("ربعًا").
_AR_TO_NEXT_HOUR = {40: " إلا ثلثاً", 45: " إلا ربعاً"}

#: The Arabic day period by the first hour it covers. Unicode CLDR ar
#: dayPeriods (format, wide): afternoon1 12:00 to 13:00 "ظهرًا", afternoon2
#: 13:00 to 18:00 "بعد الظهر". The alif comes before the tanween ("ظهراً"), as
#: in the noon text at 12:00 and in the other period words; chronologia puts
#: the tanween first. Arabic Without Walls, chapter 9, Chart 1: "In
#: the morning (approx. 3am until 11:59 am) في الصَّباح/صَباحاً", and "بَعْدَ
#: الظـُّهْر" from 12:01 pm. Before 03:00 the sources disagree (CLDR night2
#: "ليلاً", Arabic Without Walls "مساءً" until 2am), so the legacy "صباحاً" stays.
_AR_PERIODS = ((18, "مساءً"), (13, "بعد الظهر"), (12, "ظهراً"), (0, "صباحاً"))


def time_ar(dt: datetime, use_24hour: bool, use_ampm: bool) -> str:
    """The spoken Arabic clock. The 24-hour reading, midnight "منتصف الليل"
    and noon "الظهر" keep the legacy text: no source gives another."""
    minutes = " و" + duration_count(dt.minute, "minute", "ar") if dt.minute else ""
    if use_24hour:
        return pronounce_number(dt.hour, lang="ar") + minutes
    if dt.minute == 0 and dt.hour == 0:
        return "منتصف الليل"
    if dt.minute == 0 and dt.hour == 12:
        # Arabic Wikipedia, "نظام 12 ساعة": "الثانية عشرة ظهراً (12PM)"
        return "الساعة الثانية عشرة ظهراً" if use_ampm else "الظهر"
    if dt.minute in _AR_TO_NEXT_HOUR:
        text = spoken.spoken_time("ar", (dt.hour + 1) % 24, 0, clock="12h",
                                  style="phrase") + _AR_TO_NEXT_HOUR[dt.minute]
    elif dt.minute in _AR_PHRASE_MINUTES:
        text = spoken.spoken_time("ar", dt.hour, dt.minute, clock="12h",
                                  style="phrase")
    else:
        text = spoken.spoken_time("ar", dt.hour, 0, clock="12h",
                                  style="phrase") + minutes
    if use_ampm:
        text += " " + next(word for start, word in _AR_PERIODS
                           if start <= dt.hour)
    return text


#: Euskaltzaindia Araua 35, "Orduak nola esan", decision 1: "ordu bata, ordu
#: biak, hirurak, laurak, bostak, seiak, zazpiak"
_EU_HOURS = {1: "ordu bata", 2: "ordu biak", 3: "hirurak", 4: "laurak",
             5: "bostak", 6: "seiak", 7: "zazpiak", 8: "zortziak",
             9: "bederatziak", 10: "hamarrak", 11: "hamaikak", 12: "hamabiak"}

#: Araua 35, decision 2: the plural mark goes on erdi only, "ordu bat eta
#: erdiak", "hiru eta erdiak"
_EU_HALF_HOURS = {1: "ordu bat", 2: "ordu bi"}

#: The Basque 24-hour readings that chronologia does not write: it raises
#: UnsupportedForm for the hour 0, and drops "ordu" before 2 ("biak"), where
#: Araua 35 prints "ordu biak". Araua 35, section 5 c), the formal reading:
#: "Zero ordua / orena eta hogeita hamarrean".
_EU_24H_HOURS = {0: "zero ordua", 2: "ordu biak"}

#: The part of the day by the first hour said that it covers. Araua 35 and
#: the EBE entry "orduak nola esan": "00:00, gaueko nahiz gauerdiko
#: hamabiak", "goiz(ald)eko ordu bata" (01:00), "goizeko 11,30etan",
#: "Eguardiko amabiak laurden gutxitan", "arratsaldeko 5etan", "iluntzeko
#: 8etatik 11k arte".
_EU_PERIODS = ((20, "iluntzeko"), (13, "arratsaldeko"), (12, "eguerdiko"),
               (1, "goizeko"), (0, "gaueko"))


def time_eu(dt: datetime, use_24hour: bool, use_ampm: bool) -> str:
    """The spoken Basque clock. chronologia writes the 24-hour reading of
    the hours 1 and 3 to 23; it raises UnsupportedForm for the phrase style
    and the day periods, so the 12-hour clock is the legacy text."""
    if use_24hour:
        if dt.hour not in _EU_24H_HOURS:
            return spoken.spoken_time("eu", dt.hour, dt.minute)
        text = _EU_24H_HOURS[dt.hour]
        if dt.minute:
            text += " eta " + pronounce_number(dt.minute, lang="eu")
        return text
    minute = dt.minute
    # after half past the minutes count down to the next hour
    hour = (dt.hour + (minute > 30)) % 12 or 12
    text = _EU_HOURS[hour]
    if minute == 15:
        text += " eta laurden"
    elif minute == 30:
        half = _EU_HALF_HOURS.get(hour) or pronounce_number(hour, lang="eu")
        text = half + " eta erdiak"
    elif minute == 45:
        text += " laurden gutxi"
    elif minute > 30:
        text += " " + pronounce_number(60 - minute, lang="eu") + " gutxi"
    elif minute:
        text += " eta " + pronounce_number(minute, lang="eu")
    if use_ampm:
        said_hour = (dt.hour + (minute > 30)) % 24
        return next(word for start, word in _EU_PERIODS
                    if start <= said_hour) + " " + text
    return text + " puntuan" if minute == 0 else text


def time_inessive_eu(dt: datetime, use_24hour: bool, use_ampm: bool) -> str:
    """The Basque time in the inessive case, the "at" form of a date and
    time. Araua 35, "Orduak nola esan": the hour takes the plural inessive
    ("ordu batean", "bietan", "hiruretan"), erdi and laurden take it after
    "eta" ("bost eta erdietan"; EBE: "hirurak eta laurdenetan"), "gutxi"
    takes -tan ("Bostak laurden gutxitan"), and a minute takes the singular
    inessive ("seiak eta bostean", "laurak eta hogeian"). "puntuan" follows
    the inflected hour ("zazpietan puntuan", Elhuyar, "en punto")."""
    time = time_eu(dt, use_24hour, use_ampm)
    on_the_hour = time.endswith(" puntuan")
    time = time.removesuffix(" puntuan")
    if time.endswith(" gutxi"):
        time += "tan"
    elif time.endswith(" erdiak"):
        time = time[:-len("ak")] + "etan"
    elif time.endswith(" laurden"):
        time += "etan"
    elif " eta " in time:
        if time.endswith("r"):
            time += "rean"
        elif time.endswith("a"):
            time += "n"
        elif time.endswith(("e", "i", "o", "u")):
            time += "an"
        else:
            time += "ean"
    elif time.endswith("ordu bata"):
        time = time[:-len("a")] + "ean"
    elif time == "zero ordua":
        time += "n"
    else:
        time = time[:-len("ak")] + "etan"
    return time + " puntuan" if on_the_hour else time


def genitive_year_pl(dt: datetime) -> str:
    """The year of a Polish date: the genitive ordinal of chronologia
    without "roku". PWN Poradnia 22882: "trzydziesty czerwca dwa tysiące
    dwudziestego trzeciego roku"; "Jeśli tego określenia nie ma, także należy
    to przy głośnym odczytywaniu uszanować"."""
    year = abs(dt.year)
    # PWN 22882: the thousands stay cardinal before a remainder
    thousands, rest = divmod(year, 1000) if year > 9999 else (0, year)
    if not rest:
        return pronounce_number(dt.year, lang="pl", ordinals=True)
    words = spoken.spoken_date("pl", year=rest).removesuffix(" roku")
    if thousands:
        words = pronounce_number(thousands * 1000, lang="pl") + " " + words
    return "minus " + words if dt.year < 0 else words


_ALIAS_WRITERS = frozenset({"id", "ms"})


@lru_cache(maxsize=1024)
def chronologia_tag(shape: str, lang: str) -> Optional[str]:
    """The tag to give ``chronologia.spoken`` for ``shape``, or None when the
    legacy path must answer. A region with no row in ``DELEGATED`` (pt-AO,
    it-SM) takes the language reading, as the legacy writers do."""
    regions = frozenset().union(*DELEGATED.values())
    if primary_language(lang) == "no":
        lang = "nb" + standardize_lang(lang.strip())[2:]  # "no-NO" is "nb-NO"
    # a macrolanguage code ("zsm") reads as the language of its writer, only
    # for the languages whose legacy module is gone
    alias = writer_lang(lang)
    for tag in (lang.strip(), primary_language(lang),
                alias if alias in _ALIAS_WRITERS else None):
        if not tag or not spoken.writes(tag):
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
            shape = "time_period" if use_ampm else "time_phrase"
        else:
            shape = "time_24h" if dt.minute else "time_24h_hour"
    lang = chronologia_tag(shape, lang)
    if lang is None:
        return None
    try:
        if shape.startswith("time"):
            if _region_key(lang) in _TWELVE_HOUR_ONLY:
                use_24hour = False
            fixed = _LEGACY_TEXT.get(
                (_region_key(lang), dt.hour, dt.minute, shape))
            if fixed:
                return fixed
            if (not use_24hour
                    and dt.minute in _LEGACY_MINUTES.get(_region_key(lang), ())):
                return _swedish_legacy_clock(dt, use_ampm)
            standalone = _region_key(lang) in _STANDALONE_TIMES
            region = _region_key(lang)
            prefix = _CLOCK_PREFIX.get(region, "")
            zero = dt.minute < 10 and region in _ZERO_MINUTES
            if region in _CS:
                return _czech_clock(lang, dt, use_24hour, use_ampm)
            if region in _GL:
                if not use_24hour:
                    return _galician_clock(lang, dt, use_ampm)
                return _galician_article(spoken.spoken_time(lang, dt.hour,
                                                            dt.minute))
            if region in _AN:
                if use_24hour:
                    return _aragonese_24h(lang, dt)
                return _aragonese_clock(lang, dt)
            if region in _OC:
                if use_24hour:
                    return _occitan_24h(lang, dt)
                return _occitan_clock(lang, dt, use_ampm)
            if region in _AST:
                if not use_24hour:
                    return _asturian_clock(lang, dt, use_ampm)
                return _asturian_article(spoken.spoken_time(lang, dt.hour,
                                                            dt.minute))
            if region in _NN:
                return _nynorsk_clock(lang, dt, use_24hour, use_ampm)
            if region in _PL:
                return _polish_clock(lang, dt, use_24hour)
            if region in _RU:
                return _russian_clock(lang, dt, use_24hour, use_ampm)
            if region in _UK:
                return _ukrainian_clock(lang, dt, use_24hour, use_ampm)
            if region in _RO and not use_24hour:
                return _romanian_clock(lang, dt, use_ampm)
            if use_24hour:
                if region in _TR and dt.hour == 0:
                    return _turkish_hour_zero(lang, dt.minute)
                text = spoken.spoken_time(lang, dt.hour, dt.minute,
                                          standalone=standalone)
                if zero:
                    # the first " e " joins the hour and the minute
                    text = text.replace(" e ", " e zero ", 1)
                return prefix + text
            if use_ampm and region in _PREFIX_NOT_BEFORE_PERIOD:
                prefix = ""
            default, by_minute = _TIME_STYLES.get(region, _DEFAULT_TIME_STYLE)
            style = by_minute.get(dt.minute, default)
            minute = dt.minute
            minute, old_words, new_words = _MINUTE_TEXT.get(region, {}).get(
                minute, (minute, "", ""))
            quarter = _QUARTER_WORDS.get(region, {}).get(minute)
            if quarter:
                minute = 30
            marks = _AMPM_MARKS.get(region)
            # a mark of the caller replaces the period words of chronologia
            other, minutes = _PHRASE_REGION.get(region, (lang, ()))
            text = spoken.spoken_time(other if dt.minute in minutes else lang,
                                      dt.hour, minute, clock="12h",
                                      style=style,
                                      period=use_ampm and marks is None,
                                      standalone=standalone)
            if quarter:
                text = quarter + text.removeprefix("halb")
            if old_words:
                text = text.replace(old_words, new_words)
            if zero:
                text = text.replace(" e ", " e zero ", 1)
            if dt.hour == 12 and dt.minute and not use_ampm \
                    and region in _HOUR_TWELVE_TEXT:
                text = text.replace(*_HOUR_TWELVE_TEXT[region], 1)
            if use_ampm:
                for old, new in _PERIOD_TEXT.get(region, {}).items():
                    text = text.replace(old, new)
                old, new = _HOUR_PERIOD_TEXT.get(region, {}).get(
                    dt.hour, ("", ""))
                if old and text.endswith(old):
                    text = text.removesuffix(old) + new
            if dt.hour == 0 and region in _HOUR_ZERO_TEXT:
                text = text.replace(*_HOUR_ZERO_TEXT[region], 1)
            if use_ampm and marks:
                text = text.removesuffix(_WHOLE_HOUR_WORDS.get(region, ""))
                return prefix + text + marks[dt.hour >= 12]
            return prefix + text
        if bc or not 1 <= dt.year <= 9999:
            return None
        if any(dt.year in years
               for years in _LEGACY_YEARS.get(_region_key(lang), ())):
            return None
        aragonese = _region_key(lang) in _AN
        if shape == "year":
            year = spoken.spoken_year(lang, dt.year)
            return _aragonese_numbers(year) if aragonese else year
        # "today", "tomorrow" and "yesterday" are legacy words; Aragonese has
        # none and shortens the date
        if (now is not None and not aragonese
                and abs((dt.date() - now.date()).days) <= 1):
            return _RELATIVE_DAYS.get(_region_key(lang), {}).get(
                (dt.date() - now.date()).days)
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
        if _region_key(lang) in _STANDALONE_DATES:
            if include_weekday:
                fields["weekday"] = dt.weekday()
            return spoken.spoken_date(lang, **fields, standalone=True)
        date = spoken.spoken_date(lang, **fields)
        if aragonese:
            date = _aragonese_numbers(date)
        if include_weekday:
            weekday = spoken.spoken_date(lang, weekday=dt.weekday())
            return f"{weekday}, {date}"
        return date
    except spoken.UnsupportedForm:
        return None



def delegated_name(kind: str, lang: str, value: int) -> Optional[str]:
    """The name of a weekday (0 is Monday), a month (1 is January) or a day
    of the month, with ``kind`` "weekday", "month" or "day", or None when the
    legacy path answers."""
    if primary_language(lang) not in _NAME_LANGS:
        return None
    tag = chronologia_tag("date", lang)
    if tag is None:
        return None
    name = spoken.spoken_date(tag, **{kind: value})
    return _aragonese_numbers(name) if _region_key(tag) in _AN else name
