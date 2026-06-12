"""把中文問題翻成安全 SQL。

串起:prompt_builder 組 prompt → llm_client 呼叫 Claude → sql_guard 護欄。
"""

import sys

from power_core.llm_client import call_llm  # ← 改:不再自己 import anthropic
from power_core.prompt_builder import build_system_prompt, build_user_prompt
from power_core.sql_guard import UnsafeSQLError, guard

# ── 刪除以下整段(移進 llm_client.py)──────────────
# import os
# from anthropic import Anthropic
# from dotenv import load_dotenv
# load_dotenv()
# if not os.getenv("ANTHROPIC_API_KEY"): raise RuntimeError(...)
# MODEL = "claude-sonnet-4-6"
# client = Anthropic()
# ─────────────────────────────────────────────


def _extract_sql(text: str) -> str:
    """從 LLM 回傳清出純 SQL(剝 markdown 圍欄、去空白)。"""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def translate(question: str) -> str:
    """中文問題 → 安全 SQL 字串。"""
    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt(question)

    raw = call_llm(system_prompt, user_prompt)  # ← 改:原本 client.messages.create(...)
    sql = _extract_sql(raw)

    safe_sql = guard(sql)
    return safe_sql


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "現在太陽能發電多少?"
    print(f"問題:{question}\n")
    try:
        result = translate(question)
        print(f"✅ 翻譯結果(已過護欄):\n{result}")
    except UnsafeSQLError as e:
        print(f"🛑 被護欄擋下:{e}")
