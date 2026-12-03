# -*- coding: utf-8 -*-
"""Routing ``extract_datetime`` through chronologia.

chronologia answers a stretch of time; this signature answers an instant, so
the routing has to choose one. These pin the choice for each shape a span can
take, and the boundaries of which locales are routed at all.

The anchor is a Tuesday at 13:04. Expected values are derived from it by hand.
"""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest
from ovos_utils.time import now_local

from chronologia import DAY_PARTS

from ovos_date_parser import (CHRONOLOGIA_LOCALES, _daypart_bands,
                              extract_datetime)

ANCHOR = datetime(2017, 6, 27, 13, 4)


def when(text, lang, **kw):
    got = extract_datetime(text, lang, anchorDate=ANCHOR, **kw)
    return None if got is None else got[0]


# zh and ja read no clock yet: https://github.com/TigreGotico/chronologia/issues/1639
UNREAD_CLOCK = {"zh", "ja"}


def _clock_langs():
    return [pytest.param(lang, marks=pytest.mark.xfail(
                strict=True,
                reason="https://github.com/TigreGotico/chronologia/issues/1639"))
            if lang in UNREAD_CLOCK else lang
            for lang in sorted(CHRONOLOGIA_LOCALES)]


@pytest.mark.parametrize("lang", _clock_langs())
def test_a_routed_locale_reads_an_iso_clock(lang):
    assert when("23:30", lang) == datetime(2017, 6, 27, 23, 30)


@pytest.mark.parametrize("text,lang", [("u 23:30", "hr"), ("o 23:30", "sk"),
                                       ("в 23:30", "ru"), ("о 23:30", "uk")])
def test_the_at_preposition_is_consumed(text, lang):
    """The marker belongs to the reading, not to the leftover text."""
    got = extract_datetime(text, lang, anchorDate=ANCHOR)
    assert got[0] == datetime(2017, 6, 27, 23, 30)
    assert got[1] == ""


@pytest.mark.parametrize("lang", _clock_langs())
def test_midnight_rolls_forward(lang):
    """00:00 has already gone at 13:04, so it names tomorrow."""
    assert when("00:00", lang) == datetime(2017, 6, 28, 0, 0)


@pytest.mark.parametrize("text,lang", [("в полдень", "ru"), ("опівдні", "uk")])
def test_noon_has_gone_so_it_names_tomorrow(text, lang):
    assert when(text, lang) == datetime(2017, 6, 28, 12, 0)


@pytest.mark.parametrize("text,lang,expected", [
    # the ru and uk night band is 00:00-04:00 (CLDR night1), middle 02:00;
    # the night of a day starts on its evening, so its small hours fall on
    # the next date
    ("сегодня ночью", "ru", datetime(2017, 6, 28, 2, 0)),
    ("завтра ночью", "ru", datetime(2017, 6, 29, 2, 0)),
    ("сьогодні вночі", "uk", datetime(2017, 6, 28, 2, 0)),
    ("завтра вночі", "uk", datetime(2017, 6, 29, 2, 0)),
])
def test_the_night_is_the_coming_night(text, lang, expected):
    """ru "ночь": "Часть суток от захода до восхода солнца, от вечера до
    утра" (gramota.ru, s.v. ночь, 1); uk "ніч": "Частина доби від заходу до
    сходу сонця, з вечора до ранку" (СУМ-11, s.v. ніч)."""
    assert extract_datetime(text, lang, anchorDate=ANCHOR) == [expected, ""]


def test_the_ukrainian_ob_is_consumed():
    got = extract_datetime("об 11 вечора", "uk", anchorDate=ANCHOR)
    assert got == [datetime(2017, 6, 27, 23, 0), ""]


def test_a_lone_hour_takes_its_next_twelve_hour_reading():
    """An hour from 1 to 12 with no part of the day takes whichever of its
    two readings comes next: 11 said at 13:04 is 23:00 today."""
    assert when("об 11", "uk") == datetime(2017, 6, 27, 23, 0)


COUNTED_DAY_OFFSETS = [
    # 27 June + 3 days, and 27 June - 3 days, at the anchor's 13:04
    ("za 3 dny", "cs", datetime(2017, 6, 30, 13, 4)),
    ("před 3 dny", "cs", datetime(2017, 6, 24, 13, 4)),
    ("za 3 dana", "hr", datetime(2017, 6, 30, 13, 4)),
    ("prije 3 dana", "hr", datetime(2017, 6, 24, 13, 4)),
    ("o 3 dni", "sk", datetime(2017, 6, 30, 13, 4)),
    ("pred 3 dňami", "sk", datetime(2017, 6, 24, 13, 4)),
    ("через 3 дня", "ru", datetime(2017, 6, 30, 13, 4)),
    ("3 дня назад", "ru", datetime(2017, 6, 24, 13, 4)),
    ("через 3 дні", "uk", datetime(2017, 6, 30, 13, 4)),
    ("3 дні тому", "uk", datetime(2017, 6, 24, 13, 4)),
    # 27 June + 14 days is 11 July
    ("za 2 týdny", "cs", datetime(2017, 7, 11, 13, 4)),
    ("za 2 tjedna", "hr", datetime(2017, 7, 11, 13, 4)),
    ("o 2 týždne", "sk", datetime(2017, 7, 11, 13, 4)),
]


@pytest.mark.parametrize("text,lang,expected", COUNTED_DAY_OFFSETS)
def test_a_counted_offset_in_days_keeps_the_anchor_clock(text, lang,
                                                          expected):
    """A counted offset is arithmetic on the anchor, clock included."""
    assert when(text, lang) == expected


@pytest.mark.parametrize("text,lang,expected", COUNTED_DAY_OFFSETS)
def test_default_time_does_not_overwrite_a_counted_offset(text, lang,
                                                          expected):
    assert when(text, lang, default_time=time(8, 0)) == expected


@pytest.mark.parametrize("text,lang,expected", [
    # next week opens on Monday 3 July, so its Friday is 7 July; last week
    # opens on Monday 19 June, so its Friday is 23 June
    ("v pátek příští týden", "cs", datetime(2017, 7, 7)),
    ("v pátek minulý týden", "cs", datetime(2017, 6, 23)),
    ("u petak sljedeći tjedan", "hr", datetime(2017, 7, 7)),
    ("u petak prošli tjedan", "hr", datetime(2017, 6, 23)),
    ("v piatok budúci týždeň", "sk", datetime(2017, 7, 7)),
    ("v piatok minulý týždeň", "sk", datetime(2017, 6, 23)),
])
def test_a_weekday_of_next_or_last_week_is_that_calendar_week(text, lang,
                                                               expected):
    assert when(text, lang) == expected


@pytest.mark.parametrize("text,lang", [("za 2 sata", "hr"), ("o 2 hodiny", "sk")])
def test_an_offset_in_hours_names_the_moment(text, lang):
    """"in two hours" names an instant, so the time of day is the answer."""
    assert when(text, lang) == datetime(2017, 6, 27, 15, 4)


@pytest.mark.parametrize("text,lang", [
    ("sutra", "hr"), ("zajtra", "sk"),
])
def test_a_bare_day_starts_at_midnight(text, lang):
    assert when(text, lang) == datetime(2017, 6, 28, 0, 0)


@pytest.mark.parametrize("text,lang", [
    ("sutra", "hr"), ("zajtra", "sk"),
])
def test_default_time_fills_a_day_the_phrase_left_open(text, lang):
    assert when(text, lang, default_time=time(8, 0)) == datetime(2017, 6, 28, 8, 0)


@pytest.mark.parametrize("text,lang", [("za 2 sata", "hr"), ("o 2 hodiny", "sk")])
def test_default_time_does_not_overwrite_an_offset(text, lang):
    """"in two hours" has already fixed a moment; a default must not move it.

    ``default_time`` supplies the time of day a phrase left unsaid. An offset
    shorter than a day did not leave it unsaid.
    """
    assert when(text, lang, default_time=time(8, 0)) == datetime(2017, 6, 27, 15, 4)


@pytest.mark.parametrize("text,lang", [
    ("2 hodiny 30 minut", "cs"),
    ("2 sata 30 minuta", "hr"),
    ("2 hodiny 30 minút", "sk"),
])
def test_a_bare_length_is_not_a_date(text, lang):
    """"two and a half hours" names a length, not a point in time.

    Routing ruling 3: a bare duration is not a date. A counted offset with a
    direction word ("za 2 hodiny") names one, and is asserted above.
    """
    assert extract_datetime(text, lang, anchorDate=ANCHOR) is None


@pytest.mark.parametrize("lang", sorted(CHRONOLOGIA_LOCALES))
def test_no_text_is_no_date(lang):
    assert extract_datetime(None, lang, anchorDate=ANCHOR) is None
    assert extract_datetime("", lang, anchorDate=ANCHOR) is None


@pytest.mark.parametrize("lang", ["lb"])
def test_no_text_is_no_date_on_an_unrouted_locale(lang):
    """The contract does not depend on routing."""
    assert lang not in CHRONOLOGIA_LOCALES
    assert extract_datetime(None, lang, anchorDate=ANCHOR) is None
    assert extract_datetime("", lang, anchorDate=ANCHOR) is None


@pytest.fixture
def route_en(monkeypatch):
    """Route en through chronologia, which reads its parts of the day with
    the default bands (night 21:00 to 06:00)."""
    import ovos_date_parser
    monkeypatch.setattr(ovos_date_parser, "CHRONOLOGIA_LOCALES",
                        CHRONOLOGIA_LOCALES | {"en"})


@pytest.mark.parametrize("text,expected", [
    # the night band 21:00-06:00 cut at midnight is 21:00-24:00, whose
    # middle is 22:30 on the day the band opens
    ("tonight", datetime(2017, 6, 27, 22, 30)),
    ("tomorrow night", datetime(2017, 6, 28, 22, 30)),
])
def test_tonight_is_the_night_of_its_own_day(route_en, text, expected):
    """Wiktionary "tonight": "During the night following the current day;
    during the evening of today." The CLDR day periods for English start
    night1 at 21:00 and morning1 at 00:00, so the night ends at midnight."""
    got = extract_datetime(text, "en", anchorDate=ANCHOR)
    assert got == [expected, ""]


@pytest.mark.parametrize("hour,minute,expected", [
    # before the middle (22:30) of the cut band the middle answers; after it
    # the anchor itself does, so the answer is never a time already gone
    (21, 30, datetime(2017, 6, 27, 22, 30)),
    (22, 31, datetime(2017, 6, 27, 22, 31)),
    (23, 30, datetime(2017, 6, 27, 23, 30)),
    (23, 59, datetime(2017, 6, 27, 23, 59)),
])
def test_tonight_said_late_in_the_night_is_now(route_en, hour, minute,
                                               expected):
    anchor = ANCHOR.replace(hour=hour, minute=minute)
    got = extract_datetime("tonight", "en", anchorDate=anchor)
    assert got == [expected.replace(tzinfo=anchor.tzinfo), ""]


def test_a_croatian_night_said_late_is_now():
    """CLDR hr night1 is 21:00-04:00; cut at midnight its middle is 22:30,
    which has passed at 23:30."""
    assert "hr" in CHRONOLOGIA_LOCALES
    early = extract_datetime("noću", "hr", anchorDate=ANCHOR)
    assert early[0] == datetime(2017, 6, 27, 22, 30, tzinfo=ANCHOR.tzinfo)
    late = ANCHOR.replace(hour=23, minute=30)
    got = extract_datetime("noću", "hr", anchorDate=late)
    assert got[0] == late


@pytest.mark.parametrize("text,lang,hour,minute,expected", [
    # CLDR cs evening1 18:00-22:00, middle 20:00
    ("dnes večer", "cs", 19, 0, datetime(2017, 6, 27, 20, 0)),
    ("dnes večer", "cs", 21, 0, datetime(2017, 6, 27, 21, 0)),
    # CLDR sk afternoon1 12:00-18:00, middle 15:00
    ("popoludní", "sk", 13, 4, datetime(2017, 6, 27, 15, 0)),
    ("popoludní", "sk", 16, 0, datetime(2017, 6, 27, 16, 0)),
])
def test_any_part_of_the_day_said_after_its_middle_is_now(text, lang, hour,
                                                           minute, expected):
    """Before the middle of the band the middle answers; after it the anchor
    does, so the answer is never before the anchor."""
    anchor = ANCHOR.replace(hour=hour, minute=minute)
    got = extract_datetime(text, lang, anchorDate=anchor)
    assert got[0] == expected.replace(tzinfo=anchor.tzinfo)


@pytest.mark.parametrize("text,lang,hour,minute,expected", [
    # tomorrow's evening (CLDR cs evening1 18:00-22:00) has not started
    ("zítra večer", "cs", 21, 0, datetime(2017, 6, 28, 20, 0)),
    # tomorrow's night (CLDR hr night1 21:00-04:00, cut at midnight)
    ("sutra noću", "hr", 23, 30, datetime(2017, 6, 28, 22, 30)),
])
def test_a_part_of_another_day_keeps_its_middle(text, lang, hour, minute,
                                                expected):
    """The anchor answers only a band of the anchor's own day: the same
    clock on another day does not."""
    anchor = ANCHOR.replace(hour=hour, minute=minute)
    got = extract_datetime(text, lang, anchorDate=anchor)
    assert got[0] == expected.replace(tzinfo=anchor.tzinfo)


@pytest.mark.xfail(strict=True, reason="chronologia: reads \"at 3 at night\" "
                   "at 13:04 as 15:00, an afternoon hour, and \"at 1 at night\" as 13:00")
def test_an_hour_inside_the_night_band_keeps_its_own_reading(route_en):
    """3 o'clock at night has passed at 13:04, so it is 03:00 tomorrow; the
    cut at midnight does not move an hour that was said."""
    got = extract_datetime("at 3 at night", "en", anchorDate=ANCHOR)
    assert got[0] == datetime(2017, 6, 28, 3, 0)


def test_a_locale_without_its_own_day_parts_takes_the_default_bands():
    """Asturian has no CLDR day-period rows, so chronologia reads its parts
    of the day with the default bands, and the adapter must know them as
    parts of the day to answer the middle of one."""
    default = {(p.start, p.end) for p in DAY_PARTS.values() if p.lang is None}
    assert (time(6, 0), time(12, 0)) in default
    assert _daypart_bands("ast") == default
    assert _daypart_bands("ast-ES") == default


@pytest.mark.parametrize("text,lang,expected", [
    ("za 2 hodiny", "cs", datetime(2017, 6, 27, 15, 4)),
    ("zítra", "cs", datetime(2017, 6, 28, 0, 0)),
    ("příští týden", "cs", datetime(2017, 7, 3, 0, 0)),
    ("o 23:30", "sk", datetime(2017, 6, 27, 23, 30)),
    ("u 23:30", "hr", datetime(2017, 6, 27, 23, 30)),
    ("sutra", "hr", datetime(2017, 6, 28, 0, 0)),
])
def test_the_readings_that_must_not_move(text, lang, expected):
    """The fence around the change: every one asserted by value.

    A differential can report these as unchanged while both sides are wrong
    together. These say what the answer is.
    """
    got = extract_datetime(text, lang, anchorDate=ANCHOR)
    assert got is not None, text
    assert got[0] == expected
    assert got[1] == ""


@pytest.mark.parametrize("lang", ["lb"])
def test_an_unrouted_locale_keeps_its_own_extractor(lang):
    """Routing is per locale, so the rest are untouched."""
    assert lang not in CHRONOLOGIA_LOCALES


@pytest.mark.parametrize("text,lang,offset", [
    ("za 2 hodiny", "cs", timedelta(hours=2)),
    ("za 2 sata", "hr", timedelta(hours=2)),
    ("o 2 hodiny", "sk", timedelta(hours=2)),
])
def test_with_no_anchor_the_answer_is_in_the_local_zone(text, lang, offset):
    """With no anchor the answer counts from ``now_local()``, as every other
    locale does, so a caller can subtract the two."""
    got = extract_datetime(text, lang)[0]
    now = now_local()
    assert got.utcoffset() == now.utcoffset()
    assert abs(got - now - offset) < timedelta(minutes=1)


PRAGUE = ZoneInfo("Europe/Prague")  # CEST, UTC+2, on 27 June
AWARE_ANCHOR = ANCHOR.replace(tzinfo=PRAGUE)


@pytest.mark.parametrize("text,lang,expected", [
    ("zítra v 8 ráno", "cs", datetime(2017, 6, 28, 8, 0, tzinfo=PRAGUE)),
    ("sutra u 8 ujutro", "hr", datetime(2017, 6, 28, 8, 0, tzinfo=PRAGUE)),
    ("zajtra o 8 ráno", "sk", datetime(2017, 6, 28, 8, 0, tzinfo=PRAGUE)),
    ("za 2 hodiny", "cs", datetime(2017, 6, 27, 15, 4, tzinfo=PRAGUE)),
    ("za 3 dana", "hr", datetime(2017, 6, 30, 13, 4, tzinfo=PRAGUE)),
    ("o 2 hodiny", "sk", datetime(2017, 6, 27, 15, 4, tzinfo=PRAGUE)),
])
def test_an_aware_anchor_keeps_its_zone(text, lang, expected):
    """The wall clock is the anchor's, and so is the zone it is read in."""
    got = extract_datetime(text, lang, anchorDate=AWARE_ANCHOR)[0]
    assert got == expected
    assert got.utcoffset() == timedelta(hours=2)


# Portuguese. Tuesday 27 June 2017 at 13:04 is the anchor. The pt-PT week
# starts on Monday 26 June and the pt-BR week on Sunday 25 June, as the CLDR
# week data gives them. The numbered rulings are those of the chronologia
# disagreement classes.
PT_ROWS = [
    # ruling 12: "this <weekday>" is the next one; Monday 26 June has passed
    ("esta sexta-feira", datetime(2017, 6, 30), None),
    ("esta segunda-feira", datetime(2017, 7, 3), None),
    # class 2b with its article: the calendar week or month one step on
    ("a próxima semana", datetime(2017, 7, 3), datetime(2017, 7, 2)),
    ("o próximo mês", datetime(2017, 7, 1), None),
    ("a última semana", datetime(2017, 6, 19), datetime(2017, 6, 18)),
    # ruling 6: a weekday said on that weekday is today
    ("terça-feira", datetime(2017, 6, 27), None),
    ("na terça-feira", datetime(2017, 6, 27), None),
    # ruling 15: amanhã is Wednesday 28 June, and the weekday agrees
    ("amanhã, quarta-feira", datetime(2017, 6, 28), None),
    # ruling 13: "dia N" is the next such day of a month
    ("no dia 3", datetime(2017, 7, 3), None),
    ("dia 30", datetime(2017, 6, 30), None),
    ("no dia 3 às 10h", datetime(2017, 7, 3, 10, 0), None),
    # ruling 13: "deste mês" and "desta semana" do not roll
    ("o dia 5 deste mês", datetime(2017, 6, 5), None),
    ("a sexta-feira desta semana", datetime(2017, 6, 30), None),
    # ruling 14: ISO week 01 of 2026 holds 1 January, a Thursday, so it
    # opens on Monday 29 December 2025; the last week of 2017 holds
    # Thursday 28 December and opens on Monday 25 December
    ("a primeira semana de 2026", datetime(2025, 12, 29), None),
    ("a última semana de 2017", datetime(2017, 12, 25), None),
    # ruling 13: "of the month" rolls once the day has passed; the first
    # Tuesday of June is the 6th, so it is that of July, the 4th
    ("o dia 5 do mês", datetime(2017, 7, 5), None),
    ("a primeira terça-feira do mês", datetime(2017, 7, 4), None),
    # a lone hour takes its next twelve-hour reading after 13:04 (ruling
    # 17), "da noite" puts the hour in the evening, and a named day keeps
    # the spoken hour
    ("às 10 e meia", datetime(2017, 6, 27, 22, 30), None),
    ("às 10 e meia da noite", datetime(2017, 6, 27, 22, 30), None),
    ("amanhã às 10 e meia", datetime(2017, 6, 28, 10, 30), None),
    # a holiday with a part of the day: the CLDR noite of pt runs from
    # 19:00 to midnight and the tarde from 12:00 to 19:00, so their middles
    # are 21:30 and 15:30; Easter 2017 (16 April) has passed, and Easter
    # 2018 is 1 April (dateutil.easter)
    ("no Natal à noite", datetime(2017, 12, 25, 21, 30), None),
    ("na Páscoa à tarde", datetime(2018, 4, 1, 15, 30), None),
    # class 1: a counted offset keeps the anchor's clock
    ("daqui a 10 minutos", datetime(2017, 6, 27, 13, 14), None),
    ("há 3 dias", datetime(2017, 6, 24, 13, 4), None),
]


@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("text,expected,brazil", PT_ROWS)
def test_portuguese_routes_to_chronologia(text, expected, brazil, lang):
    want = brazil if lang == "pt-BR" and brazil else expected
    assert extract_datetime(text, lang, anchorDate=ANCHOR) == [want, ""]


@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("text", [
    "o gato é preto",
    # ruling 3: a bare length is not a date
    "10 minutos",
    "daqui a banana minutos",
    # ruling 15: amanhã is Wednesday, so "sexta-feira" names another day
    "amanhã sexta-feira",
])
def test_portuguese_text_with_no_date_is_none(text, lang):
    assert extract_datetime(text, lang, anchorDate=ANCHOR) is None


AR_TEXT = "غدا الساعة الخامسة مساء"


@pytest.mark.parametrize("text,tag,bare", [
    (AR_TEXT, "arz", "ar"), (AR_TEXT, "ary", "ar"),
    (AR_TEXT, "ars", "ar"), (AR_TEXT, "arq", "ar"),
    ("sabah saat 5", "azj", "az"),
    ("tomorrow at 5pm", "en ", "en"), ("amanhã às 17h", "pt\t", "pt"),
])
def test_a_macrolanguage_member_or_padded_tag_reads_as_its_routed_code(
        text, tag, bare):
    expected = when(text, bare)
    assert expected is not None
    assert when(text, tag) == expected


@pytest.mark.parametrize("tag", ["enm", "frr"])
def test_a_language_that_only_shares_a_prefix_with_a_reader_gets_no_reading(tag):
    assert when("tomorrow at 5pm", tag) is None
