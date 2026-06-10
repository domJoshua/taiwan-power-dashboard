"""把查詢結果寫成中文報告(碰 API 的一支)。

整條鏈的終點:
  translator → 安全 SQL
  query_executor → 原始 rows
  report_writer(這支)→ 中文敘述報告(附 SQL + 原始數字,讓人核對)

策略(呼應藍圖決策5、6):
  - 報告一律附 SQL 和原始數字 → 就算 LLM 寫錯/查錯表,人也能一眼核對(失敗 B)
  - 空結果不呼叫 LLM,直接老實說查無資料(失敗 C)
  - prompt 約束 LLM 只根據給的數字寫,不編造
  - 單位說明從語意層拿(get_report_notes),不在這寫死(單一真相來源)
"""

import json

from llm_client import call_llm
from semantic_layer import get_report_notes

REPORT_SYSTEM_PROMPT = """你是台灣電力數據分析助手。根據使用者問題和查詢結果,寫一段簡潔的中文報告。

規則:
1. 只根據「我提供的查詢結果數字」描述,絕對不要自己編造或臆測沒出現的數字。
2. 寫對單位(見下方單位說明),數字附上正確單位。
3. 報告用自然中文敘述,直接回答問題,不要重複貼出 SQL 或原始 JSON(那些會另外附給使用者)。
4. 若數字呈現的結果和問題有出入,如實描述你看到的數字,不要強行圓成問題想要的答案。

單位說明:
{unit_notes}"""


def _build_user_prompt(question: str, rows: list[dict]) -> str:
    """組報告的 user prompt:原問題 + 查詢結果(JSON 化)。"""
    # default=str:遇到 json 不認得的型別(Decimal/date 等)就轉字串,
    #             原生型別不受影響(只在需要時出手)。
    # ensure_ascii=False:中文保持原樣,不轉成 \uXXXX。
    rows_json = json.dumps(rows, default=str, ensure_ascii=False, indent=2)
    return f"使用者問題:{question}\n\n查詢結果:\n{rows_json}"


def write_report(question: str, sql: str, rows: list[dict]) -> str:
    """問題 + SQL + 查詢結果 → 中文報告(附 SQL 和原始數字)。

    rows 為空 → 不呼叫 LLM,直接回查無資料(失敗 C)。
    rows 有資料 → LLM 寫敘述,後面一律附 SQL + 原始數字(失敗 B 可核對)。
    """
    # 失敗 C:空結果,不勞煩 LLM,老實說查無資料。
    if not rows:
        report_body = "查無資料:這次查詢沒有回傳任何資料列。"
    else:
        system_prompt = REPORT_SYSTEM_PROMPT.format(unit_notes=get_report_notes())
        user_prompt = _build_user_prompt(question, rows)
        # 寫報告可能比翻 SQL 需要更多 token,加大上限。
        report_body = call_llm(system_prompt, user_prompt, max_tokens=2000)

    # 一律附 SQL + 原始數字(讓控制可見、可核對)——成功或寫錯都附。
    rows_json = json.dumps(rows, default=str, ensure_ascii=False, indent=2)
    return (
        f"{report_body}\n\n"
        f"--- 以下供核對 ---\n"
        f"執行的 SQL:\n{sql}\n\n"
        f"原始查詢結果:\n{rows_json}"
    )


# 手動驗證:python report_writer.py
if __name__ == "__main__":
    # 用一筆假資料測「寫報告」這段(不實際連 DB,專測這支的邏輯)
    fake_question = "昨天尖峰負載多少?"
    fake_sql = (
        "SELECT yday_date, yday_peak_dema_load "
        "FROM power_snapshots ORDER BY fetched_at DESC LIMIT 1"
    )
    fake_rows = [{"yday_date": "2026-06-06", "yday_peak_dema_load": "3350.7"}]

    print("=== 有資料 ===")
    print(write_report(fake_question, fake_sql, fake_rows))

    print("\n=== 空結果 ===")
    print(write_report(fake_question, fake_sql, []))
