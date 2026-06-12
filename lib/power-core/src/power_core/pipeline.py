"""端到端管線:中文問題 → 報告(把 session 1-3 的零件串起來)。

這是「整合測試版」,證明三個零件接得起來、真實資料走得通:
  translator      中文 → 安全 SQL
  query_executor  SQL → 真實 rows(真 Decimal/date,不再是寫死假資料)
  report_writer   rows → 中文報告(純人話)

run() 回 dict{report, sql, rows}:三樣真相一次吐出,呈現交呼叫端
  ——命令列(本檔 __main__)拼成字串印;FastAPI(session 4)放獨立欄位回。

四種失敗在這裡的收尾(老實印出,不吞):
  D 答不了 / SQL 不安全 → translator 拋 UnsafeSQLError
  A 爛 SQL(語法/欄位錯) → query_executor 拋 QueryExecutionError
  B 合法但錯 / C 空結果 → 不拋錯,報告裡如實呈現(附 SQL+數字 / 查無資料)
"""

import json
import sys

from power_core.query_executor import QueryExecutionError, execute_query
from power_core.report_writer import write_report
from power_core.sql_guard import UnsafeSQLError
from power_core.translator import translate


def run(question: str) -> dict:
    """中文問題 → {report, sql, rows}。串三支,接住翻譯/執行兩類失敗。

    回 dict 而非字串:三樣真相(人話報告/SQL/原始數字)一次吐出,
    呈現方式交給呼叫端決定(命令列拼字串、API 放獨立欄位)。
    """
    # ① 翻譯(可能拋 UnsafeSQLError:翻不出來 / 生成不安全 SQL)
    sql = translate(question)

    # ② 執行(可能拋 QueryExecutionError:語法錯 / 欄位不存在)
    rows = execute_query(sql)

    # ③ 寫報告(純人話;空結果/查錯表都不拋錯,在報告裡如實呈現)
    report = write_report(question, rows)

    return {"report": report, "sql": sql, "rows": rows}


# 端到端手動驗證:python pipeline.py "你的問題"
if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "昨天尖峰負載多少?"
    print(f"問題:{question}\n{'=' * 40}")
    try:
        result = run(question)
        # 命令列消費端:自己把三樣真相拼成字串印(終端機只能印字串,
        # 佐證得拼進來——這正是 ① 從 report_writer 移出的那條尾巴)。
        rows_json = json.dumps(
            result["rows"], default=str, ensure_ascii=False, indent=2
        )
        print(result["report"])
        print("\n--- 以下供核對 ---")
        print(f"執行的 SQL:\n{result['sql']}\n")
        print(f"原始查詢結果:\n{rows_json}")
    except UnsafeSQLError as e:
        print(f"🛑 翻譯階段被擋:{e}")
    except QueryExecutionError as e:
        print(f"🛑 執行階段失敗:{e}")
