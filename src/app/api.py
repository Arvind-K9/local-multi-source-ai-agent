from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from src.agent.graph import build_agent

app = FastAPI(
    title="Local RAG & Multi-Source Agent API",
    version="0.1.0",
)

agent = build_agent()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User prompt for the agent")
    thread_id: str = Field(
        default="default-session",
        min_length=1,
        description="Conversation thread ID for MemorySaver state",
    )


class ChatResponse(BaseModel):
    thread_id: str
    reply: str


HTML_UI = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Local RAG & SQL Agent</title>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <style>
    body { font-family: system-ui, sans-serif; background: #121212; color: #eaeaea; max-width: 900px; margin: 0 auto; padding: 20px; display: flex; flex-direction: column; height: 95vh; }
    h2 { margin: 0 0 12px 0; font-size: 1.1rem; color: #9ecbff; }
    #chat { flex: 1; overflow-y: auto; border: 1px solid #2c2c2c; border-radius: 8px; padding: 16px; background: #1a1a1a; }
    .msg { margin-bottom: 16px; line-height: 1.55; }
    .user { color: #7ee787; font-weight: 600; }
    .bot { background: #22262c; padding: 12px 16px; border-radius: 8px; border-left: 3px solid #58a6ff; }
    table { border-collapse: collapse; width: 100%; margin: 10px 0; }
    th, td { border: 1px solid #444; padding: 6px 10px; text-align: left; }
    th { background: #2d333b; }
    form { display: flex; gap: 10px; margin-top: 12px; }
    input { flex: 1; padding: 12px; border-radius: 6px; border: 1px solid #333; background: #1e1e1e; color: #fff; font-size: 1rem; }
    button { padding: 12px 20px; border: none; border-radius: 6px; background: #238636; color: #fff; font-weight: 600; cursor: pointer; }
    button:disabled { opacity: 0.5; }
  </style>
</head>
<body>
  <h2>Local Multi-Source Agent (PDF RAG • SQLite • CSV • Web)</h2>
  <div id="chat"></div>
  <form id="form">
    <input id="input" placeholder="Ask about PDFs, SQL tables, or CSVs..." autocomplete="off" />
    <button id="btn" type="submit">Send</button>
  </form>
  <script>
    const chat = document.getElementById("chat");
    const form = document.getElementById("form");
    const input = document.getElementById("input");
    const btn = document.getElementById("btn");
    const threadId = "web-" + Math.random().toString(36).slice(2, 9);

    function addMsg(role, html) {
      const div = document.createElement("div");
      div.className = "msg " + role;
      div.innerHTML = html;
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
      return div;
    }

    form.onsubmit = async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = "";
      btn.disabled = true;
      addMsg("user", "You: " + text);
      const thinking = addMsg("bot", "<em>Thinking & querying tools...</em>");
      try {
        const res = await fetch("/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text, thread_id: threadId })
        });
        const data = await res.json();
        thinking.innerHTML = res.ok ? marked.parse(data.reply) : "Error: " + data.detail;
      } catch (err) {
        thinking.innerHTML = "Network error: " + err;
      } finally {
        btn.disabled = false;
        input.focus();
      }
    };
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def ui_home() -> str:
    return HTML_UI


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    try:
        config = {"configurable": {"thread_id": payload.thread_id}}
        result = agent.invoke(
            {"messages": [("user", payload.message)]},
            config=config,
        )
        last_message = result["messages"][-1]
        reply_text = getattr(last_message, "content", str(last_message))
        return ChatResponse(thread_id=payload.thread_id, reply=reply_text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc