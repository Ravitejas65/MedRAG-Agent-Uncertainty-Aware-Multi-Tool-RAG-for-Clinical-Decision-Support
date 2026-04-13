import os
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class LLMConfig:
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 2048
    temperature: float = 0.1
    api_key: Optional[str] = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY"))

@dataclass
class RetrievalConfig:
    pubmed_max_results: int = 10
    pubmed_chunk_size: int = 512
    pubmed_chunk_overlap: int = 64
    ncbi_api_key: Optional[str] = field(default_factory=lambda: os.getenv("NCBI_API_KEY"))
    guidelines_max_results: int = 6
    guidelines_chunk_size: int = 768
    guidelines_chunk_overlap: int = 96
    openfda_api_key: Optional[str] = field(default_factory=lambda: os.getenv("OPENFDA_API_KEY"))
    vectorstore_path: str = "./data/vectorstore"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    dense_weight: float = 0.7
    bm25_weight: float = 0.3
    top_k: int = 8

@dataclass
class AgentConfig:
    max_reflection_loops: int = 3
    reflection_threshold: float = 0.65
    min_evidence_chunks: int = 3
    conflict_detection_threshold: float = 0.4

@dataclass
class EvaluationConfig:
    benchmark_dataset: str = "bioasq"
    ece_bins: int = 10
    ragas_batch_size: int = 8
    results_dir: str = "./results"

@dataclass
class Config:
    llm: LLMConfig = field(default_factory=LLMConfig)
    retrieval: RetrievalConfig = field(default_factory=RetrievalConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    evaluation: EvaluationConfig = field(default_factory=EvaluationConfig)
    log_level: str = "INFO"
    debug: bool = False

config = Config()
