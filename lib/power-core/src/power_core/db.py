import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL_READONLY = os.getenv("DATABASE_URL_READONLY")


def get_connection():
    """建立一個到 Supabase 的唯讀連線。"""
    if not DATABASE_URL_READONLY:
        raise RuntimeError("環境變數 DATABASE_URL_READONLY 沒設定")
    return psycopg2.connect(DATABASE_URL_READONLY)
