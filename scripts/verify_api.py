import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fastapi.testclient import TestClient

from app import database
from app.main import app

with TestClient(app) as c:
    r = c.get("/api/health"); print("health", r.status_code, r.json()); assert r.status_code == 200
    r = c.get("/api/feed"); j = r.json()
    print("feed", r.status_code, len(j["articles"]), j["sync"]); assert len(j["articles"]) == 6
    print("keys", sorted(j["articles"][0].keys()))
    for i in (1, 2):
        r = c.post("/api/sync/seed"); print("seed", i, r.json())
    with database.get_connection() as conn:
        n = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    print("row count", n); assert n == 6
print("ALL OK")
