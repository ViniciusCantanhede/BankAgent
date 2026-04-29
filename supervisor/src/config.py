from dataclasses import dataclass
from functools import lru_cache

from bankagent_runtime import get_shared_runtime_config


@dataclass(frozen=True)
class SupervisorConfig:
    groq_api_key: str | None
    groq_model: str
    http_timeout_seconds: float
    agents: dict[str, str]


@lru_cache
def get_supervisor_config() -> SupervisorConfig:
    runtime = get_shared_runtime_config()
    return SupervisorConfig(
        groq_api_key=runtime.groq_api_key,
        groq_model=runtime.groq_model,
        http_timeout_seconds=runtime.http_timeout_seconds,
        agents={
            "abrir_conta": runtime.abrir_conta_url,
            "cartao_credito": runtime.cartao_credito_url,
        },
    )
