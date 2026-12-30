import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"] == "sqlite"
    assert isinstance(body["qiskitVersion"], str) and body["qiskitVersion"]


def test_feed_returns_all_seeded_articles(client: TestClient):
    res = client.get("/api/feed")
    assert res.status_code == 200
    body = res.json()
    assert len(body["articles"]) == 6
    assert body["sync"]["totalArticles"] == 6


def test_feed_filter_by_country(client: TestClient):
    res = client.get("/api/feed", params={"country": "japan"})
    assert res.status_code == 200
    articles = res.json()["articles"]
    assert len(articles) == 1
    assert articles[0]["id"] == "nhk-001"
    assert articles[0]["country"] == "Japan"


def test_feed_filter_by_q_case_insensitive_across_fields(client: TestClient):
    # Matches translated_title ("offshore wind")
    res_translated = client.get("/api/feed", params={"q": "OFFSHORE WIND"})
    assert res_translated.status_code == 200
    assert [a["id"] for a in res_translated.json()["articles"]] == ["dw-001"]

    # Matches original_title ("Bruxelles")
    res_original = client.get("/api/feed", params={"q": "bruxelles"})
    assert res_original.status_code == 200
    assert [a["id"] for a in res_original.json()["articles"]] == ["lemonde-001"]

    # Matches summary ("Gaganyaan")
    res_summary = client.get("/api/feed", params={"q": "gaganyaan"})
    assert res_summary.status_code == 200
    assert [a["id"] for a in res_summary.json()["articles"]] == ["hindu-001"]


def test_feed_filter_by_q_and_country_combined(client: TestClient):
    res_match = client.get("/api/feed", params={"country": "UAE", "q": "artificial intelligence"})
    assert res_match.status_code == 200
    assert [a["id"] for a in res_match.json()["articles"]] == ["national-001"]

    res_empty = client.get("/api/feed", params={"country": "Brazil", "q": "semiconductor"})
    assert res_empty.status_code == 200
    assert res_empty.json()["articles"] == []


def test_get_article_by_id_found(client: TestClient):
    res = client.get("/api/articles/folha-001")
    assert res.status_code == 200
    article = res.json()
    assert article["id"] == "folha-001"
    assert article["outlet"] == "Folha"
    assert article["country"] == "Brazil"
    assert "translatedTitle" in article


def test_get_article_by_id_not_found(client: TestClient):
    res = client.get("/api/articles/nonexistent-id-999")
    assert res.status_code == 404
    body = res.json()
    assert "detail" in body


def test_sync_seed_idempotent_upsert(client: TestClient):
    res1 = client.post("/api/sync/seed")
    assert res1.status_code == 200
    assert res1.json() == {"upserted": 6, "totalArticles": 6}

    res2 = client.post("/api/sync/seed")
    assert res2.status_code == 200
    assert res2.json() == {"upserted": 6, "totalArticles": 6}

    with database.get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    assert count == 6
