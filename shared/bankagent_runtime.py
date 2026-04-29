import os
from dataclasses import dataclass
from functools import lru_cache


DEFAULT_GROQ_MODEL = "qwen/qwen3-32b"
DEFAULT_HTTP_TIMEOUT_SECONDS = 30.0
DEFAULT_MCP_GATEWAY_URL = "http://recursos:8000/mcp_gateway"
DEFAULT_ABRIR_CONTA_URL = "http://abrir_conta_agent:8000"
DEFAULT_CARTAO_CREDITO_URL = "http://cartao_credito_agent:8000"


@dataclass(frozen=True)
class SharedRuntimeConfig:
    groq_api_key: str | None
    groq_model: str
    http_timeout_seconds: float
    mcp_gateway_url: str
    abrir_conta_url: str
    cartao_credito_url: str


def _get_env_float(name: str, default: float) -> float:
    raw_value = os.getenv(name)
    if raw_value is None or raw_value.strip() == "":
        return default
    try:
        return float(raw_value)
    except ValueError as exc:
        raise ValueError(f"Valor inválido para {name}: {raw_value}") from exc


@lru_cache
def get_shared_runtime_config() -> SharedRuntimeConfig:
    return SharedRuntimeConfig(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        groq_model=os.getenv("BANKAGENT_GROQ_MODEL", DEFAULT_GROQ_MODEL),
        http_timeout_seconds=_get_env_float(
            "BANKAGENT_HTTP_TIMEOUT_SECONDS",
            DEFAULT_HTTP_TIMEOUT_SECONDS,
        ),
        mcp_gateway_url=os.getenv(
            "BANKAGENT_MCP_URL",
            DEFAULT_MCP_GATEWAY_URL,
        ),
        abrir_conta_url=os.getenv(
            "BANKAGENT_AGENT_ABRIR_CONTA_URL",
            DEFAULT_ABRIR_CONTA_URL,
        ),
        cartao_credito_url=os.getenv(
            "BANKAGENT_AGENT_CARTAO_CREDITO_URL",
            DEFAULT_CARTAO_CREDITO_URL,
        ),
    )
