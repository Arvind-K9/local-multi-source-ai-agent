from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from src.config import LLM_BASE_URL, LLM_MODEL_NAME, LLM_API_KEY, LLM_TEMPERATURE
from src.agent.prompts import SYSTEM_PROMPT
from src.tools.pdf_rag_tool import search_pdfs
from src.tools.spreadsheet_tool import inspect_spreadsheet, query_spreadsheet
from src.tools.sql_tool import get_sql_schema, run_sql_query
from src.tools.web_tool import web_search, scrape_webpage

def build_agent():
    llm = ChatOpenAI(
        model=LLM_MODEL_NAME,
        base_url=LLM_BASE_URL,
        api_key=LLM_API_KEY,
        temperature=LLM_TEMPERATURE,
        max_tokens=4096,
        extra_body={"chat_template_kwargs": {"enable_thinking": True}},
)

    tools = [
        search_pdfs,
        inspect_spreadsheet,
        query_spreadsheet,
        get_sql_schema,
        run_sql_query,
        web_search,
        scrape_webpage
    ]

    memory = MemorySaver()
    return create_react_agent(llm, tools, prompt=SYSTEM_PROMPT, checkpointer=memory)
