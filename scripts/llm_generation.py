from __future__ import annotations

import os
from pathlib import Path
from typing import Sequence

import google.generativeai as genai
from dotenv import load_dotenv

from baseline_rag import Document

# Load environment variables from .env if present
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

MODEL_ALIAS = "gemini-flash-latest"
GENAI_MODEL = os.environ.get("GEMINI_SEARCH_MODEL", "gemini-2.5-flash")


def get_gemini_api_key() -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY environment variable is not set. "
            "Please configure GEMINI_API_KEY in your environment or .env file."
        )
    return api_key


def get_genai_client() -> genai.Client:
    """Returns an authenticated client for the new google-genai SDK."""
    from google import genai
    return genai.Client(api_key=get_gemini_api_key())


def generate_grounded_answer(query: str) -> dict[str, Any]:
    """
    Generates a live, Google-Search-grounded answer using the google-genai SDK
    and types.Tool(google_search=types.GoogleSearch()).

    Returns:
        dict with:
            - answer (str): Generated grounded answer text
            - sources (list[dict[str, str]]): List of {"title": ..., "url": ...}
            - search_queries (list[str]): Search terms executed by Google Search
            - token_usage (dict[str, int]): Token counts for billing visibility
    """
    from google.genai import types

    client = get_genai_client()
    config = types.GenerateContentConfig(
        tools=[types.Tool(google_search=types.GoogleSearch())],
        temperature=0.2,
    )
    response = client.models.generate_content(
        model=GENAI_MODEL,
        contents=query,
        config=config,
    )

    answer_text = response.text.strip() if response and response.text else ""

    sources: list[dict[str, str]] = []
    search_queries: list[str] = []

    if response and response.candidates:
        c0 = response.candidates[0]
        gm = getattr(c0, "grounding_metadata", None)
        if gm:
            search_queries = list(getattr(gm, "web_search_queries", []) or [])
            chunks = getattr(gm, "grounding_chunks", []) or []
            seen_urls = set()
            for chunk in chunks:
                web = getattr(chunk, "web", None)
                if web and web.uri and web.uri not in seen_urls:
                    seen_urls.add(web.uri)
                    sources.append({
                        "title": web.title or "Google Search Source",
                        "url": web.uri,
                    })

    usage_meta = getattr(response, "usage_metadata", None)
    token_usage = {
        "prompt_tokens": getattr(usage_meta, "prompt_token_count", 0) if usage_meta else 0,
        "candidates_tokens": getattr(usage_meta, "candidates_token_count", 0) if usage_meta else 0,
        "total_tokens": getattr(usage_meta, "total_token_count", 0) if usage_meta else 0,
    }

    return {
        "answer": answer_text,
        "sources": sources,
        "search_queries": search_queries,
        "token_usage": token_usage,
    }


def generate_ungrounded_answer(query: str) -> dict[str, Any]:
    """
    Generates an answer from the model's pure parametric/training knowledge
    without retrieval tools. Deliberately ungrounded.

    Returns:
        dict with:
            - answer (str): Generated ungrounded answer text
            - token_usage (dict[str, int]): Token counts for billing visibility
    """
    client = get_genai_client()
    response = client.models.generate_content(
        model=GENAI_MODEL,
        contents=query,
    )

    answer_text = response.text.strip() if response and response.text else ""
    usage_meta = getattr(response, "usage_metadata", None)
    token_usage = {
        "prompt_tokens": getattr(usage_meta, "prompt_token_count", 0) if usage_meta else 0,
        "candidates_tokens": getattr(usage_meta, "candidates_token_count", 0) if usage_meta else 0,
        "total_tokens": getattr(usage_meta, "total_token_count", 0) if usage_meta else 0,
    }

    return {
        "answer": answer_text,
        "token_usage": token_usage,
    }


def build_grounded_prompt(query: str, retrieved_docs: Sequence[Document]) -> str:
    """
    Builds a grounded prompt instructing the model to answer ONLY from the provided context,
    and to explicitly say when the context is insufficient rather than guessing.
    (Preserved for legacy fixed-corpus pipeline).
    """
    context_blocks = "\n\n".join(
        f"Document [{doc.doc_id}]: {doc.text}" for doc in retrieved_docs
    )
    return (
        "You are a helpful and factual question-answering assistant.\n"
        "Answer the question below based ONLY on the provided context documents.\n"
        "Do NOT use any outside knowledge, unstated assumptions, or speculation.\n"
        "If the provided context does not contain sufficient information to answer the question, "
        'you must explicitly state: "Insufficient context to answer the question."\n\n'
        f"Context:\n{context_blocks}\n\n"
        f"Question: {query}\n\n"
        "Answer:"
    )


def generate_answer(query: str, retrieved_docs: Sequence[Document]) -> str:
    """
    Generates an answer using the legacy pilot approach
    grounded strictly in the retrieved documents.
    """
    try:
        api_key = get_gemini_api_key()
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(MODEL_ALIAS)

        prompt = build_grounded_prompt(query, retrieved_docs)
        response = model.generate_content(prompt)

        if response and hasattr(response, "text") and response.text:
            return response.text.strip()
    except Exception:
        pass
    return "Insufficient context to answer the question."
