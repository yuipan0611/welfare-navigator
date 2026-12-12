"""API B、C：GET /api/topics、GET /api/topics/{topic_id}/welfares。

福利資料由 services/welfare_repo.py 提供：有設定 Supabase 就查 welfares 表，
沒設定就退回示範資料（本機開發用）。形狀照 docs/api-contract.md v0.2。
"""
import psycopg
from fastapi import APIRouter, HTTPException

from app.schemas.welfare import Topic, TopicsResponse, TopicWelfaresResponse
from app.services import welfare_repo
from app.services.topics import TOPICS

router = APIRouter(prefix="/api", tags=["welfare"])


@router.get("/topics", response_model=TopicsResponse)
def list_topics() -> TopicsResponse:
    return TopicsResponse(items=[Topic(**topic) for topic in TOPICS])


@router.get("/topics/{topic_id}/welfares", response_model=TopicWelfaresResponse)
def list_welfares(topic_id: str) -> TopicWelfaresResponse:
    topic = next((t for t in TOPICS if t["id"] == topic_id), None)
    if topic is None:
        raise HTTPException(status_code=404, detail="找不到這個主題")
    try:
        items = welfare_repo.list_welfares(topic_id)
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="服務忙碌中，請稍後再試")
    # 主題存在但沒資料時回空陣列，不回 404（合約 C 的約定）
    return TopicWelfaresResponse(topic=Topic(**topic), items=items)
