"""組 prompt(純組裝,不碰網路)。

把三樣東西拼成要送給 Claude 的訊息:
  1. schema.py 的輸出      → 機器事實(表/欄位/型別)
  2. semantic_layer.py     → 人類知識(意思/單位/enum/坑/範例)
  3. 規則(護欄④)          → 請 LLM 只生成 SELECT 等約束

輸出拆成 system / user 兩塊:
  system = 角色 + schema + 語意層 + 規則 + 範例(每次都一樣的「知識與規矩」)
  user   = 使用者這次的中文問題(每次不同)
"""

from power_core.schema import get_schema_info
from power_core.semantic_layer import SEMANTIC_LAYER


def _format_schema(schema: dict) -> str:
    """把 schema dict 排成 LLM 好讀的文字。"""
    lines = []
    for table, columns in schema.items():
        lines.append(f"表 {table}:")
        for col in columns:
            lines.append(f"  - {col['column']} ({col['type']})")
        lines.append("")
    return "\n".join(lines)


def _format_semantic(semantic: dict) -> str:
    """把語意層 dict 排成 LLM 好讀的文字。"""
    parts = []

    # 全域知識
    parts.append("【全域知識(跨表都要遵守)】")
    for key, val in semantic["global_notes"].items():
        parts.append(f"◆ {key}:{val}")
    parts.append("")

    # 各表語意
    parts.append("【各表語意】")
    for table, info in semantic["tables"].items():
        parts.append(f"■ {table} — {info['說明']}(粒度:{info['粒度']})")
        for col, desc in info["columns"].items():
            parts.append(f"    {col}:{desc}")
        parts.append("")

    # 範例問句 → SQL(few-shot)
    parts.append("【範例問句 → SQL(照這些範例的風格與規則生成)】")
    for i, ex in enumerate(semantic["examples"], 1):
        parts.append(f"範例{i} 問題:{ex['question']}")
        parts.append(f"範例{i} SQL:\n{ex['sql']}")
        parts.append(f"範例{i} 重點:{ex['重點']}")
        parts.append("")

    return "\n".join(parts)


# 規則(護欄④:prompt 約束,四道防禦最弱的一道,順手做)
RULES = """【生成 SQL 的規則(務必遵守)】
1. 只能生成單一一句 SELECT 查詢,不可有 INSERT/UPDATE/DELETE/DROP 等任何寫入或結構變更。
2. 不要在結尾加分號(;)。
3. 跨表關聯一律用 fetched_at 相等來 JOIN,不要用 snapshot_id 或 publish_time。
4. 注意單位:curr_load 及各 *_capacity/*_load 是「萬瓩」(×10 才是 MW);
   capacity_mw/output_mw 是 MW。跨表算佔比時務必先把萬瓩 ×10 換成 MW。
5. 查能源別彙總時,只用語意層列出的 12 種合法能源別(用 IN 圈定),避開混入的機組雜訊。
6. 時間查詢一律用 fetched_at(publish_time 有時區誤標問題)。
7. 只回傳 SQL 本身,不要加說明文字、不要包 markdown 的 ```sql``` 標記。"""


def build_system_prompt() -> str:
    """組出 system prompt(角色 + schema + 語意層 + 規則)。

    每次呼叫都會即時抓一次 schema(保證跟 DB 同步)。
    """
    schema = get_schema_info()
    schema_text = _format_schema(schema)
    semantic_text = _format_semantic(SEMANTIC_LAYER)

    return f"""你是台灣電力資料庫的 SQL 翻譯助手。
使用者用中文描述他想查的資料,你把它翻譯成一句 PostgreSQL 的 SELECT 查詢。

=== 資料庫結構(機器事實,動態查自 information_schema)===
{schema_text}
=== 語意知識(人類維護)===
{semantic_text}
{RULES}
"""


def build_user_prompt(question: str) -> str:
    """組出 user prompt(使用者這次的中文問題)。"""
    return f"請把這個問題翻譯成 SQL:{question}"


# 手動驗證:python prompt_builder.py —— 印出組好的 system prompt 看長相
if __name__ == "__main__":
    print("=" * 70)
    print("SYSTEM PROMPT")
    print("=" * 70)
    print(build_system_prompt())
    print("=" * 70)
    print("USER PROMPT 範例")
    print("=" * 70)
    print(build_user_prompt("現在太陽能發電多少?"))
