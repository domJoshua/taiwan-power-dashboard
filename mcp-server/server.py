"""
Phase 5 步驟 1：最小可跑的 MCP server（假 tool）
目的：先把「MCP 的形狀」單獨看清楚——tool 怎麼定義、server 怎麼跑。
此時刻意不接 pipeline，把 MCP 殼和我的邏輯分開看。
"""

import sys

from mcp.server.fastmcp import FastMCP

# 建一個 server，給它名字（會顯示在 Claude Desktop / Inspector 裡）
mcp = FastMCP("taiwan-power")


@mcp.tool()
def fake_query(question: str) -> str:
    """假的電力查詢工具：步驟 3 會換成真的 pipeline。
    現在只回固定字串，用來驗證 tool 能被呼叫。"""
    # stdio 的坑：log 要印到 stderr，不能用一般 print（會污染走 stdout 的協定訊息）
    print(f"[server] fake_query 被呼叫，question={question}", file=sys.stderr)
    return f"（假回應）你問了：{question}。步驟 3 這裡會接真 pipeline。"


if __name__ == "__main__":
    # transport="stdio"：Claude Desktop 把這支當子程序叫起來，用標準輸入輸出溝通
    mcp.run(transport="stdio")
