"""執行安全 SQL,回傳原始查詢結果(碰 DB 的一支)。

上游 translator 已吐出過護欄的安全 SELECT,這裡只負責:
  唯讀連線執行 → 回傳 rows(list of dict)
  接住失敗 A(爛 SQL)→ 拋 QueryExecutionError
  空結果 C → 原樣回傳 [](不是錯,是合法結果)

不管 LIMIT:上游護欄③已保證有 LIMIT,本層信任下層整理好的 SQL。
"""

import psycopg2
from psycopg2.extras import RealDictCursor

from power_core.db import get_connection


class QueryExecutionError(Exception):
    """SQL 執行失敗(語法錯、欄位不存在等)。

    與 translator 的 UnsafeSQLError 對應:讓呼叫方(未來 FastAPI)能分辨
    『翻譯掛了』vs『執行掛了』,呼應決策5『讓失敗可分辨』。
    """


def execute_query(sql: str) -> list[dict]:
    """執行安全 SQL,回傳結果列(每列一個 dict,key 是欄位名)。

    成功 → list of dict(空結果回 [])
    執行失敗 → 拋 QueryExecutionError(由呼叫方決定怎麼告訴使用者)
    """
    conn = None
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql)
            rows = cur.fetchall()
        return [dict(row) for row in rows]
    except psycopg2.Error as e:
        # psycopg2 各種錯(語法、欄位不存在、連線問題)統一收成自訂例外往上拋
        raise QueryExecutionError(f"SQL 執行失敗:{e}") from e
    finally:
        if conn is not None:
            conn.close()


# 手動驗證:python query_executor.py
if __name__ == "__main__":
    test_sql = (
        "SELECT yday_date, yday_peak_dema_load "
        "FROM power_snapshots ORDER BY fetched_at DESC LIMIT 1"
    )
    print(f"測試 SQL:\n{test_sql}\n")
    try:
        result = execute_query(test_sql)
        if not result:
            print("查無資料(空結果)")
        else:
            print(f"✅ 查詢結果({len(result)} 列):")
            for row in result:
                print(row)
    except QueryExecutionError as e:
        print(f"🛑 {e}")
