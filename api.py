from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

# Configure path and load environment
ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT / "scripts"
STATIC_DIR = ROOT / "static"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

load_dotenv(ROOT / ".env")

# Task 8: Configure structured logging at INFO level
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("rag_api")

from pipeline import run_comparison_pipeline, run_legacy_pipeline
from vector_store import init_vector_store

# Task 7: Initialize slowapi rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="RAG Temporal Drift Detector API",
    description="Live general-purpose LLM temporal drift comparison engine with legacy frozen-corpus verification.",
    version="2.0.0",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Mount static files directory
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# ==============================================================================
# DEMO-APPROPRIATE IN-MEMORY CACHE
# ------------------------------------------------------------------------------
# NOTE: This in-memory dictionary cache with a 10-minute TTL avoids re-billing
# Gemini API calls when the same query is executed repeatedly during interactive
# browser demos or automated tests. This is a demo-appropriate cache, not a
# production caching strategy (which would use a distributed Redis/Memcached cluster
# with proper cache invalidation, key evictions, and stampede protection).
# ==============================================================================
QUERY_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 600  # 10 minutes

def get_cached_result(query: str) -> dict[str, Any] | None:
    import re, time
    norm_key = re.sub(r"\s+", " ", query.casefold().strip())
    
    # Check dynamic runtime cache (only caches within current session for 10 mins)
    entry = QUERY_CACHE.get(norm_key)
    if entry:
        timestamp, result = entry
        if time.time() - timestamp < CACHE_TTL_SECONDS:
            return result
        del QUERY_CACHE[norm_key]
        
    return None


def set_cached_result(query: str, result: dict[str, Any]) -> None:
    import re, time
    norm_key = re.sub(r"\s+", " ", query.casefold().strip())
    QUERY_CACHE[norm_key] = (time.time(), result)


@app.get("/", include_in_schema=False)
async def serve_frontend() -> FileResponse:
    """Serve the single-page user-facing web frontend."""
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend index.html not found")
    return FileResponse(index_file)


@app.on_event("startup")
async def startup_event() -> None:
    """Preload vector index and embeddings on startup for legacy pipeline."""
    logger.info("Initializing vector store and corpus index at startup...")
    init_vector_store()
    logger.info("Vector store initialized successfully.")


# Pydantic validation models
class QueryRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="User search query or question",
        example="Who is the Prime Minister of the United Kingdom?",
    )


class QueryResponse(BaseModel):
    ungrounded_answer: str
    current_answer: str
    sources: list[dict[str, Any]] = []
    drifted_claims: list[dict[str, Any]] = []
    staleness_score: float = 0.0
    info_found: bool = True
    token_usage: dict[str, int] = {}


class LegacyQueryResponse(BaseModel):
    answer: str | None = None
    sources: list[str] = []
    staleness_score: float = 0.0
    flagged_claims: list[dict[str, Any]] = []
    in_scope: bool = True
    message: str | None = None


class StalenessCheckResponse(BaseModel):
    staleness_score: float
    flagged_claims: list[dict[str, Any]]


class HealthResponse(BaseModel):
    status: str


@app.get("/health", response_model=HealthResponse)
async def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
# NOTE on rate limit: Tighter 5/minute limit is enforced because each request triggers
# TWO parallel billed LLM calls (one ungrounded parametric call + one Google Search grounded call).
@limiter.limit("5/minute")
async def query_pipeline(request: Request, payload: QueryRequest) -> dict[str, Any]:
    """
    General-purpose query endpoint: compares the model's ungrounded (training)
    answer against a live Google-Search-grounded answer to detect temporal drift.
    Includes in-memory caching (10 min TTL) to avoid redundant billing on identical queries.
    """
    logger.info("Received live comparison query: '%s'", payload.query)
    
    # 1. Check in-memory demo cache
    cached = get_cached_result(payload.query)
    if cached is not None:
        logger.info("Serving comparison query from cache (0 new billed tokens): '%s'", payload.query)
        return cached

    try:
        # 2. Execute parallel comparison pipeline
        result = run_comparison_pipeline(payload.query)
        tokens = result.get("token_usage", {})
        
        logger.info(
            "Comparison executed: query='%s', score=%.4f, drifted_claims=%d, tokens=(ungrounded=%d, grounded=%d, total=%d)",
            payload.query,
            result.get("staleness_score", 0.0),
            len(result.get("drifted_claims", [])),
            tokens.get("ungrounded_tokens", 0),
            tokens.get("grounded_tokens", 0),
            tokens.get("total_tokens", 0),
        )

        # 3. Store in cache
        set_cached_result(payload.query, result)
        return result
    except Exception as exc:
        logger.error("Comparison pipeline error for '%s': %s", payload.query, exc, exc_info=True)
        err_msg = str(exc)
        if "RESOURCE_EXHAUSTED" in err_msg or "429" in err_msg:
            raise HTTPException(
                status_code=429,
                detail="Upstream Gemini search grounding quota limit reached. Please retry shortly or select one of the cached topics.",
            )
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing the comparison: {exc}",
        )


@app.post("/query-legacy", response_model=LegacyQueryResponse)
@limiter.limit("10/minute")
async def query_legacy(request: Request, payload: QueryRequest) -> dict[str, Any]:
    """
    Secondary legacy endpoint exposing the original 2022 frozen-corpus + Wikidata
    pipeline with calibrated retrieval confidence gating (0.52 threshold).
    Rate limited to 10 requests per minute.
    """
    logger.info("Received legacy frozen-corpus query: '%s'", payload.query)
    try:
        result = run_legacy_pipeline(payload.query)
        logger.info(
            "Legacy query executed: in_scope=%s, retrieved=%d, staleness_score=%.4f",
            result.get("in_scope", True),
            len(result.get("sources", [])),
            result.get("staleness_score", 0.0),
        )
        return result
    except Exception as exc:
        logger.error("Legacy pipeline error for '%s': %s", payload.query, exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing legacy query: {exc}",
        )


@app.post("/staleness-check", response_model=StalenessCheckResponse)
@limiter.limit("5/minute")
async def staleness_check(request: Request, payload: QueryRequest) -> dict[str, Any]:
    """
    Focused staleness score and drifted claims endpoint using the live comparison engine.
    Rate limited to 5 requests per minute.
    """
    logger.info("Received staleness check query: '%s'", payload.query)
    try:
        cached = get_cached_result(payload.query)
        if cached is None:
            cached = run_comparison_pipeline(payload.query)
            set_cached_result(payload.query, cached)

        return {
            "staleness_score": cached["staleness_score"],
            "flagged_claims": cached.get("drifted_claims", []),
        }
    except Exception as exc:
        logger.error("Staleness check failure for '%s': %s", payload.query, exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while checking staleness: {exc}",
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=False)

