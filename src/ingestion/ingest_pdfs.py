from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from src.config import (
    PDF_DIR, CHROMA_DB_DIR, CHUNK_SIZE, CHUNK_OVERLAP,
    EMBED_BASE_URL, EMBED_MODEL_NAME, EMBED_API_KEY
)

def ingest():
    print(f"Loading PDFs from: {PDF_DIR}")
    loader = PyPDFDirectoryLoader(str(PDF_DIR))
    docs = loader.load()
    if not docs:
        print("No PDF files found in data/pdfs/. Add a PDF and run again.")
        return

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks = [c for c in splitter.split_documents(docs) if c.page_content.strip()]
    print(f"Split {len(docs)} pages into {len(chunks)} non-empty chunks.")

    embeddings = OpenAIEmbeddings(
        model=EMBED_MODEL_NAME,
        base_url=EMBED_BASE_URL,
        api_key=EMBED_API_KEY,
        check_embedding_ctx_length=False  # <-- Sends raw strings to Ollama instead of token IDs
    )

    vectorstore = Chroma(
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DB_DIR)
    )

    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        vectorstore.add_documents(batch)
        print(f"Indexed {min(i + batch_size, len(chunks))}/{len(chunks)} chunks...")

    print(f"Successfully indexed into {CHROMA_DB_DIR}")

if __name__ == "__main__":
    ingest()
