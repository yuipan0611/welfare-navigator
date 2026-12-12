"""福利清單的資料來源：有設定 Supabase 就查 welfares 表，沒有就退回示範資料。

退回示範資料是為了本機開發與測試；正式環境只要在 backend/.env 填好
DATABASE_URL，就會自動改查資料庫，前端與 API 形狀都不用改。
資料庫連不上時把 psycopg.Error 往上丟，由 router 轉成合約的 503。
"""
from app.database import connect, is_configured
from app.schemas.welfare import WelfareSummary
from app.services.demo_welfare import DEMO_WELFARES, LAST_VERIFIED

LIST_WELFARES_SQL = """
SELECT id, title, summary, agency, region, source_url, last_verified
FROM welfares
WHERE topic_id = %(topic_id)s AND is_active
ORDER BY id
"""


def _from_demo(topic_id: str) -> list[WelfareSummary]:
    return [
        WelfareSummary(
            id=item.id,
            title=item.title,
            summary=item.summary,
            agency=item.agency,
            region="全國",  # 示範資料皆為全國性方案
            source_url=item.source_url,
            last_verified=LAST_VERIFIED,
        )
        for item in DEMO_WELFARES
        if item.topic_id == topic_id
    ]


def list_welfares(topic_id: str) -> list[WelfareSummary]:
    if not is_configured():
        return _from_demo(topic_id)
    with connect() as conn:
        rows = conn.execute(LIST_WELFARES_SQL, {"topic_id": topic_id}).fetchall()
    return [
        WelfareSummary(
            id=row[0],
            title=row[1],
            summary=row[2],
            agency=row[3],
            region=row[4],
            source_url=row[5],
            # last_verified 在資料庫是 DATE，psycopg 會回 date 物件
            last_verified=row[6].isoformat() if hasattr(row[6], "isoformat") else str(row[6]),
        )
        for row in rows
    ]
