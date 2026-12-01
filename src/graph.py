"""
VeriCite Agentic Orchestration Graph (LangGraph StateGraph)

Implements a 4-node self-corrective RAG pipeline with a conditional query-rewriter loop:
  1. hybrid_retrieve   : Dense (FAISS) + Sparse (BM25) fused with RRF (k=60)
  2. relevance_grader  : Gemini 2.5 Flash structured JSON grader (or deterministic local fallback)
                         Routes via conditional edge to `query_rewriter` if <2 chunks pass (max 2 loops)
  3. citation_synthesizer : Grounded answer generator with strict inline [Doc-ID §Section] citations
                            and hallucination refusal when context is missing
  4. hallucination_guard  : Deterministic claim-level verifier producing Groundedness Score (0.0 - 1.0)
"""

from __future__ import annotations

import os
import re
import time
from typing import Any, Dict, List, Literal, Optional, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from src.hybrid_retriever import HybridRetriever, RetrievedChunk, tokenize


CITATION_REGEX = re.compile(r"\[([A-Z0-9-]+\s+§[0-9.]+)\]")
NUMBER_REGEX = re.compile(r"\b\d+(?:[.,]\d+)?\b")

GENERIC_QUERY_WORDS = {
    "what", "which", "when", "where", "who", "whom", "whose", "why", "how",
    "much", "many", "long", "often", "does", "do", "did", "must", "should",
    "would", "could", "can", "will", "shall", "need", "needs", "required",
    "require", "requires", "mandate", "mandates", "mandated", "rule", "rules",
    "regulation", "regulations", "standard", "standards", "guideline", "guidelines",
    "policy", "policies", "minimum", "maximum", "period", "time", "duration",
    "Indian", "indian", "india", "under", "within", "during", "between", "after",
    "before", "system", "systems", "device", "devices", "data", "security",
    "compliance", "report", "reporting", "specify", "specified", "explain",
    "describe", "list", "provide", "apply", "applies", "allow", "allowed",
    "happen", "happens", "used", "using", "use", "type", "format", "formats",
    "level", "rate", "limit", "limits", "threshold", "thresholds", "protocol",
}

DOMAIN_SYNONYMS: Dict[str, str] = {
    "breach": "incident compromise unauthorized access Annex-I CERT-In",
    "attack": "incident cyber ransomware DDoS Annex-I CERT-In",
    "cyber": "CERT-In 70B(6) IT Act incident security",
    "national": "CERT-In NCIIPC ERSS-112 India",
    "agency": "CERT-In NCIIPC DPB ARAI ICAT",
    "clock": "NTP IST samay1.nic.in NPL synchronization drift",
    "time": "NTP IST synchronization UTC+05:30 6 hours",
    "sync": "NTP IST NIC NPL samay1.nic.in 50 milliseconds",
    "log": "180 days retention SIEM WORM audit firewall DNS",
    "logs": "180 days retention SIEM WORM audit firewall DNS",
    "vpn": "subscriber KYC 5 years virtual private network",
    "crypto": "VDA virtual digital asset VASP wallet HSM MPC",
    "tokens": "VDA VASP digital assets 90% MPC HSM cold storage",
    "exchanges": "VDA VASP 90% cold storage 3-of-5 quorum",
    "signers": "3-of-5 multi-signature quorum MPC HSM cold storage",
    "cold": "air-gapped MPC HSM cold storage 90% 3-of-5",
    "blockchain": "VDA smart contract wallet MPC HSM",
    "supply": "SBOM CycloneDX SPDX VEX CVE 72 hours",
    "patch": "CVE 72 hours vulnerability mitigation SBOM",
    "cloud": "MeitY empaneled data residency AES-256 CMK zero-trust",
    "privacy": "DPDP Act 2023 Data Protection Board DPO DPIA",
    "personal": "DPDP Act 2023 Data Principal Data Fiduciary breach",
    "industrial": "OT ICS SCADA NCIIPC Purdue data diode",
    "factory": "OT ICS SCADA Purdue Level 3.5 data diodes",
    "controllers": "Modbus DNP3 OPC-UA IEC 61850 Purdue OT",
    "power": "NCIIPC Protected System OT ICS battery backup",
    "truck": "AIS-140 VLTD commercial vehicle",
    "tracker": "AIS-140 VLTD vehicle location tracking",
    "bus": "AIS-140 VLTD commercial vehicle",
    "buses": "AIS-140 VLTD commercial vehicle",
    "panic": "SOS EPB emergency button 112 ERSS IP1",
    "emergency": "SOS EPB EA packet IP1 112 ERSS 5 seconds",
    "police": "112 ERSS PCR dispatch 3 seconds SOS",
    "gps": "NavIC IRNSS GNSS CEP 15 meters TTFF",
    "navigation": "NavIC IRNSS GNSS dual constellation",
    "battery": "backup Li-ion 4 hours BMS thermal runaway 60 deg C",
    "tamper": "casing switch main power cut antenna cut alert",
    "dead": "offline dead-zone 40000 records flash history",
    "offline": "40000 records flash FIFO store-and-forward History",
    "coverage": "cellular dead zones 40000 records FIFO flash History",
    "backlog": "buffered 40000 records FIFO flash History",
    "replayed": "transmit buffered records Packet Status H History",
    "mountain": "hilly terrain highways cellular dead zones",
    "packet": "PVT EPB ALT HEL ASCII checksum CRC",
    "sim": "eSIM MFF2 dual-operator GSMA eUICC failover 60 seconds",
    "carrier": "dual-operator MNO eSIM failover 60 seconds",
    "firmware": "FOTA ECDSA signed bootloader dual-bank rollback",
    "rto": "VAHAN Form-A140 ARAI ICAT fitness renewal RFC",
    "approval": "ARAI ICAT GARC CIRT TAC CMVR Rule 126 COP",
    "can": "SAE J1939 ISO 15765 read-only listen-only PGN",
    "ev": "electric AIS-156 BMS SoC thermal runaway 60 deg C",
    "electric": "AIS-156 AIS-038 BMS thermal runaway 60 deg C",
    "temperature": "60 deg C dT/dt thermal runaway BMS module",
    "heating": "dT/dt 5 deg C/min 60 deg C thermal runaway BMS",
    "cell": "BMS cell-group module 60 deg C thermal runaway",
    "uptime": "99.5% SLA latency 50000 packets/second VLTD backend",
}


CORPUS_DOMAIN_ANCHORS = {
    "cert-in", "cert", "70b", "ais-140", "ais140", "vltd", "vlt", "dpdp", "dpb",
    "nciipc", "meity", "vahan", "arai", "icat", "garc", "cirt", "cmvr", "morth",
    "navic", "irnss", "erss", "112", "samay1.nic.in", "samay2.nic.in", "npl",
    "nic", "sbom", "cyclonedx", "spdx", "j1939", "ais-156", "ais-038", "form-a140",
    "vda", "vasp", "fiu-ind", "pmla", "esim", "mff2", "fota", "pvt", "epb",
}


class ChunkGrade(BaseModel):
    chunk_id: str = Field(description="Chunk identifier being graded")
    verdict: Literal["relevant", "irrelevant"] = Field(
        description="Whether this chunk provides direct evidence to answer the query"
    )
    score: float = Field(ge=0.0, le=1.0, description="Relevance confidence 0.0-1.0")
    rationale: str = Field(description="Concise justification for the verdict")


class BatchGradingResponse(BaseModel):
    grades: List[ChunkGrade]


class QueryRewriteResponse(BaseModel):
    rewritten_query: str = Field(description="Rewritten search query with domain-specific compliance terms")
    reasoning: str = Field(description="Why the query was expanded or clarified")


class VeriCiteState(TypedDict):
    query: str
    current_query: str
    loop_count: int
    max_loops: int
    top_k: int
    retrieved_chunks: List[Dict[str, Any]]
    graded_chunks: List[Dict[str, Any]]
    grading_results: List[Dict[str, Any]]
    rewritten_queries: List[str]
    answer: str
    citations_used: List[str]
    refused: bool
    groundedness_score: float
    claim_verifications: List[Dict[str, Any]]
    trace: List[Dict[str, Any]]
    llm_mode: str


class VeriCiteEngine:
    """
    Compiles and runs the VeriCite LangGraph StateGraph.
    Automatically uses `gemini-2.5-flash` when GEMINI_API_KEY is configured,
    and falls back seamlessly to deterministic local grading/synthesis when absent.
    """

    def __init__(
        self,
        retriever: Optional[HybridRetriever] = None,
        force_local: bool = False,
    ):
        self.retriever = retriever or HybridRetriever(force_local_embeddings=force_local)
        self.force_local = force_local

        # Precompute corpus vocabulary for out-of-scope entity detection
        self.corpus_vocab = set()
        for text in self.retriever.doc_texts:
            self.corpus_vocab.update(tokenize(text, remove_stopwords=False))

        self._gemini_client = None
        self.llm_mode = "local-deterministic"
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not force_local and api_key and "your_" not in api_key.lower():
            try:
                from google import genai

                self._gemini_client = genai.Client(api_key=api_key)
                self.llm_mode = "gemini-2.5-flash"
            except Exception:
                self._gemini_client = None
                self.llm_mode = "local-deterministic"

        self.graph = self._build_graph()

    def _build_graph(self):
        builder = StateGraph(VeriCiteState)

        builder.add_node("hybrid_retrieve", self._node_hybrid_retrieve)
        builder.add_node("relevance_grader", self._node_relevance_grader)
        builder.add_node("query_rewriter", self._node_query_rewriter)
        builder.add_node("citation_synthesizer", self._node_citation_synthesizer)
        builder.add_node("hallucination_guard", self._node_hallucination_guard)

        builder.add_edge(START, "hybrid_retrieve")
        builder.add_edge("hybrid_retrieve", "relevance_grader")
        builder.add_conditional_edges(
            "relevance_grader",
            self._route_after_grading,
            {
                "query_rewriter": "query_rewriter",
                "citation_synthesizer": "citation_synthesizer",
            },
        )
        builder.add_edge("query_rewriter", "hybrid_retrieve")
        builder.add_edge("citation_synthesizer", "hallucination_guard")
        builder.add_edge("hallucination_guard", END)

        return builder.compile()

    def _has_unknown_named_entities(self, query: str) -> bool:
        """
        Detects if a query centers on external standards, agencies, or proper entities
        that do not appear anywhere in the indexed compliance corpus (e.g., GDPR, HIPAA, FAA).
        """
        raw_words = re.findall(r"[A-Za-z0-9]+(?:[-.][A-Za-z0-9]+)*", query)
        unknown_entities = 0
        specific_anchors = 0

        for idx, word in enumerate(raw_words):
            lw = word.lower()
            if lw in CORPUS_DOMAIN_ANCHORS:
                specific_anchors += 1
                continue
            if lw in GENERIC_QUERY_WORDS or len(lw) <= 1:
                continue
            if lw in self.corpus_vocab:
                continue
            # All-caps acronyms (GDPR, HIPAA, HHS, PHI, FAA, PCI-DSS, NASA) or mid-sentence proper nouns
            is_acronym = word.isupper() and len(word) >= 2
            is_mid_proper = idx > 0 and word[0].isupper()
            if is_acronym or is_mid_proper:
                unknown_entities += 1

        return unknown_entities >= 1 and specific_anchors == 0

    # ------------------------------------------------------------------
    # Node 1: hybrid_retrieve
    # ------------------------------------------------------------------
    def _node_hybrid_retrieve(self, state: VeriCiteState) -> Dict[str, Any]:
        t0 = time.perf_counter()
        active_query = state["current_query"]
        top_k = state.get("top_k", 3)

        # Fetch top_k candidates via RRF (k=60); on rewrite loop, widen candidate pool slightly
        candidate_k = 12 if state.get("loop_count", 0) == 0 else 18
        hits: List[RetrievedChunk] = self.retriever.retrieve_hybrid(
            query=active_query,
            top_k=top_k,
            candidate_k=candidate_k,
            rrf_k=60,
        )
        chunk_dicts = [h.to_dict() for h in hits]
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        trace = list(state.get("trace", []))
        trace.append(
            {
                "node": "hybrid_retrieve",
                "loop": state.get("loop_count", 0),
                "duration_ms": elapsed_ms,
                "status": "ok",
                "summary": f"Retrieved {len(chunk_dicts)} chunks via RRF (k=60) for: '{active_query}'",
                "chunks": [c["citation_tag"] for c in chunk_dicts],
            }
        )
        return {"retrieved_chunks": chunk_dicts, "trace": trace}

    # ------------------------------------------------------------------
    # Node 2: relevance_grader
    # ------------------------------------------------------------------
    def _grade_with_gemini(
        self, query: str, chunks: List[Dict[str, Any]]
    ) -> Optional[List[Dict[str, Any]]]:
        if self._gemini_client is None or not chunks:
            return None
        try:
            from google.genai import types

            chunk_block = "\n\n".join(
                f"CHUNK_ID: {c['chunk_id']}\nSOURCE: {c['citation_tag']} - {c['doc_title']} / {c['section_title']}\nTEXT: {c['text']}"
                for c in chunks
            )
            prompt = (
                "You are a strict regulatory compliance relevance grader for VeriCite.\n"
                "Evaluate whether each chunk provides direct, factual evidence to answer the user query.\n"
                "If the query asks about an external regulation or system NOT covered in the chunks "
                "(e.g., GDPR, HIPAA, FAA, PCI-DSS, Mars rovers), mark chunks as 'irrelevant'.\n\n"
                f"USER QUERY: {query}\n\n"
                f"RETRIEVED CHUNKS:\n{chunk_block}"
            )
            response = self._gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BatchGradingResponse,
                    temperature=0.0,
                ),
            )
            parsed = BatchGradingResponse.model_validate_json(response.text)
            return [g.model_dump() for g in parsed.grades]
        except Exception:
            return None

    def _grade_locally(self, query: str, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Deterministic multi-signal relevance grader with out-of-scope entity guard."""
        if self._has_unknown_named_entities(query):
            return [
                {
                    "chunk_id": c["chunk_id"],
                    "verdict": "irrelevant",
                    "score": 0.05,
                    "rationale": "Query references external standards/entities absent from the indexed corpus.",
                }
                for c in chunks
            ]

        q_tokens_all = tokenize(query, remove_stopwords=True)
        q_specific = [t for t in q_tokens_all if t not in GENERIC_QUERY_WORDS]
        if not q_specific:
            q_specific = q_tokens_all

        # Expand query tokens with domain synonyms for semantic recall check
        expanded_terms = set(q_specific)
        for tok in q_specific:
            if tok in DOMAIN_SYNONYMS:
                expanded_terms.update(tokenize(DOMAIN_SYNONYMS[tok], remove_stopwords=True))

        grades: List[Dict[str, Any]] = []
        for c in chunks:
            doc_str = f"{c['doc_id']} {c['doc_title']} {c['section_title']} {c['text']}"
            c_tokens = set(tokenize(doc_str, remove_stopwords=True))
            exact_hits = sum(1 for t in q_specific if t in c_tokens)
            semantic_hits = sum(1 for t in expanded_terms if t in c_tokens)

            exact_ratio = exact_hits / max(len(q_specific), 1)
            semantic_ratio = semantic_hits / max(len(expanded_terms), 1)
            dense_sc = float(c.get("dense_score") or 0.0)
            bm25_sc = float(c.get("bm25_score") or 0.0)

            combined = (
                0.45 * exact_ratio
                + 0.25 * min(semantic_ratio * 2.2, 1.0)
                + 0.20 * max(dense_sc, 0.0)
                + 0.10 * min(bm25_sc / 8.0, 1.0)
            )
            combined = round(min(max(combined, 0.0), 1.0), 4)

            is_relevant = (
                (exact_hits >= 2 and combined >= 0.30)
                or (exact_ratio >= 0.40 and combined >= 0.28)
                or (semantic_hits >= 3 and dense_sc >= 0.35)
            )

            grades.append(
                {
                    "chunk_id": c["chunk_id"],
                    "verdict": "relevant" if is_relevant else "irrelevant",
                    "score": combined,
                    "rationale": (
                        f"Matched {exact_hits}/{len(q_specific)} specific query terms "
                        f"and {semantic_hits} semantic anchors (score={combined:.2f})."
                    ),
                }
            )
        return grades

    def _node_relevance_grader(self, state: VeriCiteState) -> Dict[str, Any]:
        t0 = time.perf_counter()
        chunks = state.get("retrieved_chunks", [])
        query = state["query"]

        grades = None
        used_mode = "local-deterministic"
        if not self.force_local and self._gemini_client is not None:
            grades = self._grade_with_gemini(query, chunks)
            if grades is not None:
                used_mode = "gemini-2.5-flash"

        if grades is None:
            grades = self._grade_locally(query, chunks)

        grade_map = {g["chunk_id"]: g for g in grades}
        graded_chunks: List[Dict[str, Any]] = []
        for c in chunks:
            g = grade_map.get(c["chunk_id"], {"verdict": "irrelevant", "score": 0.0, "rationale": ""})
            enriched = dict(c)
            enriched["grade_verdict"] = g["verdict"]
            enriched["grade_score"] = g["score"]
            enriched["grade_rationale"] = g["rationale"]
            if g["verdict"] == "relevant":
                graded_chunks.append(enriched)

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = list(state.get("trace", []))
        trace.append(
            {
                "node": "relevance_grader",
                "loop": state.get("loop_count", 0),
                "duration_ms": elapsed_ms,
                "status": "pass" if len(graded_chunks) >= 2 else "trigger_rewrite",
                "mode": used_mode,
                "summary": f"{len(graded_chunks)}/{len(chunks)} chunks graded relevant",
                "grades": grades,
            }
        )
        return {
            "graded_chunks": graded_chunks,
            "grading_results": grades,
            "trace": trace,
        }

    def _route_after_grading(self, state: VeriCiteState) -> str:
        graded = state.get("graded_chunks", [])
        loop_count = state.get("loop_count", 0)
        max_loops = state.get("max_loops", 2)

        # If query references out-of-corpus entities, allow at most 1 rewrite or go straight to refusal
        if len(graded) < 2 and loop_count < max_loops:
            return "query_rewriter"
        return "citation_synthesizer"

    # ------------------------------------------------------------------
    # Conditional Node: query_rewriter
    # ------------------------------------------------------------------
    def _rewrite_with_gemini(self, query: str, previous_rewrites: List[str]) -> Optional[str]:
        if self._gemini_client is None:
            return None
        try:
            from google.genai import types

            prompt = (
                "Rewrite the following compliance/engineering search query to improve hybrid BM25 + "
                "dense retrieval over Indian CERT-In cyber security guidelines (2022–2026) and AIS-140 "
                "commercial fleet telematics standards. Include exact regulatory acronyms or technical "
                "terms (e.g., CERT-In, Section 70B(6), NTP, 180 days, SBOM, DPDP, VLTD, NavIC, EPB/SOS, "
                "VAHAN, ARAI/ICAT) if applicable. Do not invent non-existent laws.\n\n"
                f"ORIGINAL QUERY: {query}\n"
                f"PREVIOUS ATTEMPTS: {previous_rewrites}"
            )
            response = self._gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=QueryRewriteResponse,
                    temperature=0.1,
                ),
            )
            parsed = QueryRewriteResponse.model_validate_json(response.text)
            return parsed.rewritten_query.strip()
        except Exception:
            return None

    def _rewrite_locally(self, query: str, loop_count: int) -> str:
        tokens = tokenize(query, remove_stopwords=True)
        per_token_terms: List[List[str]] = []
        for tok in tokens:
            if tok in DOMAIN_SYNONYMS:
                syn_tokens = DOMAIN_SYNONYMS[tok].split()
                slice_start = 0 if loop_count == 0 else 2
                per_token_terms.append(syn_tokens[slice_start : slice_start + 4])

        # Round-robin across matched tokens so early generic words don't crowd out later key concepts
        additions: List[str] = []
        for col in range(4):
            for group in per_token_terms:
                if col < len(group):
                    st = group[col]
                    if st.lower() not in query.lower() and st not in additions:
                        additions.append(st)
                if len(additions) >= 8:
                    break
            if len(additions) >= 8:
                break

        if not additions:
            # Strip filler words and focus on key nouns/numbers
            focused = [t for t in tokens if t not in GENERIC_QUERY_WORDS]
            return " ".join(focused) if focused else query
        return f"{query} {' '.join(additions)}"

    def _node_query_rewriter(self, state: VeriCiteState) -> Dict[str, Any]:
        t0 = time.perf_counter()
        loop_count = state.get("loop_count", 0)
        prev = list(state.get("rewritten_queries", []))

        rewritten = None
        if not self.force_local and self._gemini_client is not None:
            rewritten = self._rewrite_with_gemini(state["query"], prev)
        if not rewritten:
            rewritten = self._rewrite_locally(state["current_query"], loop_count)

        prev.append(rewritten)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = list(state.get("trace", []))
        trace.append(
            {
                "node": "query_rewriter",
                "loop": loop_count + 1,
                "duration_ms": elapsed_ms,
                "status": "rewritten",
                "summary": f"Rewrote query (loop {loop_count + 1}/{state.get('max_loops', 2)}): '{rewritten}'",
            }
        )
        return {
            "current_query": rewritten,
            "loop_count": loop_count + 1,
            "rewritten_queries": prev,
            "trace": trace,
        }

    # ------------------------------------------------------------------
    # Node 3: citation_synthesizer
    # ------------------------------------------------------------------
    def _synthesize_with_gemini(self, query: str, chunks: List[Dict[str, Any]]) -> Optional[str]:
        if self._gemini_client is None or not chunks:
            return None
        try:
            context_block = "\n\n".join(
                f"SOURCE {c['citation_tag']} ({c['doc_title']} — {c['section_title']}):\n{c['text']}"
                for c in chunks
            )
            prompt = (
                "You are VeriCite, a strict compliance answer synthesizer.\n"
                "Rules:\n"
                "1. Answer ONLY using facts explicitly present in the provided SOURCE chunks.\n"
                "2. End EVERY factual sentence or claim with its exact inline section citation tag "
                "using the exact format `[DOC-ID §Section]`, e.g., `[CERT-DIR-01 §1.2]`.\n"
                "3. If the provided sources do NOT answer the user's question, respond ONLY with: "
                "'REFUSAL: Insufficient grounded evidence in the VeriCite compliance corpus to answer this query.'\n"
                "4. Be concise (2-4 sentences) and preserve exact numbers, timelines, and standards.\n\n"
                f"QUESTION: {query}\n\nSOURCES:\n{context_block}"
            )
            response = self._gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text.strip()
        except Exception:
            return None

    def _synthesize_locally(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        """Deterministic extractive-citation synthesizer anchored strictly to graded chunks."""
        q_tokens = set(tokenize(query, remove_stopwords=True))
        q_specific = {t for t in q_tokens if t not in GENERIC_QUERY_WORDS} or q_tokens

        scored_sentences: List[tuple] = []
        for chunk_rank, c in enumerate(chunks):
            # Split into sentences cleanly without breaking abbreviations like S.O.S. or deg.
            raw_sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$])", c["text"].strip())
            for sent_idx, sent in enumerate(raw_sents):
                s_clean = sent.strip().rstrip(".")
                if len(s_clean) < 15:
                    continue
                s_tokens = set(tokenize(s_clean, remove_stopwords=True))
                overlap = len(q_specific & s_tokens)
                bonus = 0.4 if sent_idx == 0 else 0.0
                score = overlap + bonus - (0.15 * chunk_rank)
                scored_sentences.append((score, chunk_rank, sent_idx, s_clean, c["citation_tag"]))

        scored_sentences.sort(key=lambda x: x[0], reverse=True)

        selected: List[str] = []
        seen_tags = set()
        used_sentences = set()
        for score, _, _, s_clean, tag in scored_sentences:
            if s_clean in used_sentences:
                continue
            # Prefer diversity across top graded chunks, max 3 crisp cited claims
            if len(selected) >= 3:
                break
            if len(selected) >= 1 and tag in seen_tags and len(chunks) > 1:
                # Allow second sentence from same chunk only if no other chunk left
                if any(t not in seen_tags for _, _, _, _, t in scored_sentences):
                    continue
            used_sentences.add(s_clean)
            seen_tags.add(tag)
            selected.append(f"{s_clean} {tag}.")

        return " ".join(selected)

    def _node_citation_synthesizer(self, state: VeriCiteState) -> Dict[str, Any]:
        t0 = time.perf_counter()
        graded = state.get("graded_chunks", [])
        query = state["query"]

        if not graded:
            answer = (
                "REFUSAL: Insufficient grounded evidence in the VeriCite compliance corpus "
                "(CERT-In 2022–2026 & AIS-140) to answer this query. I cannot fabricate "
                "claims or extrapolate external regulatory standards."
            )
            refused = True
            citations_used: List[str] = []
            used_mode = self.llm_mode
        else:
            answer = None
            used_mode = "local-deterministic"
            if not self.force_local and self._gemini_client is not None:
                answer = self._synthesize_with_gemini(query, graded)
                if answer:
                    used_mode = "gemini-2.5-flash"
            if not answer:
                answer = self._synthesize_locally(query, graded)

            refused = answer.upper().startswith("REFUSAL:")
            citations_used = list(dict.fromkeys(f"[{m}]" for m in CITATION_REGEX.findall(answer)))

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = list(state.get("trace", []))
        trace.append(
            {
                "node": "citation_synthesizer",
                "loop": state.get("loop_count", 0),
                "duration_ms": elapsed_ms,
                "status": "refused" if refused else "synthesized",
                "mode": used_mode,
                "summary": (
                    "Refused unanswerable query cleanly"
                    if refused
                    else f"Synthesized grounded response citing {', '.join(citations_used)}"
                ),
            }
        )
        return {
            "answer": answer,
            "citations_used": citations_used,
            "refused": refused,
            "trace": trace,
        }

    # ------------------------------------------------------------------
    # Node 4: hallucination_guard
    # ------------------------------------------------------------------
    def _node_hallucination_guard(self, state: VeriCiteState) -> Dict[str, Any]:
        t0 = time.perf_counter()
        answer = state.get("answer", "")
        refused = state.get("refused", False)
        chunks = state.get("graded_chunks") or state.get("retrieved_chunks") or []
        chunk_by_tag = {c["citation_tag"]: c for c in chunks}

        verifications: List[Dict[str, Any]] = []
        if refused:
            groundedness_score = 1.0
            verifications.append(
                {
                    "claim": answer,
                    "cited_tags": [],
                    "supported": True,
                    "support_ratio": 1.0,
                    "reason": "Verified refusal: no unsupported claims generated.",
                }
            )
        else:
            claims = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\[])", answer.strip()) if s.strip()]
            if not claims:
                groundedness_score = 0.0
            else:
                claim_scores: List[float] = []
                for claim in claims:
                    tags = [f"[{m}]" for m in CITATION_REGEX.findall(claim)]
                    valid_tags = [t for t in tags if t in chunk_by_tag]
                    clean_claim = CITATION_REGEX.sub("", claim)
                    claim_tokens = set(tokenize(clean_claim, remove_stopwords=True))
                    claim_nums = set(NUMBER_REGEX.findall(clean_claim))

                    if not valid_tags:
                        verifications.append(
                            {
                                "claim": claim,
                                "cited_tags": tags,
                                "supported": False,
                                "support_ratio": 0.0,
                                "reason": "Missing valid inline [Doc-ID §Section] citation from retrieved context.",
                            }
                        )
                        claim_scores.append(0.0)
                        continue

                    combined_source_text = " ".join(chunk_by_tag[t]["text"] for t in valid_tags)
                    src_tokens = set(tokenize(combined_source_text, remove_stopwords=True))
                    src_nums = set(NUMBER_REGEX.findall(combined_source_text))

                    tok_overlap = (
                        len(claim_tokens & src_tokens) / max(len(claim_tokens), 1)
                        if claim_tokens
                        else 1.0
                    )
                    num_ok = claim_nums.issubset(src_nums) if claim_nums else True
                    support_ratio = round(tok_overlap * (1.0 if num_ok else 0.5), 4)
                    supported = support_ratio >= 0.55 and num_ok

                    verifications.append(
                        {
                            "claim": claim,
                            "cited_tags": valid_tags,
                            "supported": supported,
                            "support_ratio": support_ratio,
                            "reason": (
                                "Verified against cited section text and numeric literals."
                                if supported
                                else "Low lexical or numeric alignment with cited section."
                            ),
                        }
                    )
                    claim_scores.append(1.0 if supported else support_ratio)

                groundedness_score = round(sum(claim_scores) / len(claim_scores), 4)

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        trace = list(state.get("trace", []))
        trace.append(
            {
                "node": "hallucination_guard",
                "loop": state.get("loop_count", 0),
                "duration_ms": elapsed_ms,
                "status": "verified" if groundedness_score >= 0.8 else "warning",
                "summary": f"Groundedness Score = {groundedness_score:.2f} across {len(verifications)} claim(s)",
            }
        )
        return {
            "groundedness_score": groundedness_score,
            "claim_verifications": verifications,
            "trace": trace,
        }

    def run(self, query: str, top_k: int = 3, max_loops: int = 2) -> VeriCiteState:
        """Execute the full VeriCite LangGraph pipeline for a user query."""
        initial_state: VeriCiteState = {
            "query": query,
            "current_query": query,
            "loop_count": 0,
            "max_loops": max_loops,
            "top_k": top_k,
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
            "llm_mode": self.llm_mode,
        }
        return self.graph.invoke(initial_state)
