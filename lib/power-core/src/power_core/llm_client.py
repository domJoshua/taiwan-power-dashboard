"""共用的 LLM 呼叫層(唯一建 Anthropic client、設模型的地方)。
translator 和 report_writer 都呼叫這裡的 call_llm,
未來換模型(Opus / Ollama / Bedrock)只改這一支,呼叫端不動。
"""

import os

from anthropic import Anthropic

# key 由「入口層」在啟動時載入環境（見各服務入口的 load_dotenv）。
# 本模組只讀環境、不負責載入 —— 這樣 power_core 不綁定 .env 位置，
# 可在任何入口（api / mcp / 命令列）或部署環境（secrets manager）複用。
if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError(
        "ANTHROPIC_API_KEY 未設定。"
        "請確認入口（api/main.py 或 mcp-server/server.py）已 load_dotenv，或環境已注入。"
    )

# 開發用 Sonnet(藍圖決策3:翻不準再升 Opus)
MODEL = "claude-sonnet-4-6"

client = Anthropic()


def call_llm(system: str, user: str, max_tokens: int = 1000) -> str:
    """呼叫 Claude,回傳純文字。

    system / user:組好的兩段 prompt
    max_tokens:預設 1000,呼叫端可自己加大(如寫報告需要更多)
    """
    message = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return message.content[0].text
