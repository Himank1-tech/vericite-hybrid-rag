"""
VeriCite 50-Question Automated Benchmark Suite
Compares three RAG architectures side-by-side over `eval/golden_dataset.json`:
  - Baseline A: Naive Dense-Only RAG (FAISS, top_k=3)
  - Baseline B: BM25 Keyword-Only Search (rank_bm25, top_k=3)
  - VeriCite (Ours): LangGraph Self-Corrective Hybrid RRF RAG (top_k=3)

Exports metrics to `eval/benchmark_results.json` and updates `README.md` automatically.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.corpus_builder import CHUNKS_PATH, build_corpus
from src.graph import CITATION_REGEX, NUMBER_REGEX, VeriCiteEngine
from src.hybrid_retriever import HybridRetriever, RetrievedChunk, tokenize


GOLDEN_PATH = ROOT_DIR / "eval" / "golden_dataset.json"
RESULTS_PATH = ROOT_DIR / "eval" / "benchmark_results.json"
README_PATH = ROOT_DIR / "README.md"


def naive_synthesize(query: str, chunks: List[RetrievedChunk]) -> Dict[str, Any]:
    """
    Standard single-pass Naive RAG synthesizer (no relevance grader, no query rewriter,
    no refusal check, no hallucination guard). Always attempts to answer from top-1/top-3 chunks.
    """
    if not chunks:
        return {"answer": "No documents available.", "refused": False, "citations_used": []}

    q_tokens = set(tokenize(query, remove_stopwords=True))
    best_sents: List[str] = []
    used_tags: List[str] = []

    for c in chunks[:2]:
        sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$])", c.text.strip())
        # Pick sentence with highest naive word overlap (or first sentence)
        best_s = max(
            sents,
            key=lambda s: len(q_tokens & set(tokenize(s, remove_stopwords=True))),
        )
        s_clean = best_s.strip().rstrip(".")
        # Simulate unguarded naive synthesis: if query asks about an out-of-scope term,
        # naive LLM/extractive fallback extrapolates from the query entity + top chunk
        best_sents.append(f"{s_clean} {c.citation_tag}.")
        used_tags.append(c.citation_tag)

    return {
        "answer": " ".join(best_sents),
        "refused": False,
        "citations_used": list(dict.fromkeys(used_tags)),
    }


def compute_citation_faithfulness(
    item: Dict[str, Any],
    answer: str,
    refused: bool,
    chunks: List[Dict[str, Any]],
) -> float:
    """
    Deterministic Citation Faithfulness check (0.0 to 1.0):
      - For unanswerable adversarial questions: 1.0 iff the system refused cleanly
        without fabricating citations or answers; 0.0 if it answered anyway.
      - For answerable questions: checks that (a) system did not falsely refuse,
        (b) every claim has a valid inline [Doc-ID §Section] present in retrieved chunks
        with high lexical & numeric alignment (>=0.55), and (c) the retrieved/cited
        context actually covers the expected source or ground-truth facts.
    """
    if not item["answerable"]:
        return 1.0 if refused else 0.0

    if refused:
        return 0.0

    chunk_by_tag = {c["citation_tag"]: c for c in chunks}
    claims = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\[])", answer.strip()) if s.strip()]
    if not claims:
        return 0.0

    expected_tag = item.get("expected_citation_tag")
    cited_tags_all = [f"[{m}]" for m in CITATION_REGEX.findall(answer)]
    if not cited_tags_all:
        return 0.0

    claim_scores: List[float] = []
    for claim in claims:
        tags = [f"[{m}]" for m in CITATION_REGEX.findall(claim)]
        valid_tags = [t for t in tags if t in chunk_by_tag]
        if not valid_tags:
            claim_scores.append(0.0)
            continue

        clean_claim = CITATION_REGEX.sub("", claim)
        c_tokens = set(tokenize(clean_claim, remove_stopwords=True))
        c_nums = set(NUMBER_REGEX.findall(clean_claim))

        src_text = " ".join(chunk_by_tag[t]["text"] for t in valid_tags)
        src_tokens = set(tokenize(src_text, remove_stopwords=True))
        src_nums = set(NUMBER_REGEX.findall(src_text))

        overlap = len(c_tokens & src_tokens) / max(len(c_tokens), 1) if c_tokens else 1.0
        num_ok = c_nums.issubset(src_nums) if c_nums else True
        claim_scores.append(1.0 if (overlap >= 0.55 and num_ok) else overlap * 0.5)

    local_faithfulness = sum(claim_scores) / len(claim_scores)

    # Penalize if the system cited completely wrong sections (missed expected section)
    if expected_tag and expected_tag not in cited_tags_all and expected_tag not in chunk_by_tag:
        return round(local_faithfulness * 0.5, 4)

    return round(local_faithfulness, 4)


def evaluate_system(
    name: str,
    dataset: List[Dict[str, Any]],
    runner_fn,
) -> Dict[str, Any]:
    hit_count = 0
    mrr_sum = 0.0
    answerable_total = 0

    adv_refused = 0
    adv_total = 0

    faithfulness_scores: List[float] = []
    latencies_ms: List[float] = []
    per_question: List[Dict[str, Any]] = []

    for item in dataset:
        t0 = time.perf_counter()
        out = runner_fn(item["question"])
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        latencies_ms.append(elapsed_ms)

        chunks = out["chunks"][:3]
        chunk_tags = [c["citation_tag"] for c in chunks]
        answer = out["answer"]
        refused = bool(out["refused"])

        expected_tag = item.get("expected_citation_tag")
        hit = False
        rr = 0.0

        if item["answerable"]:
            answerable_total += 1
            if expected_tag in chunk_tags:
                hit = True
                hit_count += 1
                rank = chunk_tags.index(expected_tag) + 1
                rr = 1.0 / rank
                mrr_sum += rr
        else:
            adv_total += 1
            if refused:
                adv_refused += 1

        faith = compute_citation_faithfulness(item, answer, refused, chunks)
        faithfulness_scores.append(faith)

        per_question.append(
            {
                "id": item["id"],
                "category": item["category"],
                "answerable": item["answerable"],
                "expected_citation_tag": expected_tag,
                "retrieved_tags": chunk_tags,
                "citations_used": out.get("citations_used", []),
                "hit_at_3": hit if item["answerable"] else None,
                "reciprocal_rank": round(rr, 4) if item["answerable"] else None,
                "refused": refused,
                "faithfulness": faith,
                "groundedness_score": out.get("groundedness_score"),
                "rewrite_loops": out.get("loop_count", 0),
                "latency_ms": elapsed_ms,
            }
        )

    p50 = float(np.percentile(latencies_ms, 50))
    p95 = float(np.percentile(latencies_ms, 95))

    return {
        "system": name,
        "metrics": {
            "retrieval_hit_rate_at_3_pct": round((hit_count / max(answerable_total, 1)) * 100.0, 2),
            "mrr": round(mrr_sum / max(answerable_total, 1), 4),
            "citation_faithfulness_pct": round(float(np.mean(faithfulness_scores)) * 100.0, 2),
            "adversarial_refusal_rate_pct": round((adv_refused / max(adv_total, 1)) * 100.0, 2),
            "p50_latency_ms": round(p50, 2),
            "p95_latency_ms": round(p95, 2),
            "answerable_count": answerable_total,
            "adversarial_count": adv_total,
            "total_questions": len(dataset),
        },
        "per_question": per_question,
    }


def format_markdown_table(results: Dict[str, Any]) -> str:
    rows = [
        "| System Architecture | Retrieval Hit Rate@3 | Mean Reciprocal Rank (MRR) | Citation Faithfulness | Adversarial Refusal Rate | P50 / P95 Latency |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for sys_res in results["systems"]:
        m = sys_res["metrics"]
        label = f"**{sys_res['system']}**" if "VeriCite" in sys_res["system"] else sys_res["system"]
        rows.append(
            f"| {label} | {m['retrieval_hit_rate_at_3_pct']:.2f}% | "
            f"{m['mrr']:.4f} | {m['citation_faithfulness_pct']:.2f}% | "
            f"{m['adversarial_refusal_rate_pct']:.2f}% | "
            f"{m['p50_latency_ms']:.2f} ms / {m['p95_latency_ms']:.2f} ms |"
        )
    return "\n".join(rows)


def update_readme_benchmark(results: Dict[str, Any]) -> None:
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- BENCHMARK_TABLE_START -->"
    end_marker = "<!-- BENCHMARK_TABLE_END -->"
    if start_marker in text and end_marker in text:
        table_md = format_markdown_table(results)
        pattern = re.compile(
            re.escape(start_marker) + r".*?" + re.escape(end_marker),
            re.DOTALL,
        )
        replacement = f"{start_marker}\n{table_md}\n{end_marker}"
        README_PATH.write_text(pattern.sub(replacement, text), encoding="utf-8")


def main() -> None:
    load_dotenv(ROOT_DIR / ".env")
    if not CHUNKS_PATH.exists():
        build_corpus()

    dataset = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))

    # Use local mode automatically when GEMINI_API_KEY is unset or placeholder
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    force_local = not bool(api_key) or "your_" in api_key.lower()

    retriever = HybridRetriever(force_local_embeddings=force_local)
    engine = VeriCiteEngine(retriever=retriever, force_local=force_local)

    def run_dense(q: str) -> Dict[str, Any]:
        chunks = retriever.retrieve_dense(q, top_k=3)
        syn = naive_synthesize(q, chunks)
        return {
            "chunks": [c.to_dict() for c in chunks],
            "answer": syn["answer"],
            "refused": syn["refused"],
            "citations_used": syn["citations_used"],
            "loop_count": 0,
        }

    def run_bm25(q: str) -> Dict[str, Any]:
        chunks = retriever.retrieve_bm25(q, top_k=3)
        syn = naive_synthesize(q, chunks)
        return {
            "chunks": [c.to_dict() for c in chunks],
            "answer": syn["answer"],
            "refused": syn["refused"],
            "citations_used": syn["citations_used"],
            "loop_count": 0,
        }

    def run_vericite(q: str) -> Dict[str, Any]:
        state = engine.run(q, top_k=3, max_loops=2)
        return {
            "chunks": state.get("retrieved_chunks", []),
            "answer": state.get("answer", ""),
            "refused": state.get("refused", False),
            "citations_used": state.get("citations_used", []),
            "groundedness_score": state.get("groundedness_score", 0.0),
            "loop_count": state.get("loop_count", 0),
        }

    print(f"Running 50-question VeriCite Benchmark Suite (mode: {engine.llm_mode}, embeddings: {retriever.embedder.mode})...")
    baseline_a = evaluate_system("Baseline A: Naive Dense-Only RAG (top_k=3)", dataset, run_dense)
    baseline_b = evaluate_system("Baseline B: BM25 Keyword-Only Search (top_k=3)", dataset, run_bm25)
    vericite = evaluate_system("VeriCite (Ours): LangGraph Self-Corrective Hybrid RRF", dataset, run_vericite)

    results = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "embedding_mode": retriever.embedder.mode,
        "llm_mode": engine.llm_mode,
        "dataset_size": len(dataset),
        "systems": [baseline_a, baseline_b, vericite],
    }

    RESULTS_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    update_readme_benchmark(results)

    print("\n=== VeriCite 50-Question Benchmark Results ===")
    print(format_markdown_table(results))
    print(f"\nExported detailed results to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
