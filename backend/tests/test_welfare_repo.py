"""福利資料來源測試：沒設定資料庫時用示範資料，設定了就查 Supabase（Postgres）。"""
import psycopg
import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app
from app.services import welfare_repo

client = TestClient(app)


def test_without_database_falls_back_to_demo_data(monkeypatch):
    monkeypatch.setattr(config, "DATABASE_URL", "")
    monkeypatch.setattr(config, "PGHOST", "")
    items = welfare_repo.list_welfares("housing")
    assert items
    assert items[0].title == "300 億元中央擴大租金補貼"
    assert items[0].region == "全國"


class FakeCursor:
    def fetchall(self):
        return [
            (99, "測試補助", "一句話說明", "測試機關", "臺北市",
             "https://example.gov.tw/", "2026-12-12"),
        ]


class FakeConnection:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=None):
        assert "FROM welfares" in sql
        assert params == {"topic_id": "housing"}
        return FakeCursor()


def test_with_database_queries_welfares_table(monkeypatch):
    monkeypatch.setattr(config, "DATABASE_URL", "postgresql://example")
    monkeypatch.setattr(welfare_repo, "connect", lambda: FakeConnection())
    items = welfare_repo.list_welfares("housing")
    assert len(items) == 1
    assert items[0].id == 99
    assert items[0].region == "臺北市"
    assert items[0].last_verified == "2026-12-12"


def test_database_error_is_503(monkeypatch):
    monkeypatch.setattr(config, "DATABASE_URL", "postgresql://example")

    def broken_connect():
        raise psycopg.OperationalError("connection refused")

    monkeypatch.setattr(welfare_repo, "connect", broken_connect)
    res = client.get("/api/topics/housing/welfares")
    assert res.status_code == 503
    assert res.json()["detail"] == "服務忙碌中，請稍後再試"
