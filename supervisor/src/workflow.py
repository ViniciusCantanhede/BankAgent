import logging
import uuid
from operator import add
from typing import Annotated, TypedDict

from ag_ui.core import (
    EventType,
    TextMessageContentEvent,
    TextMessageEndEvent,
    TextMessageStartEvent,
)
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel

from src.a2a_gateway import gateway
from src.agents import classifique_intencao_do_usuario
from src.config import get_supervisor_config

logger = logging.getLogger(__name__)


class State(TypedDict):
    query: str
    responses: Annotated[list[str], add]


class StateUpdateEvent(BaseModel):
    type: str = "STATE_UPDATE"
    state: dict


async def no_de_roteamento(state: State):
    query = state.get("query", "")
    classifications = await classifique_intencao_do_usuario(query)
    logger.info("Classificação: %s", classifications)
    return [Send(c["agent"], {"query": c["query"]}) for c in classifications]


async def cartao_credito_node(state: State):
    query = state.get("query", "")
    agent_url = get_supervisor_config().agents["cartao_credito"]
    logger.info("Executando agente CARTAO_CREDITO")
    resposta = await gateway.request_agent(query, agent_url)
    return {"responses": [resposta]}


async def abrir_conta_node(state: State):
    query = state.get("query", "")
    agent_url = get_supervisor_config().agents["abrir_conta"]
    logger.info("Executando agente ABRIR_CONTA")
    resposta = await gateway.request_agent(query, agent_url)
    return {"responses": [resposta]}


builder = StateGraph(State)
builder.add_node("cartao_credito", cartao_credito_node)
builder.add_node("abrir_conta", abrir_conta_node)
builder.add_conditional_edges(START, no_de_roteamento)
builder.add_edge("cartao_credito", END)
builder.add_edge("abrir_conta", END)
graph = builder.compile()


async def executar_supervisor(texto_usuario: str):
    input_state: State = {"query": texto_usuario, "responses": []}
    result = await graph.ainvoke(input_state)
    return "\n\n".join(result["responses"])


async def executar_supervisor_stream(input_data):
    messages = input_data.messages
    user_message = messages[-1].content if messages else ""
    assistant_id = str(uuid.uuid4())

    yield TextMessageStartEvent(
        type=EventType.TEXT_MESSAGE_START,
        message_id=assistant_id,
        role="assistant",
    )

    yield TextMessageContentEvent(
        type=EventType.TEXT_MESSAGE_CONTENT,
        message_id=assistant_id,
        delta="Analisando sua solicitação...\n\n",
    )

    state = {"user_query": user_message, "responses": []}
    yield StateUpdateEvent(state=state)

    classifications = await classifique_intencao_do_usuario(user_message)
    agentes = [c["agent"] for c in classifications]

    yield TextMessageContentEvent(
        type=EventType.TEXT_MESSAGE_CONTENT,
        message_id=assistant_id,
        delta=f"Agentes selecionados: {', '.join(agentes)}\n\n",
    )

    state["agents"] = agentes
    yield StateUpdateEvent(state=state)

    respostas = []
    config = get_supervisor_config()

    for classification in classifications:
        agent_name = classification["agent"]
        yield TextMessageContentEvent(
            type=EventType.TEXT_MESSAGE_CONTENT,
            message_id=assistant_id,
            delta=f"Chamando agente: {agent_name}...\n",
        )

        resposta = await gateway.request_agent(
            classification["query"],
            config.agents[agent_name],
        )
        respostas.append(resposta)

        yield TextMessageContentEvent(
            type=EventType.TEXT_MESSAGE_CONTENT,
            message_id=assistant_id,
            delta=f"{agent_name} respondeu\n\n",
        )

        state["responses"].append({agent_name: resposta})
        yield StateUpdateEvent(state=state)

    resposta_final = "\n\n".join(respostas)
    yield TextMessageContentEvent(
        type=EventType.TEXT_MESSAGE_CONTENT,
        message_id=assistant_id,
        delta=f"Resultado final:\n\n{resposta_final}",
    )
    yield TextMessageEndEvent(
        type=EventType.TEXT_MESSAGE_END,
        message_id=assistant_id,
    )
