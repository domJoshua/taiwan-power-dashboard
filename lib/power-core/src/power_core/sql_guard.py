"""SQL 護欄(四道防禦的程式層:第②③道)。

純函式,不碰網路、不依賴 LLM —— 輸入字串、輸出字串或拋錯,最好測。

四道防禦回顧:
  ① 唯讀資料庫帳號  (session 1 已做,DB 層級,最硬)
  ② SQL 語句檢查    (本檔)非 SELECT / 含危險關鍵字 / 多語句 → 拒絕
  ③ LIMIT 上限      (本檔)沒有就補上,防「合法但笨」的大查詢
  ④ prompt 約束     (prompt_builder.py)請 LLM 只生成 SELECT,最弱

⚠ 誠實聲明:字串層級的檢查不是滴水不漏(例如字串字面值裡的關鍵字會誤判)。
   嚴謹做法是用 sqlparse 解析語法樹。現階段「字串檢查 + 唯讀帳號」的縱深防禦
   對學習用途足夠 —— 就算本檔被繞過,第①道唯讀帳號仍在 DB 層擋死寫入。
   未來若對外開放高風險端點,再升級為 sqlparse。
"""

import re

# 危險關鍵字黑名單(出現即拒絕)
FORBIDDEN_KEYWORDS = (
    "DROP",
    "DELETE",
    "UPDATE",
    "INSERT",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
)

# LIMIT 上限(電力單次抓取最多 150+ 筆,1000 安全又夠用)
MAX_LIMIT = 1000


class UnsafeSQLError(Exception):
    """SQL 未通過護欄時拋出。訊息會帶上被擋的原因。"""


def check_sql(sql: str) -> None:
    """護欄②:語句檢查。不通過就拋 UnsafeSQLError(不回傳值)。

    檢查項:
      1. 非空字串
      2. 去頭尾空白後,必須以 SELECT 開頭(大小寫不拘)
      3. 不含分號(擋多語句注入,如 "SELECT 1; DROP TABLE x")
      4. 不含黑名單關鍵字
    """
    if not sql or not sql.strip():
        raise UnsafeSQLError("SQL 是空的")

    stripped = sql.strip()
    upper = stripped.upper()

    # 必須 SELECT 開頭
    if not upper.startswith("SELECT"):
        raise UnsafeSQLError(f"只允許 SELECT 查詢,但這句開頭是:{stripped[:20]}...")

    # 擋多語句(分號)。註:結尾單一分號也擋掉,讓 LLM 養成不加分號的習慣;
    # 真要寬鬆可只擋「分號後還有非空白內容」,此處從嚴。
    if ";" in stripped:
        raise UnsafeSQLError("不允許分號(避免多語句注入)")

    # 黑名單關鍵字(用 word boundary 避免誤殺,如 'CREATED_AT' 不該因含 CREATE 被擋)

    for kw in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{kw}\b", upper):
            raise UnsafeSQLError(f"含禁止的關鍵字:{kw}")


def enforce_limit(sql: str, max_limit: int = MAX_LIMIT) -> str:
    """護欄③:確保有 LIMIT。

      - 已有 LIMIT → 原樣放行(尊重 LLM/使用者的合理意圖)
      - 沒有 LIMIT → 在結尾補上 LIMIT max_limit

    回傳處理後的 SQL 字串。
    """

    stripped = sql.strip()

    # 已含 LIMIT 就不動(大小寫不拘)
    if re.search(r"\bLIMIT\b", stripped, re.IGNORECASE):
        return stripped

    return f"{stripped}\nLIMIT {max_limit}"


def guard(sql: str, max_limit: int = MAX_LIMIT) -> str:
    """把②③串起來的入口:先檢查、再補 LIMIT,回傳安全字串。

    通過 → 回傳可信任的 SELECT 字串
    不通過 → 拋 UnsafeSQLError
    """
    check_sql(sql)  # ② 不過就拋錯
    return enforce_limit(sql, max_limit)  # ③ 補 LIMIT


# 手動驗證:python sql_guard.py
if __name__ == "__main__":
    tests = [
        "SELECT * FROM power_snapshots",  # 該過,補 LIMIT
        "select curr_load from power_snapshots LIMIT 5",  # 該過,不動 LIMIT
        "DELETE FROM power_snapshots",  # 該擋:非 SELECT
        "SELECT 1; DROP TABLE power_snapshots",  # 該擋:分號 + DROP
        "SELECT * FROM t WHERE created_at > now()",  # 該過:CREATED 不該誤殺 CREATE
        "UPDATE power_snapshots SET curr_load = 0",  # 該擋:UPDATE
    ]
    for t in tests:
        try:
            result = guard(t)
            print(f"✅ 通過 | 輸入: {t!r}\n         輸出: {result!r}\n")
        except UnsafeSQLError as e:
            print(f"🛑 擋下 | 輸入: {t!r}\n         原因: {e}\n")
