"""API B、C 的回應形狀，對應 docs/api-contract.md v0.2 與 frontend/src/types/api.ts。"""
from pydantic import BaseModel

from app.schemas.chat import TopicId


class Topic(BaseModel):
    id: TopicId
    name: str
    description: str


class TopicsResponse(BaseModel):
    items: list[Topic]


class WelfareSummary(BaseModel):
    id: int
    title: str
    summary: str
    agency: str
    region: str
    source_url: str
    last_verified: str


class TopicWelfaresResponse(BaseModel):
    topic: Topic
    items: list[WelfareSummary]
