"""
VeriCite FastAPI Server & Interactive Analytics Dashboard
Serves the dark-slate modern web UI with:
  - Live Query Playground with real-time LangGraph SSE execution trace
  - Clickable inline [Doc-ID §Section] citations & RRF score inspector
  - Benchmark Analytics dashboard powered by `eval/benchmark_results.json`
"""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, Generator, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel, Field

from src.corpus_builder import CHUNKS_PATH, build_corpus
from src.graph import VeriCiteEngine, VeriCiteState

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = ROOT_DIR / "templates"
BENCHMARK_RESULTS_PATH = ROOT_DIR / "eval" / "benchmark_results.json"

engine: Optional[VeriCiteEngine] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global engine
    if not CHUNKS_PATH.exists():
        build_corpus()
    engine = VeriCiteEngine()
    yield


app = FastAPI(
    title="VeriCite: Self-Corrective Hybrid RAG & Agentic Evaluation Engine",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=8)
    max_loops: int = Field(default=2, ge=0, le=3)


def _get_engine() -> VeriCiteEngine:
    global engine
    if engine is None:
        if not CHUNKS_PATH.exists():
            build_corpus()
        engine = VeriCiteEngine()
    return engine


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html_path = TEMPLATES_DIR / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.get("/api/health")
def health() -> Dict[str, Any]:
    eng = _get_engine()
    return {
        "status": "ok",
        "llm_mode": eng.llm_mode,
        "embedding_mode": eng.retriever.embedder.mode,
        "corpus_chunks": len(eng.retriever.chunks),
        "corpus_docs": len({c.doc_id for c in eng.retriever.chunks}),
    }


@app.post("/api/query")
def run_query(req: QueryRequest) -> Dict[str, Any]:
    eng = _get_engine()
    result = eng.run(query=req.query, top_k=req.top_k, max_loops=req.max_loops)
    return dict(result)


@app.post("/api/query/stream")
def stream_query(req: QueryRequest) -> StreamingResponse:
    """Streams LangGraph node updates in real time via Server-Sent Events (SSE)."""
    eng = _get_engine()

    initial_state: VeriCiteState = {
        "query": req.query,
        "current_query": req.query,
        "loop_count": 0,
        "max_loops": req.max_loops,
        "top_k": req.top_k,
        "retrieved_chunks": [],
        "graded_chunks": [],
        "grading_results": [],
        "rewritten_queries": [],
        "answer": "",
        "citations_used": [],
        "refused": False,
        "groundedness_score": 0.0,
        "claim_verifications": [],
        "trace": [],
        "llm_mode": eng.llm_mode,
    }

    def event_generator() -> Generator[str, None, None]:
        merged_state: Dict[str, Any] = dict(initial_state)
        for update in eng.graph.stream(initial_state, stream_mode="updates"):
            for node_name, node_payload in update.items():
                merged_state.update(node_payload)
                latest_step = (
                    merged_state["trace"][-1] if merged_state.get("trace") else {"node": node_name}
                )
                event_data = {
                    "type": "node_update",
                    "node": node_name,
                    "step": latest_step,
                    "loop_count": merged_state.get("loop_count", 0),
                    "current_query": merged_state.get("current_query", req.query),
                }
                yield f"data: {json.dumps(event_data)}\n\n"

        yield f"data: {json.dumps({'type': 'complete', 'result': merged_state})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/api/benchmark")
def get_benchmark() -> Dict[str, Any]:
    if not BENCHMARK_RESULTS_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="Benchmark results not found. Run `python eval/run_benchmark.py` first.",
        )
    return json.loads(BENCHMARK_RESULTS_PATH.read_text(encoding="utf-8"))


@app.get("/api/corpus")
def get_corpus() -> Dict[str, Any]:
    eng = _get_engine()
    chunks = [
        {
            "chunk_id": c.chunk_id,
            "doc_id": c.doc_id,
            "doc_title": c.doc_title,
            "domain": c.domain,
            "section_id": c.section_id,
            "section_title": c.section_title,
            "citation_tag": c.citation_tag,
            "effective_period": c.effective_period,
            "text": c.text,
        }
        for c in eng.retriever.chunks
    ]
    return {
        "total_docs": len({c["doc_id"] for c in chunks}),
        "total_sections": len(chunks),
        "chunks": chunks,
    }


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app:app", host=host, port=port, reload=False)
