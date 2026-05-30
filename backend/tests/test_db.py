from datetime import datetime, date

from fetcher.db import parse_tw_datetime, parse_tw_date


# ---- parse_tw_datetime ----


def test_parse_tw_datetime_normal():
    """正常情況:民國年帶星期幾,要轉成西元 datetime"""
    result = parse_tw_datetime("115.05.30(六)00:40")
    assert result == datetime(2026, 5, 30, 0, 40)


def test_parse_tw_datetime_empty():
    """空字串要回 None,不能炸"""
    assert parse_tw_datetime("") is None


def test_parse_tw_datetime_garbage():
    """壞資料要回 None,不能炸(函式裡有 try/except)"""
    assert parse_tw_datetime("不是日期") is None


# ---- parse_tw_date ----


def test_parse_tw_date_normal():
    """正常情況:民國年日期轉成西元 date"""
    result = parse_tw_date("115.05.28")
    assert result == date(2026, 5, 28)


def test_parse_tw_date_empty():
    """空字串要回 None"""
    assert parse_tw_date("") is None
