from datetime import date, datetime, time

import pytest

from ovos_date_parser import extract_datetime

# ja is read by chronologia. A row chronologia reads differently is a strict
# xfail that names the chronologia issue; the expected value is never changed.
ISSUES = "https://github.com/TigreGotico/chronologia/issues/"
NO_ISSUE = "chronologia reads this differently; no issue filed yet"
SUNDAY = datetime(2026, 5, 24, 12, 0)
WEDNESDAY = datetime(2026, 5, 20, 12, 0)
FRIDAY = datetime(2026, 5, 22, 12, 0)
TUESDAY = datetime(2017, 6, 27, 13, 4)


def _xfail(reason):
    return pytest.mark.xfail(strict=True, reason=reason)


@pytest.mark.parametrize("text, anchor, expected", [
    ("次の金曜日は何日", SUNDAY, date(2026, 5, 29)),
    ("次の金曜日", SUNDAY, date(2026, 5, 29)),
    ("次の月曜日", SUNDAY, date(2026, 5, 25)),
    ("今度の金曜日", SUNDAY, date(2026, 5, 29)),
    ("次の金曜日", WEDNESDAY, date(2026, 5, 22)),
    ("今度の金曜日", WEDNESDAY, date(2026, 5, 22)),
    # on a Friday, the next Friday is a week away
    pytest.param("次の金曜日", FRIDAY, date(2026, 5, 29),
                 marks=_xfail(NO_ISSUE)),
    pytest.param("次の金曜", SUNDAY, date(2026, 5, 29),
                 marks=_xfail(NO_ISSUE)),
    # weeks start on Monday (ISO 8601)
    ("来週の金曜日", WEDNESDAY, date(2026, 5, 29)),
    pytest.param("来週金曜日", WEDNESDAY, date(2026, 5, 29),
                 marks=_xfail(NO_ISSUE)),
    ("来週の月曜日", WEDNESDAY, date(2026, 5, 25)),
    pytest.param("来週の金曜日", SUNDAY, date(2026, 5, 29),
                 marks=_xfail(NO_ISSUE)),
    ("先週の金曜日", WEDNESDAY, date(2026, 5, 15)),
    pytest.param("先週の金曜日", SUNDAY, date(2026, 5, 15),
                 marks=_xfail(NO_ISSUE)),
    ("先週の月曜日", WEDNESDAY, date(2026, 5, 11)),
    pytest.param("再来週の金曜日", WEDNESDAY, date(2026, 6, 5),
                 marks=_xfail(NO_ISSUE)),
    pytest.param("再来週金曜日", WEDNESDAY, date(2026, 6, 5),
                 marks=_xfail(NO_ISSUE)),
    ("再来週の月曜日", SUNDAY, date(2026, 6, 1)),
    pytest.param("先々週の金曜日", WEDNESDAY, date(2026, 5, 8),
                 marks=_xfail(NO_ISSUE)),
    ("今週の金曜日", WEDNESDAY, date(2026, 5, 22)),
    ("今週の月曜日", WEDNESDAY, date(2026, 5, 18)),
    ("次の日曜日", WEDNESDAY, date(2026, 5, 24)),
    pytest.param("来週の日曜日", WEDNESDAY, date(2026, 5, 31),
                 marks=_xfail(NO_ISSUE)),
    # Friday after Sunday 24 May
    ("金曜日", SUNDAY, date(2026, 5, 29)),
    ("明日", SUNDAY, date(2026, 5, 25)),
])
def test_weekday_date(text, anchor, expected):
    found = extract_datetime(text, "ja-jp", anchorDate=anchor)
    assert found is not None, text
    assert found[0].date() == expected, text


@pytest.mark.parametrize("text, anchor, remainder", [
    pytest.param("次の金曜日は何日", SUNDAY, "は何日", marks=_xfail(NO_ISSUE)),
])
def test_remainder(text, anchor, remainder):
    found = extract_datetime(text, "ja-jp", anchorDate=anchor)
    assert found is not None, text
    assert found[1] == remainder, text


def test_no_date_reads_nothing():
    assert extract_datetime("こんにちは", "ja-jp", anchorDate=SUNDAY) is None


def test_default_time_is_given_to_the_date():
    found = extract_datetime("次の金曜日", "ja-jp", anchorDate=SUNDAY,
                             default_time=time(8, 15))
    assert found[0].replace(tzinfo=None) == datetime(2026, 5, 29, 8, 15)


@pytest.mark.parametrize("text, expected", [
    ("来週の金曜日の午後3時に会議", datetime(2026, 5, 29, 15, 0)),
    ("次の金曜日 13:00", datetime(2026, 5, 29, 13, 0)),
    ("来週の金曜日１３：００", datetime(2026, 5, 29, 13, 0)),
])
@pytest.mark.xfail(strict=True, reason=ISSUES + "1639")
def test_a_clock_is_read_with_the_date(text, expected):
    found = extract_datetime(text, "ja-jp", anchorDate=SUNDAY)
    assert found is not None, text
    assert found[0].replace(tzinfo=None) == expected, text


@pytest.mark.parametrize("text, expected", [
    ("明後日", datetime(2017, 6, 29, 0, 0)),
    ("昨日", datetime(2017, 6, 26, 0, 0)),
    # Tuesday 27 June: the first Friday after it is the 30th
    ("次の金曜日", datetime(2017, 6, 30, 0, 0)),
    ("三日後", datetime(2017, 6, 30, 13, 4)),
    # the week after is 3-9 July, so its Monday is the 3rd
    ("来週の月曜日", datetime(2017, 7, 3, 0, 0)),
])
def test_values(text, expected):
    found = extract_datetime(text, "ja", anchorDate=TUESDAY)
    assert found is not None, text
    assert found[0].replace(tzinfo=None) == expected, text
