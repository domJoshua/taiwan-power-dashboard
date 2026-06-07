"""共用的 LLM 呼叫層(唯一建 Anthropic client、設模型的地方)。

translator 和 report_writer 都呼叫這裡的 call_llm,
未來換模型(Opus / Ollama / Bedrock)只改這一支,呼叫端不動。
"""

import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

# SDK 預設自動讀 ANTHROPIC_API_KEY,這裡顯式檢查給友善錯誤
if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError("環境變數 ANTHROPIC_API_KEY 沒設定(放 api/.env)")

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
