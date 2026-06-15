from pathlib import Path

from dotenv import load_dotenv

# 入口職責：先載入環境，再 import 用到 key 的 power_core
# 辦法 Y：以本檔位置為錨，穩定指向同目錄的 .env（指 api/.env）
load_dotenv(Path(__file__).parent / ".env")

from fastapi import FastAPI, HTTPException  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from power_core.db import get_connection  # noqa: E402
from power_core.pipeline import run  # noqa: E402
from power_core.query_executor import QueryExecutionError  # noqa: E402
from power_core.sql_guard import UnsafeSQLError  # noqa: E402

app = FastAPI()


class QueryRequest(BaseModel):
    """POST /query 的請求 body:一個中文問題字串。

    FastAPI 看到這個型別宣告會自動:驗證 body 有 question 且為字串、
    格式不符自動回 422、據此生成 /docs 的測試框。
    = 在 web 邊界守門,讓 run() 能假設拿到的是合法字串(同 sql_guard 精神)。
    """

    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        return {"db": "ok"}
    finally:
        conn.close()


@app.post("/query")
def query(req: QueryRequest):
    """中文問題 → {report, sql, rows}。

    把 pipeline.run() 搬進 web 入口:核心邏輯不動,只負責
    「接 HTTP 請求 → 呼叫 run → 把兩類失敗轉成 HTTP 狀態碼」。
    run() 回的 dict 由 FastAPI 自動轉成 JSON 三欄位回給使用者。
    """
    try:
        return run(req.question)
    except UnsafeSQLError as e:
        # 失敗 D / SQL 不安全:翻譯階段擋下,屬使用者端問題 → 400
        raise HTTPException(status_code=400, detail=str(e))
    except QueryExecutionError as e:
        # 失敗 A:執行階段炸了(LLM 生爛 SQL),屬伺服器端 → 500
        raise HTTPException(status_code=500, detail=str(e))
