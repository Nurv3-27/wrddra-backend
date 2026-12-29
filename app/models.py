"""Pydantic v2 response schemas (camelCase JSON)."""
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Article(CamelModel):
    id: str
    url: str
    outlet: str
    country: str
    category: str
    original_language: str
    target_language: str
    original_title: str
    translated_title: str
    summary: str
    original_body: str
    translated_body: str
    published_at: str
    qaoa_score: float = 0.0
    updated_at: str | None = None


class SyncMeta(CamelModel):
    total_articles: int
    last_updated_at: str | None = None


class FeedResponse(CamelModel):
    mode: str
    articles: list[Article]
    sync: SyncMeta


class HealthResponse(CamelModel):
    status: str
    qiskit_version: str
    database: str


class SeedResponse(CamelModel):
    upserted: int
    total_articles: int
