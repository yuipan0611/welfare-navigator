"""自己抓福利資料：逐頁抓官方來源、擷取全文、upsert 進 Supabase 的 welfares 表。

用法（在 backend/ 目錄）：
    .venv/bin/python scripts/crawl_welfares.py            # dry-run：只抓、只印，不寫資料庫
    .venv/bin/python scripts/crawl_welfares.py --write    # 抓完寫進 Supabase（需先設 DATABASE_URL）

來源清單目前是人工挑選、逐頁確認過的官方頁面（services/demo_welfare.py 的 6 筆）。
新增福利項目 = 在那份清單加一筆（主題、標題、機關、官方連結、關鍵字），再跑這支。
爬蟲只負責抓全文與更新 last_verified，不自己編造資格或金額；summary 維持人工寫的版本。

禮貌規則：遵守 robots.txt、每頁間隔 1 秒、User-Agent 表明身分、逾時 20 秒。
"""
import argparse
import re
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

USER_AGENT = "WelfareNavigatorBot/0.1 (course project; contact via GitHub yuipan0611)"
SKIP_TAGS = {"script", "style", "noscript", "svg"}


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._in_title = False
        self.title_parts: list[str] = []
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self._skip_depth += 1
        elif tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._skip_depth:
            return
        text = data.strip()
        if not text:
            return
        if self._in_title:
            self.title_parts.append(text)
        else:
            self.parts.append(text)


def extract_text(html: str) -> tuple[str, str]:
    """回傳 (頁面標題, 全文)。全文以換行分隔段落，空白壓縮。"""
    parser = TextExtractor()
    parser.feed(html)
    title = " ".join(parser.title_parts).strip()
    text = "\n".join(parser.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return title, text.strip()


_robots_cache: dict[str, RobotFileParser | None] = {}


def allowed_by_robots(url: str) -> bool:
    host = urlparse(url).netloc
    if host not in _robots_cache:
        parser = RobotFileParser()
        parser.set_url(f"https://{host}/robots.txt")
        try:
            parser.read()
            _robots_cache[host] = parser
        except Exception:
            _robots_cache[host] = None  # 讀不到 robots.txt 時不擋，但仍保持低頻率
    parser = _robots_cache[host]
    return parser is None or parser.can_fetch(USER_AGENT, url)


def fetch(url: str) -> str:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or response.encoding
    return response.text


UPSERT_SQL = """
INSERT INTO welfares (topic_id, title, summary, agency, region, source_url, content, keywords, last_verified)
VALUES (%(topic_id)s, %(title)s, %(summary)s, %(agency)s, '全國', %(source_url)s, %(content)s, %(keywords)s, CURRENT_DATE)
ON CONFLICT (source_url) DO UPDATE
SET topic_id = EXCLUDED.topic_id,
    title = EXCLUDED.title,
    summary = EXCLUDED.summary,
    agency = EXCLUDED.agency,
    content = EXCLUDED.content,
    keywords = EXCLUDED.keywords,
    last_verified = CURRENT_DATE,
    is_active = TRUE,
    updated_at = now()
"""


def main() -> int:
    arg_parser = argparse.ArgumentParser(description="抓官方福利頁面並（可選）寫進 Supabase")
    arg_parser.add_argument("--write", action="store_true", help="寫進資料庫；不加就是 dry-run")
    args = arg_parser.parse_args()

    from app.services.demo_welfare import DEMO_WELFARES

    conn = None
    if args.write:
        from app.database import connect, is_configured

        if not is_configured():
            print("❌ 還沒設定 DATABASE_URL（backend/.env），無法 --write。先看 docs/supabase-setup.md")
            return 1
        conn = connect()

    failures = 0
    for item in DEMO_WELFARES:
        if not allowed_by_robots(item.source_url):
            print(f"⏭️  robots.txt 不允許，跳過：{item.title}")
            failures += 1
            continue
        try:
            title, text = extract_text(fetch(item.source_url))
        except requests.RequestException as error:
            print(f"❌ 抓取失敗：{item.title}（{error}）")
            failures += 1
            continue
        print(f"✅ {item.title}：頁面標題「{title[:40]}」，全文 {len(text)} 字")
        if conn is not None:
            conn.execute(
                UPSERT_SQL,
                {
                    "topic_id": item.topic_id,
                    "title": item.title,
                    "summary": item.summary,
                    "agency": item.agency,
                    "source_url": item.source_url,
                    "content": text,
                    "keywords": list(item.keywords),
                },
            )
        time.sleep(1)  # 禮貌間隔，不要連續打同一個政府網站

    if conn is not None:
        conn.commit()
        conn.close()
        print("已寫進 Supabase welfares 表。")
    else:
        print("dry-run 完成，沒有寫資料庫。加 --write 才會寫入。")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
