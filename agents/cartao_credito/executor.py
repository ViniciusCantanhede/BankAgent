import logging
from a2a.server.agent_execution import AgentExecutor
from a2a.server.agent_execution.context import RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.server.tasks.task_updater import TaskUpdater
from a2a.types import Part, TextPart
from agent.cartoes import run_agent

logger = logging.getLogger("a2a")


class CartaoDeCreditoExecutor(AgentExecutor):

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        logger.info("agent.execute.cartao_credito")

        user_text = context.get_user_input()
        task_id = context.task_id
        context_id = context.context_id

        if not task_id or not context_id:
            raise ValueError("RequestContext sem task_id/context_id para resposta A2A")

        updater = TaskUpdater(event_queue, task_id=task_id, context_id=context_id)
        await updater.start_work()

        response_balance_agent = await run_agent(mensagem=user_text)
        message = updater.new_agent_message(
            parts=[Part(root=TextPart(text=str(response_balance_agent)))]
        )
        await updater.complete(message=message)

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        logger.info("agent.cancel.balance")
