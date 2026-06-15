import os

import psycopg2

# 連線字串由「入口層」在啟動時載入環境（見各服務入口的 load_dotenv）。
# 本模組只讀環境、不負責載入 —— power_core 不綁定 .env 位置。
DATABASE_URL_READONLY = os.getenv("DATABASE_URL_READONLY")

DATABASE_URL_READONLY = os.getenv("DATABASE_URL_READONLY")


def get_connection():
    """建立一個到 Supabase 的唯讀連線。"""
    if not DATABASE_URL_READONLY:
        raise RuntimeError("環境變數 DATABASE_URL_READONLY 沒設定")
    return psycopg2.connect(DATABASE_URL_READONLY)
