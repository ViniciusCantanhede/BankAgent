import logging
import uuid

import httpx
from a2a.client import A2AClient, A2ACardResolver, create_text_message_object
from a2a.types import Message, MessageSendParams, SendMessageRequest
from a2a.utils.message import get_message_text

from src.config import get_supervisor_config

logger = logging.getLogger(__name__)


class AgentGateway:
    def __init__(self) -> None:
        config = get_supervisor_config()
        self._http_client = httpx.AsyncClient(timeout=config.http_timeout_seconds)
        self._client_cache: dict[str, A2AClient] = {}

    async def request_agent(self, message: str, agent_url: str) -> str:
        client = await self._get_client(agent_url)

        request = SendMessageRequest(
            id=str(uuid.uuid4()),
            params=MessageSendParams(
                message=create_text_message_object(content=message)
            ),
        )

        logger.info("Enviando mensagem para agente %s", agent_url)
        response = await client.send_message(request)
        payload = getattr(response, "root", response)

        error = getattr(payload, "error", None)
        if error:
            logger.error("Erro retornado pelo agente %s: %s", agent_url, error.message)
            return f"Erro do agente: {error.message}"

        result = payload.result
        if isinstance(result, Message):
            return get_message_text(result) or "Sem texto retornado pelo agente."

        status_message = getattr(result.status, "message", None)
        if status_message:
            return get_message_text(status_message) or "Sem texto retornado pelo agente."

        return "Sem resposta do agente."

    async def _get_client(self, agent_url: str) -> A2AClient:
        cached_client = self._client_cache.get(agent_url)
        if cached_client:
            return cached_client

        logger.info("Descobrindo AgentCard em %s", agent_url)
        resolver = A2ACardResolver(
            httpx_client=self._http_client,
            base_url=agent_url,
        )
        agent_card = await resolver.get_agent_card()
        logger.info("Agent encontrado: %s", agent_card.name)

        client = A2AClient(
            httpx_client=self._http_client,
            agent_card=agent_card,
        )
        self._client_cache[agent_url] = client
        return client


gateway = AgentGateway()
