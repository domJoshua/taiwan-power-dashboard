"""端到端管線:中文問題 → 報告(把 session 1-3 的零件串起來)。

這是「整合測試版」,證明三個零件接得起來、真實資料走得通:
  translator      中文 → 安全 SQL
  query_executor  SQL → 真實 rows(真 Decimal/date,不再是寫死假資料)
  report_writer   rows → 中文報告

session 4 會把這條邏輯搬進 FastAPI endpoint;這支是它的命令列前身。

四種失敗在這裡的收尾(老實印出,不吞):
  D 答不了 / SQL 不安全 → translator 拋 UnsafeSQLError
  A 爛 SQL(語法/欄位錯) → query_executor 拋 QueryExecutionError
  B 合法但錯 / C 空結果 → 不拋錯,報告裡如實呈現(附 SQL+數字 / 查無資料)
"""

import sys

from query_executor import QueryExecutionError, execute_query
from report_writer import write_report
from sql_guard import UnsafeSQLError
from translator import translate


def run(question: str) -> str:
    """中文問題 → 中文報告。串三支,接住翻譯/執行兩類失敗。"""
    # ① 翻譯(可能拋 UnsafeSQLError:翻不出來 / 生成不安全 SQL)
    sql = translate(question)

    # ② 執行(可能拋 QueryExecutionError:語法錯 / 欄位不存在)
    rows = execute_query(sql)

    # ③ 寫報告(空結果/查錯表都不拋錯,在報告裡如實呈現)
    return write_report(question, sql, rows)


# 端到端手動驗證:python pipeline.py "你的問題"
if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "昨天尖峰負載多少?"
    print(f"問題:{question}\n{'=' * 40}")
    try:
        print(run(question))
    except UnsafeSQLError as e:
        print(f"🛑 翻譯階段被擋:{e}")
    except QueryExecutionError as e:
        print(f"🛑 執行階段失敗:{e}")
