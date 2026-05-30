from datetime import datetime
from unittest.mock import MagicMock

from transforms.aggregate import aggregate_by_source


def test_aggregate_by_source_組裝邏輯():
    # ---- 1. 導演假資料:假裝資料庫 SUM/GROUP BY 之後回了這兩筆 ----
    fake_rows = [
        ("核能", 2000.0, 1900.0),
        ("太陽能", 500.0, 300.0),
    ]

    # ---- 2. 假扮 cursor:它的 fetchall() 會回上面那兩筆 ----
    fake_cursor = MagicMock()
    fake_cursor.fetchall.return_value = fake_rows

    # ---- 3. 假扮 conn:它的 conn.cursor() 進到 with 之後給出 fake_cursor ----
    fake_conn = MagicMock()
    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor

    # ---- 4. 真正呼叫「你的」函式,餵假的 conn ----
    ft = datetime(2026, 5, 30, 12, 0)
    pt = datetime(2026, 5, 30, 11, 30)
    result = aggregate_by_source(
        fake_conn, snapshot_id=42, fetched_at=ft, publish_time=pt
    )

    # ---- 5. 驗收:你有沒有把 row 正確組成 tuple、欄位順序對、三個參數補對 ----
    assert result == [
        (42, ft, pt, "核能", 2000.0, 1900.0),
        (42, ft, pt, "太陽能", 500.0, 300.0),
    ]


def test_aggregate_by_source_空資料():
    """DB 沒回任何 row 時,要回空 list,不能炸"""
    fake_cursor = MagicMock()
    fake_cursor.fetchall.return_value = []

    fake_conn = MagicMock()
    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor

    result = aggregate_by_source(
        fake_conn, 1, datetime(2026, 1, 1), datetime(2026, 1, 1)
    )

    assert result == []
