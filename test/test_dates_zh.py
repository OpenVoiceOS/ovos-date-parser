from datetime import date, datetime, time

import pytest

from ovos_date_parser import extract_datetime

# zh is read by chronologia. A row chronologia reads differently is a strict
# xfail that names the chronologia issue; the expected value is never changed.
ISSUES = "https://github.com/TigreGotico/chronologia/issues/"
NO_ISSUE = "chronologia reads this differently; no issue filed yet"
ANCHOR = datetime(2026, 5, 24, 12, 0)  # a Sunday
TUESDAY = datetime(2017, 6, 27, 13, 4)


def _xfail(reason):
    return pytest.mark.xfail(strict=True, reason=reason)


@pytest.mark.parametrize("text, expected", [
    ("明天星期几", date(2026, 5, 25)),
    ("明天周几", date(2026, 5, 25)),
    ("今天星期几", date(2026, 5, 24)),
    ("后天星期几", date(2026, 5, 26)),
    ("后天周几", date(2026, 5, 26)),
    ("昨天星期几", date(2026, 5, 23)),
    ("前天星期几", date(2026, 5, 22)),
    ("明天星期幾", date(2026, 5, 25)),
    ("明天週幾", date(2026, 5, 25)),
    ("明天是星期几", date(2026, 5, 25)),
    ("明天礼拜几", date(2026, 5, 25)),
    ("明天 星期几", date(2026, 5, 25)),
    ("后天是星期几", date(2026, 5, 26)),
    ("明天", date(2026, 5, 25)),
])
def test_relative_day_date(text, expected):
    found = extract_datetime(text, "zh-cn", anchorDate=ANCHOR)
    assert found is not None, text
    assert found[0].date() == expected, text


@pytest.mark.parametrize("text, remainder", [
    pytest.param("明天星期几", "几", marks=_xfail(NO_ISSUE)),
    pytest.param("明天周几", "几", marks=_xfail(NO_ISSUE)),
    pytest.param("今天星期几", "几", marks=_xfail(NO_ISSUE)),
    ("明天是星期几", "是星期几"),
    ("明天礼拜几", "礼拜几"),
    pytest.param("明天 星期几", "几", marks=_xfail(NO_ISSUE)),
    ("后天是星期几", "是星期几"),
    ("明天", ""),
    pytest.param("明天星期几，明天星期几", "几，明天星期几",
                 marks=_xfail(NO_ISSUE)),
])
def test_relative_day_remainder(text, remainder):
    found = extract_datetime(text, "zh-cn", anchorDate=ANCHOR)
    assert found is not None, text
    assert found[1] == remainder, text


def test_no_date_reads_nothing():
    assert extract_datetime("你好", "zh-cn", anchorDate=ANCHOR) is None
    assert extract_datetime("星期几", "zh-cn", anchorDate=ANCHOR) is None


def test_default_time_is_given_to_the_date():
    found = extract_datetime("明天星期几", "zh-cn", anchorDate=ANCHOR,
                             default_time=time(8, 15))
    assert found[0] == datetime(2026, 5, 25, 8, 15)


@pytest.mark.parametrize("text", [
    pytest.param("明天下午三点", marks=_xfail(ISSUES + "1615")),
    pytest.param("今天下午3点", marks=_xfail(ISSUES + "1615")),
])
def test_a_clock_is_not_answered_at_midnight(text):
    """The date is read without the clock, so a text with one is not taken."""
    assert extract_datetime(text, "zh-cn", anchorDate=ANCHOR) is None


@pytest.mark.parametrize("text, expected", [
    ("后天", datetime(2017, 6, 29, 0, 0)),
    ("前天", datetime(2017, 6, 25, 0, 0)),
    ("昨天", datetime(2017, 6, 26, 0, 0)),
    # Tuesday 27 June: the week after is 3-9 July, so its Friday is the 7th
    ("下周五", datetime(2017, 7, 7, 0, 0)),
    ("三天后", datetime(2017, 6, 30, 13, 4)),
])
def test_values(text, expected):
    found = extract_datetime(text, "zh", anchorDate=TUESDAY)
    assert found is not None, text
    assert found[0].replace(tzinfo=None) == expected, text
    assert found[1] == "", text
