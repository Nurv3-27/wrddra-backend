from contextlib import asynccontextmanager
from typing import Literal

import qiskit
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import database
from .models import Article, FeedResponse, HealthResponse, SeedResponse, SyncMeta
from .seed import SAMPLE_ARTICLES


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    database.upsert_articles(SAMPLE_ARTICLES)
    yield


app = FastAPI(title="wrddra-backend", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse, response_model_by_alias=True)
def health():
    return HealthResponse(status="ok", qiskit_version=qiskit.__version__, database="sqlite")


@app.get("/api/feed", response_model=FeedResponse, response_model_by_alias=True)
def feed(
    country: str | None = None,
    lang: str | None = None,
    q: str | None = None,
    mode: Literal["standard", "qaoa"] = "standard",
):
    rows = database.get_articles(country=country, target_lang=lang, q=q)
    if mode == "qaoa":  # placeholder: real QAOA ranking comes later
        rows.sort(key=lambda r: r["qaoa_score"], reverse=True)
    status = database.get_sync_status()
    return FeedResponse(
        mode=mode,
        articles=[Article(**r) for r in rows],
        sync=SyncMeta(total_articles=status["total"], last_updated_at=status["last_updated"]),
    )


@app.get("/api/articles/{article_id}", response_model=Article, response_model_by_alias=True)
def get_article(article_id: str):
    row = database.get_article_by_id(article_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Article '{article_id}' not found")
    return Article(**row)


@app.post("/api/sync/seed", response_model=SeedResponse, response_model_by_alias=True)
def sync_seed():
    n = database.upsert_articles(SAMPLE_ARTICLES)
    return SeedResponse(upserted=n, total_articles=database.get_sync_status()["total"])
