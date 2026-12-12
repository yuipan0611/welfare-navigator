"""連線 Supabase（Postgres）。連線資訊只從 backend/.env 讀，程式裡不寫密碼。

兩種填法擇一：
1. DATABASE_URL：Supabase Dashboard → Connect → Session pooler 的完整連線字串
2. PGHOST / PGDATABASE / PGUSER / PGPASSWORD / PGSSLMODE 分開填（psycopg 自動讀取）
"""
import psycopg

from app import config


def is_configured() -> bool:
    return bool(config.DATABASE_URL or config.PGHOST)


def connect() -> psycopg.Connection:
    if config.DATABASE_URL:
        return psycopg.connect(config.DATABASE_URL, connect_timeout=15)
    return psycopg.connect(connect_timeout=15)
