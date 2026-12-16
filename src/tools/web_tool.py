from ddgs import DDGS
import trafilatura
from langchain_core.tools import tool

@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the live internet for latest news, documentation, or updated facts."""
    try:
        results = DDGS().text(query, max_results=max_results)
        if not results:
            return "No search results found."
        formatted = []
        for r in results:
            formatted.append(f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}")
        return "\n\n---\n\n".join(formatted)
    except Exception as e:
        return f"Web search error: {e}"

@tool
def scrape_webpage(url: str) -> str:
    """Fetch and extract clean readable text from a specific webpage URL."""
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return f"Failed to download content from {url}"
        text = trafilatura.extract(downloaded, output_format="markdown", include_links=False)
        if not text:
            return "No main text content could be extracted from this page."
        # Truncate to ~8,000 chars (~2,000 tokens) to protect your 16K context window
        return text[:8000] + ("\n...[Content truncated]" if len(text) > 8000 else "")
    except Exception as e:
        return f"Web scraping error: {e}"
