from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from executor import CartaoDeCreditoExecutor

# -----------------------
# Definição do skill
# -----------------------
skill = AgentSkill(
    id="cartao_credito",
    name="Cartões de Crédito MDBank",
    description="Ajuda clientes com dúvidas, solicitação e limites de cartões de crédito.",
    tags=["cartão", "credito", "limite",
          "platinum", "gold", "silver", "mdzao"],
    examples=[
        "quais cartões vocês têm?",
        "quero solicitar um cartão platinum",
        "qual é o limite do meu cartão?",
        "posso aumentar meu limite?",
        "quero um cartão mdzao"
    ],
)

# -----------------------
# Agent Card
# -----------------------
agent_card = AgentCard(
    name="Agente de Cartões MDBank",
    description="Especialista em cartões de crédito do MDBank.",
    url="http://cartao_credito_agent:8000/",
    preferredTransport="JSONRPC",
    defaultInputModes=["text"],
    defaultOutputModes=["text"],
    skills=[skill],
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=False),
)
# -----------------------
# Request Handler
# -----------------------
handler = DefaultRequestHandler(
    agent_executor=CartaoDeCreditoExecutor(),
    task_store=InMemoryTaskStore(),
)

# -----------------------
# A2A Application
# -----------------------
app_builder = A2AStarletteApplication(
    agent_card=agent_card,
    http_handler=handler,
)
app = app_builder.build()
