# VeriCite: Self-Corrective Hybrid RAG & Agentic Evaluation Engine

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-10B981)](https://langchain-ai.github.io/langgraph/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Gemini 2.5 Flash](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)

**VeriCite** is a production-grade, standalone **Self-Corrective Hybrid RAG & Agentic Evaluation Engine** engineered for high-stakes regulatory compliance over Indian Cyber Security (**CERT-In Directions 2022–2026, DPDP Act 2023, NCIIPC**) and Commercial Fleet Telematics (**AIS-140 / VAHAN / ERSS-112**).

Built with a stateful **LangGraph** `StateGraph`, VeriCite fuses **FAISS dense semantic retrieval** with **BM25 sparse lexical search** via **Reciprocal Rank Fusion (`k=60`)**, grades retrieved evidence for relevance with a conditional **self-corrective query-rewriter loop**, synthesizes strict inline section citations (`[Doc-ID §Section]`), and runs a deterministic **Hallucination Guard** to score groundedness (`0.0 – 1.0`) and refuse out-of-scope adversarial queries.

---

## System Architecture

```mermaid
flowchart LR
    U["User Query"] --> N1["1. hybrid_retrieve\n(FAISS Dense + BM25 Sparse\nRRF k=60)"]
    N1 --> N2["2. relevance_grader\n(Gemini 2.5 Flash Structured JSON\nor Deterministic Verifier)"]
    N2 -->|"< 2 relevant chunks\n& loops < 2"| QR["Conditional Edge:\nquery_rewriter"]
    QR -->|"Rewritten Query"| N1
    N2 -->|">= 2 relevant chunks\nor max loops reached"| N3["3. citation_synthesizer\n(Inline [Doc-ID §Section]\n& Refusal Guard)"]
    N3 --> N4["4. hallucination_guard\n(Claim-Level Groundedness\nScore 0.0 - 1.0)"]
    N4 --> OUT["Verified Response + Trace"]
```

### Core Components
1. **`hybrid_retrieve` (`src/hybrid_retriever.py`)**: Combines L2-normalized dense embeddings in `FAISS IndexFlatIP` (supports `gemini-embedding-001` when `GEMINI_API_KEY` is configured, or zero-setup deterministic LSA-SVD semantic vectors offline) with `rank_bm25` (`BM25Okapi`) via Reciprocal Rank Fusion ($RRF(d) = \sum \frac{1}{60 + r_i(d)}$).
2. **`relevance_grader` + `query_rewriter` (`src/graph.py`)**: Evaluates retrieved chunks (`relevant` vs `irrelevant`) using `gemini-2.5-flash` structured JSON output (or deterministic multi-signal verification offline). If fewer than 2 chunks pass, triggers the `query_rewriter` conditional edge (max 2 loops) before re-retrieving.
3. **`citation_synthesizer` (`src/graph.py`)**: Synthesizes concise answers anchored strictly to `[Doc-ID §Section]` inline citations and issues an explicit refusal when grounding evidence is absent.
4. **`hallucination_guard` (`src/graph.py`)**: Verifies every claim sentence, inline citation tag, and numeric literal against the retrieved context to produce a deterministic **Groundedness Score (`0.0 – 1.0`)**.

---

## 50-Question Benchmark Results

Evaluated automatically via `python eval/run_benchmark.py` across `eval/golden_dataset.json` (**45 in-domain compliance questions** spanning all 45 sections + **5 unanswerable adversarial questions** testing hallucination refusal):

<!-- BENCHMARK_TABLE_START -->
| System Architecture | Retrieval Hit Rate@3 | Mean Reciprocal Rank (MRR) | Citation Faithfulness | Adversarial Refusal Rate | P50 / P95 Latency |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Baseline A: Naive Dense-Only RAG (top_k=3) | 97.78% | 0.9519 | 89.00% | 0.00% | 2.86 ms / 4.72 ms |
| Baseline B: BM25 Keyword-Only Search (top_k=3) | 97.78% | 0.9667 | 89.00% | 0.00% | 0.64 ms / 0.86 ms |
| **VeriCite (Ours): LangGraph Self-Corrective Hybrid RRF** | 100.00% | 0.9667 | 96.00% | 100.00% | 11.25 ms / 25.93 ms |
<!-- BENCHMARK_TABLE_END -->

> Reproduce or refresh the benchmark table and `eval/benchmark_results.json` at any time by running `python eval/run_benchmark.py`.

---

## Domain Knowledge Base (`data/corpus/`)

Included locally so VeriCite runs **out-of-the-box with zero external setup** (`15` documents / `45` structured sections):
- **Indian Cyber Security & CERT-In (2022–2026)** (`CERT-DIR-01` to `CERT-OT-08`): 6-hour incident reporting (`Section 70B(6)`), 180-day WORM log retention & NIC/NPL IST NTP sync, 5-year VPN/Cloud KYC, VDA/Web3 MPC cold storage, CycloneDX/SPDX SBOM & 72h CVE patching, MeitY sovereign cloud & Zero-Trust mTLS, DPDP Act dual reporting, and NCIIPC OT/ICS Purdue segmentation.
- **AIS-140 Commercial Fleet Telematics & RTO Standards** (`AIS140-HW-09` to `AIS140-AUD-15`): IP65 hardware & NavIC/IRNSS GNSS, 4-hour backup & tamper alerts, SOS panic buttons & 112 ERSS 3s dispatch, `$PVT/$EPB` ASCII CRC protocol & 40,000-record offline flash buffering, MFF2 dual-operator eSIM & signed A/B FOTA, ARAI/ICAT TAC & VAHAN `Form-A140`, SAE J1939 CAN-Bus & AIS-156 EV thermal runaway, and State VLTD 99.5% SLA.

---

## Quickstart

### 1. Install Dependencies
```bash
git clone https://github.com/Himank1-tech/vericite-hybrid-rag.git
cd vericite-hybrid-rag
pip install -r requirements.txt
```

### 2. Configure Environment (Optional for Live Gemini)
VeriCite works **100% out-of-the-box** in deterministic local mode without any API keys. To enable live `gemini-2.5-flash` grading/synthesis and `gemini-embedding-001` vectors:
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

### 3. Generate Corpus & Run 50-Question Benchmark
```bash
python src/corpus_builder.py
python eval/run_benchmark.py
```

### 4. Launch the Interactive Web UI (FastAPI + Tailwind/Chart.js)
```bash
python app.py
# Open http://localhost:8000 in your browser
```

---

## Project Structure
```text
rag-eval-agent/
├── app.py                      # FastAPI server + SSE LangGraph trace streaming
├── requirements.txt            # Pinned Python dependencies
├── .env.example                # Optional GEMINI_API_KEY configuration
├── templates/
│   └── index.html              # Dark-slate Tailwind + Chart.js UI (Playground, Analytics, Corpus)
├── src/
│   ├── __init__.py
│   ├── corpus_builder.py       # Generates 15-doc / 45-section compliance corpus
│   ├── hybrid_retriever.py     # FAISS dense + BM25 sparse + RRF (k=60)
│   └── graph.py                # LangGraph StateGraph (4 nodes + conditional query_rewriter)
├── eval/
│   ├── golden_dataset.json     # 50 ground-truth Q&A pairs (45 domain + 5 adversarial)
│   ├── run_benchmark.py        # Automated 3-way evaluation & README updater
│   └── benchmark_results.json  # Exported evaluation metrics & per-question telemetry
└── data/corpus/
    ├── chunks.json             # Indexed 45-section JSON corpus
    └── docs/*.md               # Human-readable Markdown reference standards
```
