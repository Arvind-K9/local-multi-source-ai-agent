from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.tools import tool
from src.config import (
    CHROMA_DB_DIR, RETRIEVER_K,
    EMBED_BASE_URL, EMBED_MODEL_NAME, EMBED_API_KEY
)

embeddings = OpenAIEmbeddings(
    model=EMBED_MODEL_NAME,
    base_url=EMBED_BASE_URL,
    api_key=EMBED_API_KEY,
    check_embedding_ctx_length=False
)

vectorstore = Chroma(
    persist_directory=str(CHROMA_DB_DIR),
    embedding_function=embeddings
)
retriever = vectorstore.as_retriever(search_kwargs={"k": RETRIEVER_K})

@tool
def search_pdfs(query: str) -> str:
    """Search indexed PDF documents for facts, policies, reports, or manuals."""
    docs = retriever.invoke(query)
    if not docs:
        return "No relevant information found in indexed PDFs."
    results = []
    for d in docs:
        src = d.metadata.get("source", "unknown")
        page = d.metadata.get("page", "?")
        results.append(f"[File: {src} | Page: {page}]\n{d.page_content}")
    return "\n\n---\n\n".join(results)
