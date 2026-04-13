# MedRAG-Agent 🏥

**A Multi-Tool Agentic RAG System for Clinical Decision Support**

> Research-grade implementation using LangGraph + CrewAI + Claude for biomedical evidence synthesis with uncertainty-aware reflection.

## Overview

MedRAG-Agent answers clinical queries by autonomously retrieving and synthesizing evidence from PubMed, clinical guidelines (WHO/FDA/NICE/ADA/AHA), and drug interaction databases (OpenFDA). It implements three publishable novelties:

1. **Adaptive tool selection** — classifies query intent and routes to the most relevant data sources
2. **Conflict-aware evidence fusion** — explicitly surfaces contradictions between sources and reasons about resolution
3. **Iterative self-correcting retrieval** — a reflection loop identifies knowledge gaps and issues targeted follow-up queries with calibrated confidence scores

## Architecture

```
Clinical Query
     │
     ▼
LangGraph Orchestrator
  ├── Intent Classifier (planner node)
  ├── Tool Router (conditional edges)
  │     ├── PubMed RAG          ← Hybrid dense+BM25 retrieval
  │     ├── Guidelines RAG      ← ChromaDB over WHO/FDA/NICE PDFs
  │     └── Drug Interaction    ← OpenFDA label API
  ├── Evidence Synthesizer      ← Cross-source fusion + conflict detection
  ├── Uncertainty Reflector     ← Self-critique + calibrated confidence
  └── Response Generator        ← Structured clinical output with citations
```

## Project Structure

```
medrag_agent/
├── agent/
│   ├── graph.py          LangGraph state graph
│   ├── nodes.py          All agent node implementations
│   ├── state.py          AgentState TypedDict
│   ├── prompts.py        All LLM prompt templates
│   └── crew.py           CrewAI multi-agent alternative
├── tools/
│   ├── pubmed_tool.py    PubMed search + dense retrieval
│   ├── guidelines_tool.py  Clinical guidelines RAG
│   └── drug_tool.py      OpenFDA drug interaction lookup
├── rag/
│   ├── embedder.py       Sentence-transformers embedding pipeline
│   ├── vectorstore.py    ChromaDB vector store manager
│   └── retriever.py      Hybrid retriever (dense + BM25)
├── evaluation/
│   ├── metrics.py        EM, F1, ECE, hallucination rate, RAGAS
│   ├── benchmark.py      Evaluation harness (BioASQ, PubMedQA)
│   └── uncertainty_calibration.py  Reliability diagram + ECE
├── data/
│   ├── sample_queries.json
│   └── guidelines/       ← Place downloaded PDFs here
├── tests/
│   └── test_agent.py
├── main.py               CLI entry point
├── config.py             Central configuration
├── setup_project.py      First-time setup script
├── requirements.txt
└── PAPER_OUTLINE.md      Full research paper outline
```

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your keys
export ANTHROPIC_API_KEY="sk-ant-..."
export NCBI_API_KEY="..."        # Free: ncbi.nlm.nih.gov/account
```

### 3. Setup

```bash
python setup_project.py
```

### 4. Run

```bash
# Single query
python main.py --query "First-line treatment for T2DM with CKD stage 3?"

# With patient context
python main.py \
  --query "Should I continue metformin?" \
  --age 65 \
  --conditions "type 2 diabetes,CKD stage 3" \
  --medications "metformin,lisinopril"

# Batch mode
python main.py --input data/sample_queries.json --mode batch --save results/output.json

# Interactive demo
python main.py --mode demo
```

### 5. Add clinical guidelines (recommended)

Download PDFs and place in `data/guidelines/`, then:

```bash
python -c "from tools.guidelines_tool import GuidelinesTool; GuidelinesTool().build_index('data/guidelines/')"
```

Suggested sources:
- [NICE Guidelines](https://www.nice.org.uk/guidance) — free download
- [ADA Standards of Care](https://diabetesjournals.org/care) — annual supplement
- [ACC/AHA Cardiovascular Guidelines](https://www.acc.org/guidelines)
- [WHO Essential Medicines](https://www.who.int/publications)

## Evaluation

```bash
# Sample benchmark (no dataset download needed)
python -m evaluation.benchmark --dataset sample

# BioASQ (requires HuggingFace datasets)
python -m evaluation.benchmark --dataset bioasq --max-samples 100 --output results/

# PubMedQA
python -m evaluation.benchmark --dataset pubmedqa --max-samples 100
```

### Metrics reported

| Metric | Description |
|--------|-------------|
| Exact Match (EM) | Normalised string match |
| Token F1 | Token-level precision/recall |
| ECE | Expected Calibration Error (↓ = better calibrated) |
| RAGAS Faithfulness | Are claims grounded in retrieved evidence? |
| RAGAS Answer Relevancy | Does response address the question? |
| Hallucination Rate | Sentences with no evidence grounding |
| Mean Reflection Loops | Average self-correction iterations |

## Configuration

All parameters in `config.py`:

```python
config.llm.model = "claude-sonnet-4-20250514"
config.retrieval.dense_weight = 0.7      # Hybrid retrieval weight
config.agent.max_reflection_loops = 3    # Reflection depth
config.agent.reflection_threshold = 0.65 # Confidence threshold for retry
```

## Research Paper

See `PAPER_OUTLINE.md` for the full paper structure, ablation study design, and results tables.

Key ablations:
- **A**: Routing accuracy — fraction of queries correctly routed per intent type
- **B**: With vs without conflict detection — F1 and hallucination rate
- **C**: Reflection loop depth — ΔF1 per loop (0 vs 1 vs 2 vs 3 loops)
- **D**: LangGraph vs CrewAI — quality vs latency tradeoff

## Citation

```bibtex
@article{medragagent2025,
  title={MedRAG-Agent: Uncertainty-Aware Multi-Tool Retrieval-Augmented Generation for Clinical Decision Support},
  author={Your Name},
  journal={arXiv preprint},
  year={2025}
}
```

---

⚠️ **Clinical Disclaimer**: MedRAG-Agent is a research system. All outputs are AI-generated and must be verified against current clinical guidelines and professional clinical judgment before any clinical application.
