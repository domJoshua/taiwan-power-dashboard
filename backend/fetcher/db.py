import os
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
from datetime import datetime
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).parent.parent.parent / ".env")


def parse_tw_datetime(tw_str: str):
    """把民國年時間字串轉成 datetime，例如 '115.05.30(六)00:40'"""
    if not tw_str:
        return None
    try:
        # 移除星期幾的部分 (六)
        import re

        cleaned = re.sub(r"\(.\)", " ", tw_str).strip()
        # 115.05.30 00:40 → 2026-05-30 00:40
        parts = cleaned.split(" ")
        date_parts = parts[0].split(".")
        year = int(date_parts[0]) + 1911
        month = date_parts[1]
        day = date_parts[2]
        time = parts[1] if len(parts) > 1 else "00:00"
        return datetime.strptime(f"{year}-{month}-{day} {time}", "%Y-%m-%d %H:%M")
    except Exception:
        return None


def parse_tw_date(tw_str: str):
    """把民國年日期字串轉成 date，例如 '115.05.28'"""
    if not tw_str:
        return None
    try:
        parts = tw_str.strip().split(".")
        year = int(parts[0]) + 1911
        return datetime(year, int(parts[1]), int(parts[2])).date()
    except Exception:
        return None


def get_connection():
    """建立資料庫連線"""
    return psycopg2.connect(os.getenv("DATABASE_URL"))


def insert_power_snapshot(conn, records: list, raw_json: dict) -> int:
    """
    寫入系統總覽（ODS）
    records 是 loadpara.txt 回傳的 list，裡面有多個 dict
    回傳新建的 snapshot id
    """
    # 把多個 dict 合併成一個
    data = {}
    for record in records:
        data.update(record)
    data["publish_time"] = parse_tw_datetime(data.get("publish_time"))
    data["yday_date"] = parse_tw_date(data.get("yday_date"))

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO power_snapshots (
                publish_time,
                curr_load, curr_util_rate,
                fore_maxi_sply_capacity, fore_peak_dema_load,
                fore_peak_resv_capacity, fore_peak_resv_rate,
                fore_peak_resv_indicator, fore_peak_hour_range,
                yday_date, yday_maxi_sply_capacity, yday_peak_dema_load,
                yday_peak_resv_capacity, yday_peak_resv_rate,
                yday_peak_resv_indicator,
                real_hr_maxi_sply_capacity, real_hr_peak_time,
                raw_json
            ) VALUES (
                %(publish_time)s,
                %(curr_load)s, %(curr_util_rate)s,
                %(fore_maxi_sply_capacity)s, %(fore_peak_dema_load)s,
                %(fore_peak_resv_capacity)s, %(fore_peak_resv_rate)s,
                %(fore_peak_resv_indicator)s, %(fore_peak_hour_range)s,
                %(yday_date)s, %(yday_maxi_sply_capacity)s, %(yday_peak_dema_load)s,
                %(yday_peak_resv_capacity)s, %(yday_peak_resv_rate)s,
                %(yday_peak_resv_indicator)s,
                %(real_hr_maxi_sply_capacity)s, %(real_hr_peak_time)s,
                %(raw_json)s
            ) RETURNING id, fetched_at
        """,
            {**data, "raw_json": psycopg2.extras.Json(raw_json)},
        )
        conn.commit()
        result = cur.fetchone()
        return result[0], result[1]  # id, fetched_at


def insert_power_unit_snapshots(conn, snapshot_id: int, publish_time: str, units: list):
    """
    寫入機組明細（ODS）
    units 是 genary.json 的 aaData，每筆是一個 list
    """
    rows = []
    current_source = None
    current_sub = None

    for unit in units:
        # 跳過小計列
        if "小計" in str(unit[2]) or "(" in str(unit[3]):
            continue

        # 解析能源別（從 HTML 標籤取出）
        if unit[0] and "<b>" in unit[0]:
            import re

            match = re.search(r"<b>(.*?)</b>", unit[0])
            if match:
                current_source = match.group(1).strip()

        if unit[1]:
            current_sub = unit[1].strip() or current_sub

        rows.append(
            (
                snapshot_id,
                publish_time,
                current_source,
                current_sub,
                unit[2],  # unit_name
                None if unit[3] == "-" else unit[3],  # capacity_mw
                None if unit[4] in ("N/A", "-", "") else unit[4],  # output_mw
                (
                    None if unit[5] in ("N/A", "-", "") else unit[5].replace("%", "")
                ),  # output_ratio
                unit[6].strip() or None,  # note
            )
        )

    with conn.cursor() as cur:
        psycopg2.extras.execute_values(
            cur,
            """
            INSERT INTO power_unit_snapshots (
                snapshot_id, publish_time,
                source_type, sub_type, unit_name,
                capacity_mw, output_mw, output_ratio, note
            ) VALUES %s
        """,
            rows,
        )
