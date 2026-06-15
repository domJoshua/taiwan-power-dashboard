"""查詢 Supabase 的真實 schema(機器事實那半邊)。

只負責「動態查 DB 結構」,不含人類語意(語意層在另一支手刻維護)。
資料來源:information_schema.columns(PostgreSQL 內建系統視圖)。
"""

from power_core.db import get_connection

# 我們關心的三張表(ODS 兩張 + DWH 一張)
TARGET_TABLES = (
    "power_snapshots",
    "power_unit_snapshots",
    "power_source_snapshots",
)


def get_schema_info():
    """動態查三張表的欄位結構,回傳 dict。

    回傳形狀:
        {
            "power_snapshots": [
                {"column": "id", "type": "bigint"},
                {"column": "fetched_at", "type": "timestamp with time zone"},
                ...
            ],
            "power_unit_snapshots": [...],
            "power_source_snapshots": [...],
        }
    """
    query = """
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = ANY(%s)
        ORDER BY table_name, ordinal_position;
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, (list(TARGET_TABLES),))
            rows = cur.fetchall()
    finally:
        conn.close()

    # 把扁平的 rows 整理成「每張表 → 欄位清單」
    schema = {}
    for table_name, column_name, data_type in rows:
        schema.setdefault(table_name, []).append(
            {"column": column_name, "type": data_type}
        )

    return schema


# 方便手動驗證:python schema.py 直接印出來看
if __name__ == "__main__":
    import json

    info = get_schema_info()
    print(json.dumps(info, indent=2, ensure_ascii=False))
