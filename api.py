"""REST API and MCP server. Run: uvicorn api:app, then open /docs. The MCP address is /mcp."""
from fastapi import FastAPI, HTTPException
from mcp.server.mcpserver import MCPServer
from openai import APIError
from pydantic import BaseModel, Field

from agent import agent_search
from rag import answer, search, search_parts

mcp = MCPServer("rbi-rules")


@mcp.tool()
def search_rbi_rules(query: str) -> list[dict]:
    """Search 19 RBI Master Directions on cards, UPI, wallets, KYC and fraud. Returns five passages."""
    return search(query)


mcp_app = mcp.streamable_http_app(stateless_http=True)
app = FastAPI(title="RBI rules assistant", lifespan=lambda app: mcp.session_manager.run())


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    use_agent: bool = False


@app.post("/ask")
def ask(body: Question):
    try:
        reply, sources = answer(body.question, agent_search if body.use_agent else search_parts)
    except APIError:  # usually the free AI limit
        raise HTTPException(503, "The AI service is busy or has reached its limit. Try again in a minute.")
    return {"answer": reply, "sources": sources}


app.mount("/", mcp_app)
