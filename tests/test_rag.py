from src.tools.pdf_rag_tool import search_pdfs


def test_search_pdfs_retrieves_delta_lake_context():
    output = search_pdfs.invoke({"query": "Delta Lake ACID transactions"})
    assert isinstance(output, str)
    assert len(output) > 50
    assert "No relevant information found" not in output
    assert "[File:" in output