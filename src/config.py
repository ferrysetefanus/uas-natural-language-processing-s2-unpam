"""Centralized configuration for the Agentic RAG SKU Standardization pipeline."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# Project root & directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
CACHE_DIR = DATA_DIR / "cache"
DOCS_DIR = PROJECT_ROOT / "docs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Load .env from project root if present
load_dotenv(PROJECT_ROOT / ".env")

# Default data paths
MASTER_SKU_PATH = DATA_DIR / "master_sku.csv"
EVAL_DIRTY_SKU_PATH = DATA_DIR / "eval_dirty_sku.csv"
SAMPLE_BATCH_PATH = DATA_DIR / "sample_batch_distributor.csv"
BENCHMARK_RESULTS_PATH = DATA_DIR / "benchmark_results.json"
BENCHMARK_PREDICTIONS_PATH = DATA_DIR / "benchmark_predictions.csv"

# Hugging Face & LLM API keys
HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Model names (Hugging Face Ecosystem + optional fallbacks)
HF_EMBEDDING_MODEL = os.getenv("HF_EMBEDDING_MODEL", "intfloat/multilingual-e5-small")
HF_LLM_MODEL = os.getenv("HF_LLM_MODEL", "Qwen/Qwen2.5-7B-Instruct")
GROQ_LLM_MODEL = os.getenv("GROQ_LLM_MODEL", "llama-3.1-8b-instant")
GEMINI_LLM_MODEL = os.getenv("GEMINI_LLM_MODEL", "gemini-3.5-flash-lite")

# Pipeline thresholds & retrieval settings
TOP_K_CANDIDATES = 5
FUZZY_NO_MATCH_THRESHOLD = 65.0          # RapidFuzz score (0-100)
EMBEDDING_NO_MATCH_THRESHOLD = 0.80      # Cosine similarity for E5 multilingual
AGENT_RETRY_THRESHOLD = 0.84             # Trigger Agentic query normalization if Top-1 < threshold
AUTO_MATCH_CONFIDENCE_THRESHOLD = 0.85   # Confidence threshold for AUTO_MATCH vs NEED_REVIEW

# Valid statuses
STATUS_AUTO_MATCH = "AUTO_MATCH"
STATUS_NEED_REVIEW = "NEED_REVIEW"
STATUS_NO_MATCH = "NO_MATCH"
NO_MATCH_SKU_ID = "NO_MATCH"
