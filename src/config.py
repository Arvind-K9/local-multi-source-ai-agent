import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# LLM (llama.cpp)
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://127.0.0.1:8080/v1")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "qwen3.6-35b-a3b")
LLM_API_KEY = os.getenv("LLM_API_KEY", "not-needed")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))

# Embeddings (Ollama)
EMBED_BASE_URL = os.getenv("EMBED_BASE_URL", "http://127.0.0.1:11434/v1")
EMBED_MODEL_NAME = os.getenv("EMBED_MODEL_NAME", "nomic-embed-text")
EMBED_API_KEY = os.getenv("EMBED_API_KEY", "not-needed")

# Paths
PDF_DIR = (BASE_DIR / os.getenv("PDF_DIR", "./data/pdfs")).resolve()
SPREADSHEET_DIR = (BASE_DIR / os.getenv("SPREADSHEET_DIR", "./data/spreadsheets")).resolve()
SQL_DB_PATH = (BASE_DIR / os.getenv("SQL_DB_PATH", "./data/sql/company_data.db")).resolve()
CHROMA_DB_DIR = (BASE_DIR / os.getenv("CHROMA_DB_DIR", "./storage/chroma_db")).resolve()

# RAG Tuning
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
RETRIEVER_K = int(os.getenv("RETRIEVER_K", "6"))
