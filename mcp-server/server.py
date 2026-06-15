"""
Phase 5：Taiwan Power MCP Server
把 Text-to-SQL pipeline 包成 MCP tool（「查數據」工具）。

核心邏輯（power_core.pipeline.run）一個字不用改——
這裡只是「換一個入口」：從 HTTP endpoint（api）換成 MCP tool。
呼應「真相一份、呈現分流」：run() 回 dict，MCP 把它組成字串回給 AI。
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

# 入口職責：先載入環境，再 import 用到 key 的 power_core
# 辦法 Y：以本檔位置為錨，穩定指向同目錄的 .env（不靠啟動點）
load_dotenv(Path(__file__).parent / ".env")

from mcp.server.fastmcp import FastMCP  # noqa: E402
from power_core.pipeline import run  # noqa: E402

mcp = FastMCP("taiwan-power")


@mcp.tool()
def query_power_data(question: str) -> str:
    """用自然語言查詢台灣電力數據，回傳中文報告。

    可回答：機組負載、能源別發電佔比、備轉容量燈號、歷史趨勢等。
    無法回答未來預測（如「明天會不會缺電」）。

    Args:
        question: 中文的電力數據問題，例如「過去24小時負載最大的機組」
    """
    print(f"[server] query_power_data 被呼叫：{question}", file=sys.stderr)

    # run() 回 dict{report, sql, rows}（真相一份）
    result = run(question)

    # MCP 這個呈現端：組成一個字串回給 AI（官方建議回 text，不回裸 dict）
    # 附 SQL + 原始數字 = 延續「讓控制可見、失敗可核對」的策略
    rows_json = json.dumps(result["rows"], default=str, ensure_ascii=False, indent=2)
    return (
        f"{result['report']}\n\n"
        f"--- 以下供核對 ---\n"
        f"執行的 SQL：\n{result['sql']}\n\n"
        f"原始查詢結果：\n{rows_json}"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
