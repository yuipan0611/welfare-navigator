"""API B、C 測試：主題清單與主題福利清單，形狀照 docs/api-contract.md v0.2。"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_topics_returns_four_topics_in_card_order():
    res = client.get("/api/topics")
    assert res.status_code == 200
    items = res.json()["items"]
    assert [t["id"] for t in items] == ["housing", "parenting", "elderly", "work"]
    assert items[0] == {
        "id": "housing",
        "name": "居住與租屋",
        "description": "讓每一個家，都能安穩落腳",
    }


def test_topic_welfares_returns_topic_and_items():
    res = client.get("/api/topics/housing/welfares")
    assert res.status_code == 200
    body = res.json()
    assert body["topic"]["id"] == "housing"
    assert body["items"], "housing 應有示範資料"
    first = body["items"][0]
    assert set(first) == {
        "id", "title", "summary", "agency", "region", "source_url", "last_verified",
    }
    assert first["source_url"].startswith("https://")


def test_every_topic_has_welfares_from_demo_data():
    for topic_id in ["housing", "parenting", "elderly", "work"]:
        body = client.get(f"/api/topics/{topic_id}/welfares").json()
        assert body["topic"]["id"] == topic_id
        assert body["items"], f"{topic_id} 應有示範資料"


def test_unknown_topic_is_404():
    res = client.get("/api/topics/unknown/welfares")
    assert res.status_code == 404
    assert res.json()["detail"] == "找不到這個主題"
