"""SQLite persistence for wrddra."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "wrddra.db"

COLUMNS = [
    "url", "id", "outlet", "country", "category", "original_language",
    "target_language", "original_title", "translated_title", "summary",
    "original_body", "translated_body", "published_at", "qaoa_score",
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                url TEXT PRIMARY KEY,
                id TEXT NOT NULL,
                outlet TEXT NOT NULL,
                country TEXT NOT NULL,
                category TEXT NOT NULL,
                original_language TEXT NOT NULL,
                target_language TEXT NOT NULL,
                original_title TEXT NOT NULL,
                translated_title TEXT NOT NULL,
                summary TEXT NOT NULL,
                original_body TEXT NOT NULL,
                translated_body TEXT NOT NULL,
                published_at TEXT NOT NULL,
                qaoa_score REAL DEFAULT 0.0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    conn.close()


def upsert_articles(articles: list[dict]) -> int:
    """Insert or overwrite articles keyed by url. Returns rows processed."""
    cols = ", ".join(COLUMNS)
    params = ", ".join(f":{c}" for c in COLUMNS)
    updates = ", ".join(f"{c} = excluded.{c}" for c in COLUMNS if c != "url")
    sql = (
        f"INSERT INTO articles ({cols}) VALUES ({params}) "
        f"ON CONFLICT(url) DO UPDATE SET {updates}, updated_at = CURRENT_TIMESTAMP"
    )
    rows = [{c: a.get(c, 0.0 if c == "qaoa_score" else None) for c in COLUMNS} for a in articles]
    conn = get_connection()
    try:
        with conn:
            conn.executemany(sql, rows)
    finally:
        conn.close()
    return len(rows)


def get_articles(
    country: str | None = None,
    target_lang: str | None = None,
    q: str | None = None,
) -> list[dict]:
    sql = "SELECT * FROM articles WHERE 1=1"
    args: list = []
    if country:
        sql += " AND LOWER(country) = LOWER(?)"
        args.append(country)
    if target_lang:
        sql += " AND LOWER(target_language) = LOWER(?)"
        args.append(target_lang)
    if q and q.strip():
        pattern = f"%{q.strip().lower()}%"
        sql += (
            " AND (LOWER(original_title) LIKE ?"
            " OR LOWER(translated_title) LIKE ?"
            " OR LOWER(summary) LIKE ?)"
        )
        args.extend([pattern, pattern, pattern])
    sql += " ORDER BY published_at DESC"
    conn = get_connection()
    try:
        return [dict(r) for r in conn.execute(sql, args).fetchall()]
    finally:
        conn.close()


def get_article_by_id(article_id: str) -> dict | None:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM articles WHERE id = ?",
            (article_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_sync_status() -> dict:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS total, MAX(updated_at) AS last FROM articles"
        ).fetchone()
        return {"total": row["total"], "last_updated": row["last"]}
    finally:
        conn.close()
