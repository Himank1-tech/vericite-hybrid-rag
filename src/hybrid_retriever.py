"""
VeriCite Hybrid Retriever
Combines dense semantic vector search (FAISS IndexFlatIP with Gemini embeddings
or local SVD-LSA dense embeddings) and sparse lexical search (rank_bm25 BM25Okapi)
using Reciprocal Rank Fusion (RRF, k=60).
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from src.corpus_builder import CHUNKS_PATH, CorpusChunk, build_corpus


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9]+(?:[-./][a-zA-Z0-9]+)*")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "how", "in", "is", "it", "its", "of", "on", "or", "that", "the",
    "to", "was", "were", "what", "when", "where", "which", "who", "why", "will",
    "with", "under", "must", "can", "does", "do", "all", "any", "into", "per",
}


def tokenize(text: str, remove_stopwords: bool = True) -> List[str]:
    """Lowercase alphanumeric tokenizer preserving hyphenated codes like AIS-140 or CERT-In."""
    tokens = [t.lower() for t in TOKEN_PATTERN.findall(text)]
    if remove_stopwords:
        return [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    return tokens


@dataclass
class RetrievedChunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    domain: str
    section_id: str
    section_title: str
    citation_tag: str
    text: str
    score: float
    retriever: str
    dense_rank: Optional[int] = None
    dense_score: Optional[float] = None
    bm25_rank: Optional[int] = None
    bm25_score: Optional[float] = None
    rrf_score: Optional[float] = None

    def to_dict(self) -> Dict:
        return asdict(self)


class EmbeddingBackend:
    """
    Dense embedding backend supporting:
      1. Google Gemini embeddings (`gemini-embedding-001`) when GEMINI_API_KEY is active.
      2. Zero-setup local dense semantic LSA embeddings (TF-IDF + TruncatedSVD)
         normalized onto the unit hypersphere for FAISS cosine similarity search.
    """

    def __init__(self, texts: List[str], force_local: bool = False):
        self.mode = "local-lsa"
        self._gemini_client = None
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._svd: Optional[TruncatedSVD] = None

        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        use_gemini = (
            not force_local
            and bool(api_key)
            and "your_" not in api_key.lower()
            and os.getenv("VERICITE_USE_GEMINI_EMBEDDINGS", "true").lower() == "true"
        )

        if use_gemini:
            try:
                from google import genai

                self._gemini_client = genai.Client(api_key=api_key)
                # Probe once on the first document to verify connectivity/quota
                probe = self._embed_gemini([texts[0]])
                if probe is not None and probe.shape[0] == 1:
                    self.mode = "gemini-embedding-001"
                    self.doc_matrix = self._embed_gemini(texts)
                    return
            except Exception:
                self._gemini_client = None

        # Zero-setup deterministic local dense semantic embeddings
        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.9,
            sublinear_tf=True,
            stop_words="english",
        )
        tfidf_matrix = self._vectorizer.fit_transform(texts)
        n_components = min(32, max(8, tfidf_matrix.shape[0] - 1), tfidf_matrix.shape[1] - 1)
        self._svd = TruncatedSVD(n_components=n_components, random_state=42)
        dense = self._svd.fit_transform(tfidf_matrix)
        self.doc_matrix = normalize(dense, norm="l2").astype(np.float32)

    def _embed_gemini(self, texts: List[str]) -> Optional[np.ndarray]:
        if self._gemini_client is None:
            return None
        vectors: List[List[float]] = []
        # Batch in chunks of 16
        for idx in range(0, len(texts), 16):
            batch = texts[idx : idx + 16]
            resp = self._gemini_client.models.embed_content(
                model="gemini-embedding-001",
                contents=batch,
            )
            for emb in resp.embeddings:
                vectors.append(emb.values)
        arr = np.asarray(vectors, dtype=np.float32)
        return normalize(arr, norm="l2").astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        if self.mode == "gemini-embedding-001" and self._gemini_client is not None:
            try:
                arr = self._embed_gemini([query])
                if arr is not None:
                    return arr
            except Exception:
                pass
        tfidf_q = self._vectorizer.transform([query])
        dense_q = self._svd.transform(tfidf_q)
        return normalize(dense_q, norm="l2").astype(np.float32)


class HybridRetriever:
    """
    Production hybrid retriever combining FAISS dense vector search and BM25 sparse search
    via Reciprocal Rank Fusion (RRF, k=60).
    """

    def __init__(self, chunks_path: Path = CHUNKS_PATH, force_local_embeddings: bool = False):
        if not chunks_path.exists():
            build_corpus()

        raw_chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
        self.chunks: List[CorpusChunk] = [CorpusChunk(**item) for item in raw_chunks]

        # Build indexable documents combining metadata + section body
        self.doc_texts: List[str] = [
            f"{c.doc_id} {c.doc_title} {c.section_id} {c.section_title}. {c.text}"
            for c in self.chunks
        ]

        # 1. Dense FAISS Index (Inner Product on L2-normalized vectors == Cosine Similarity)
        self.embedder = EmbeddingBackend(self.doc_texts, force_local=force_local_embeddings)
        dim = self.embedder.doc_matrix.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dim)
        self.faiss_index.add(self.embedder.doc_matrix)

        # 2. Sparse BM25 Index
        self.bm25_corpus = [tokenize(t, remove_stopwords=True) for t in self.doc_texts]
        self.bm25 = BM25Okapi(self.bm25_corpus, k1=1.5, b=0.75)

    def _to_retrieved(
        self,
        idx: int,
        score: float,
        retriever: str,
        dense_rank: Optional[int] = None,
        dense_score: Optional[float] = None,
        bm25_rank: Optional[int] = None,
        bm25_score: Optional[float] = None,
        rrf_score: Optional[float] = None,
    ) -> RetrievedChunk:
        c = self.chunks[idx]
        return RetrievedChunk(
            chunk_id=c.chunk_id,
            doc_id=c.doc_id,
            doc_title=c.doc_title,
            domain=c.domain,
            section_id=c.section_id,
            section_title=c.section_title,
            citation_tag=c.citation_tag,
            text=c.text,
            score=round(float(score), 6),
            retriever=retriever,
            dense_rank=dense_rank,
            dense_score=round(float(dense_score), 4) if dense_score is not None else None,
            bm25_rank=bm25_rank,
            bm25_score=round(float(bm25_score), 4) if bm25_score is not None else None,
            rrf_score=round(float(rrf_score), 6) if rrf_score is not None else None,
        )

    def _dense_search_indices(self, query: str, top_k: int) -> List[Tuple[int, float]]:
        q_vec = self.embedder.embed_query(query)
        k = min(top_k, len(self.chunks))
        scores, indices = self.faiss_index.search(q_vec, k)
        results: List[Tuple[int, float]] = []
        for idx, sc in zip(indices[0], scores[0]):
            if idx >= 0:
                results.append((int(idx), float(sc)))
        return results

    def _bm25_search_indices(self, query: str, top_k: int) -> List[Tuple[int, float]]:
        q_tokens = tokenize(query, remove_stopwords=True)
        if not q_tokens:
            q_tokens = tokenize(query, remove_stopwords=False)
        raw_scores = self.bm25.get_scores(q_tokens)
        ranked = np.argsort(raw_scores)[::-1][: min(top_k, len(self.chunks))]
        return [(int(idx), float(raw_scores[idx])) for idx in ranked]

    def retrieve_dense(self, query: str, top_k: int = 3) -> List[RetrievedChunk]:
        """Baseline A: Naive Dense-Only Vector Search (top_k=3)."""
        hits = self._dense_search_indices(query, top_k=top_k)
        return [
            self._to_retrieved(
                idx=idx,
                score=sc,
                retriever="dense_faiss",
                dense_rank=rank,
                dense_score=sc,
            )
            for rank, (idx, sc) in enumerate(hits, start=1)
        ]

    def retrieve_bm25(self, query: str, top_k: int = 3) -> List[RetrievedChunk]:
        """Baseline B: BM25 Keyword-Only Search (top_k=3)."""
        hits = self._bm25_search_indices(query, top_k=top_k)
        return [
            self._to_retrieved(
                idx=idx,
                score=sc,
                retriever="bm25_sparse",
                bm25_rank=rank,
                bm25_score=sc,
            )
            for rank, (idx, sc) in enumerate(hits, start=1)
        ]

    def retrieve_hybrid(
        self,
        query: str,
        top_k: int = 3,
        candidate_k: int = 12,
        rrf_k: int = 60,
    ) -> List[RetrievedChunk]:
        """
        VeriCite Hybrid Retriever:
        Fuses Dense FAISS rankings and Sparse BM25 rankings using Reciprocal Rank Fusion:
            RRF(d) = 1 / (rrf_k + rank_dense(d)) + 1 / (rrf_k + rank_bm25(d))
        """
        dense_hits = self._dense_search_indices(query, top_k=candidate_k)
        bm25_hits = self._bm25_search_indices(query, top_k=candidate_k)

        dense_map: Dict[int, Tuple[int, float]] = {
            idx: (rank, sc) for rank, (idx, sc) in enumerate(dense_hits, start=1)
        }
        bm25_map: Dict[int, Tuple[int, float]] = {
            idx: (rank, sc) for rank, (idx, sc) in enumerate(bm25_hits, start=1)
        }

        all_indices = set(dense_map.keys()) | set(bm25_map.keys())
        fused: List[Tuple[int, float]] = []

        for idx in all_indices:
            rrf = 0.0
            if idx in dense_map:
                rrf += 1.0 / (rrf_k + dense_map[idx][0])
            if idx in bm25_map:
                # Only count BM25 contribution when BM25 score is strictly positive
                if bm25_map[idx][1] > 0.0:
                    rrf += 1.0 / (rrf_k + bm25_map[idx][0])
            fused.append((idx, rrf))

        fused.sort(key=lambda item: item[1], reverse=True)

        results: List[RetrievedChunk] = []
        for idx, rrf_sc in fused[:top_k]:
            d_rank, d_sc = dense_map.get(idx, (None, None))
            b_rank, b_sc = bm25_map.get(idx, (None, None))
            results.append(
                self._to_retrieved(
                    idx=idx,
                    score=rrf_sc,
                    retriever="hybrid_rrf",
                    dense_rank=d_rank,
                    dense_score=d_sc,
                    bm25_rank=b_rank,
                    bm25_score=b_sc,
                    rrf_score=rrf_sc,
                )
            )
        return results
