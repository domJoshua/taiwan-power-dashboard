"""把中文問題翻成安全 SQL(唯一碰網路的一支)。

串起前面三塊:
  prompt_builder  組 system / user prompt
  Claude API      翻譯成 SQL(Sonnet)
  sql_guard       護欄②③ 把關

流程:
  中文問題 → 組 prompt → 呼叫 Claude → 抽 SQL(清掉 markdown 等雜訊)
           → guard 過護欄 → 回傳安全 SQL(本階段到此,不執行)
"""

import os
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from prompt_builder import build_system_prompt, build_user_prompt
from sql_guard import UnsafeSQLError, guard

load_dotenv()

# SDK 預設自動讀環境變數 ANTHROPIC_API_KEY,這裡顯式檢查給出友善錯誤
if not os.getenv("ANTHROPIC_API_KEY"):
    raise RuntimeError("環境變數 ANTHROPIC_API_KEY 沒設定(放 api/.env)")

# 開發用 Sonnet(藍圖決策3:翻不準再升 Opus)
MODEL = "claude-sonnet-4-6"

client = Anthropic()


def _extract_sql(text: str) -> str:
    """從 LLM 回傳清出純 SQL。

    RULES 已要求只回 SQL、不要包 markdown,但 LLM 不保證聽話(護欄④最弱),
    所以這裡防禦性地清:剝掉 ```sql ... ``` 圍欄、去前後空白。
    """
    cleaned = text.strip()

    # 剝掉 markdown code fence(```sql 或 ``` 開頭、``` 結尾)
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        # 去掉第一行的 ```sql(或 ```)
        lines = lines[1:]
        # 去掉最後一行的 ```
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    return cleaned


def translate(question: str) -> str:
    """中文問題 → 安全 SQL 字串。

    成功 → 回傳通過護欄的 SELECT 字串
    被護欄擋 → 拋 UnsafeSQLError(由呼叫方決定怎麼告訴使用者)
    """
    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt(question)

    message = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw = message.content[0].text
    sql = _extract_sql(raw)

    # 過護欄②③(不通過會拋 UnsafeSQLError,不在這裡吞)
    safe_sql = guard(sql)
    return safe_sql


# 手動驗證:python translator.py "你的問題"
if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "現在太陽能發電多少?"
    print(f"問題:{question}\n")
    try:
        result = translate(question)
        print(f"✅ 翻譯結果(已過護欄):\n{result}")
    except UnsafeSQLError as e:
        print(f"🛑 被護欄擋下:{e}")
