"""
Phase 6：Taiwan Power Agent（最小可跑版）
路徑 B：agent 透過 MCP 連 Phase 5 的 mcp-server。
agent 是「大腦」,自主決定呼叫 server 提供的 tool。
這版目標：證明 agent 能 spawn server、看得到並呼叫 query_power_data。
"""

import asyncio
from pathlib import Path

from dotenv import load_dotenv

# 入口職責：載自己的 .env（只需 ANTHROPIC_API_KEY,給 agent 大腦用）
load_dotenv(Path(__file__).parent / ".env")

from pydantic_ai import Agent  # noqa:E402
from pydantic_ai.mcp import MCPToolset  # noqa:E402
import fastmcp  # noqa:E402


# mcp-server 的絕對路徑（以本檔為錨,往上一層再進 mcp-server/）
MCP_SERVER_DIR = Path(__file__).parent.parent / "mcp-server"

# client 零件：告訴 agent 怎麼 spawn server
# cwd 指到 mcp-server/ → server 找得到自己的 .env + workspace 環境
transport = fastmcp.client.transports.StdioTransport(
    command="uv",
    args=["run", "python", "server.py"],
    cwd=str(MCP_SERVER_DIR),
)
power_server = MCPToolset(transport)

# 大腦：掛上 server,agent 就看得到 query_power_data
agent = Agent("anthropic:claude-sonnet-4-6", toolsets=[power_server])


async def main():
    question = "現在的即時負載和預測尖峰各是多少?"
    async with agent:  # 這裡 spawn server 子程序、開連線
        result = await agent.run(question)
    print(result.output)


if __name__ == "__main__":
    asyncio.run(main())
