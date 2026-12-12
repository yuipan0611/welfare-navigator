# Supabase 設定（福利導航自己的資料庫）

這是 yuipan0611 fork 自己的版本：資料庫用 Supabase、資料自己抓、後端 FastAPI。
不需要等任何人，照下面做一次就好。

## 1. 建 Supabase 專案（你本人操作，約 3 分鐘）

1. 到 [supabase.com](https://supabase.com) 用 GitHub 帳號登入。
2. New project：名稱填 `welfare-navigator`，**Database Password 自己設一組並存好**
   （之後連線要用，忘了只能重設）。
3. Region 選離台灣近的：`Southeast Asia (Singapore)` 或 `Northeast Asia (Tokyo)`。
4. 等專案建好（約 1–2 分鐘）。

## 2. 拿連線字串，填進 backend/.env

1. 專案頁上方按 **Connect**，選 **Session pooler**，複製那串
   `postgresql://postgres.xxxx:[YOUR-PASSWORD]@aws-0-....pooler.supabase.com:5432/postgres`。
2. 在 `backend/` 目錄把 `.env.example` 複製成 `.env`，把連線字串貼到 `DATABASE_URL=` 後面，
   並把 `[YOUR-PASSWORD]` 換成第 1 步設的密碼。
3. `.env` 已被 `.gitignore` 擋住，不會被 commit。**密碼不要貼到聊天或任何文件裡。**

> 為什麼用 Session pooler 不是 Direct connection：Direct 的主機只走 IPv6，
> 很多網路（包含部署平台）連不上；Session pooler 走 IPv4 且支援我們用的一般查詢。

## 3. 建表 + 抓第一批資料

在 `backend/` 目錄：

```bash
.venv/bin/python scripts/apply_migrations.py   # 建 users、welfares 表
.venv/bin/python scripts/crawl_welfares.py     # dry-run：先看抓不抓得到
.venv/bin/python scripts/crawl_welfares.py --write  # 寫進 Supabase
```

爬蟲抓的是人工挑選過的官方頁面（目前 6 筆，見 `backend/app/services/demo_welfare.py`），
全文存進 `welfares.content` 給之後 RAG 用，`last_verified` 會更新成抓取當天。

## 4. 驗證

```bash
.venv/bin/uvicorn app.main:app --reload
# 另開終端機：
curl http://127.0.0.1:8000/api/topics/housing/welfares
```

有填 `DATABASE_URL` 時回的是資料庫內容；沒填時自動退回示範資料（本機開發用）。

## 之後擴充資料

- 新增福利項目：在 `demo_welfare.py` 的清單加一筆（主題、標題、機關、官方連結、關鍵字），
  重跑爬蟲 `--write` 即可，靠 `source_url` upsert 不會重複。
- 定期更新：重跑爬蟲就會刷新全文與 `last_verified`；抓不到的頁面會報錯但不會刪舊資料。
- RAG：`content` 已存全文，下一步是切段 + embedding + pgvector（Supabase 內建支援）。
