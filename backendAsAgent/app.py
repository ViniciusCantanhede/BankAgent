from fastapi import FastAPI
from contextlib import asynccontextmanager

from discovery import discover_agents
from mcp_discovery import discover_tools

from registry import (
    AGENT_REGISTRY,
    build_index,
    resolve_agent
)

@asynccontextmanager 
async def lifesapn(app: FastAPI):
    agents = await discover_agents()
    tools = await discover_tools()

    AGENT_REGISTRY.update(agents)
    AGENT_REGISTRY.update(tools)

    build_index()
    print("Unified registry: ", AGENT_REGISTRY)
    yield

app = FastAPI(lifespan=lifesapn)

@app.get('/skills')
def listar_skills():
    return list(AGENT_REGISTRY)

@app.get("/resolve")
def resolve(query: str, top_k: int = 3, threshold: float = 0.3):
    result = resolve_Agent(query, top_k=top_k, threshold=threshold)

    if not result:
        return {"error": "Nenhum agente encontrado para a consulta."}
    return result

@app.get("/resolve/agents")
def resolve_agents(query: str, top_k: int = 3, threshold: float = 0.3):
    result = resolve_agent(query, top_k=top_k, threshold=threshold)

    if not result:
        return {"error": "Nenhum agente encontrado para a consulta."}
    return result

@app.get("/resolve/tools")
def resolve_tools(query: str, top_k: int = 3, threshold: float = 0.3):
    result = resolve_tools(query, top_k=top_k, threshold=threshold)

    if not result:
        return {"error": "Nenhuma ferramenta encontrada para a consulta."}
    return result

@app.get("/skills/agents")
def listar_agents():
    return {
        k: v for k, v in AGENT_REGISTRY.items()
        if v.get("type") == "agent"
    }


@app.get("/skills/tools")
def listar_tools():
    return {
        k: v for k, v in AGENT_REGISTRY.items()
        if v.get("type") == "tool"
    }


@app.get("/")
async def health():
    return {"status": "ok"}