-- 福利資料表：API C 與 RAG 檢索共用。重複執行是安全的（IF NOT EXISTS）。
-- topic_id 只能是合約第 1 節的四個主題；source_url 唯一，爬蟲靠它 upsert 不重複。
-- content 是爬蟲抓回的官方頁面全文（給 RAG 切段用），summary 是給人看的一兩句說明。
-- keywords 是檢索關鍵字（目前關鍵字比對用，之後換 pgvector 時再加 embedding 欄位）。
CREATE TABLE IF NOT EXISTS welfares (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    topic_id      TEXT NOT NULL CHECK (topic_id IN ('housing', 'parenting', 'elderly', 'work')),
    title         TEXT NOT NULL,
    summary       TEXT NOT NULL DEFAULT '',
    agency        TEXT NOT NULL DEFAULT '',
    region        TEXT NOT NULL DEFAULT '全國',
    source_url    TEXT NOT NULL UNIQUE,
    content       TEXT NOT NULL DEFAULT '',
    keywords      TEXT[] NOT NULL DEFAULT '{}',
    last_verified DATE NOT NULL DEFAULT CURRENT_DATE,
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS welfares_topic_idx ON welfares (topic_id) WHERE is_active;

-- Supabase 預設會把 public schema 的表開給 PostgREST（anon key 可讀）。
-- 我們只透過後端直連 Postgres，不需要公開存取，所以啟用 RLS 且不建 policy，
-- 等於對 anon/authenticated 角色全部拒絕；後端用的 postgres 角色不受 RLS 限制。
ALTER TABLE welfares ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
