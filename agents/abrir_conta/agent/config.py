from dataclasses import dataclass
from functools import lru_cache

from bankagent_runtime import get_shared_runtime_config


@dataclass(frozen=True)
class AbrirContaConfig:
    groq_api_key: str | None
    groq_model: str
    mcp_gateway_url: str


@lru_cache
def get_abrir_conta_config() -> AbrirContaConfig:
    runtime = get_shared_runtime_config()
    return AbrirContaConfig(
        groq_api_key=runtime.groq_api_key,
        groq_model=runtime.groq_model,
        mcp_gateway_url=runtime.mcp_gateway_url,
    )
