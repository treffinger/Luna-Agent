from shared_models.agent_activity import CallActivity, OrchestratorStatus, SubagentActivity
from shared_models.chat_elements import Message, MessageReaction, ReadReceipt
from shared_models.mcp_auth import McpServerStates

IncomingElement = (
    Message | MessageReaction | ReadReceipt | SubagentActivity | OrchestratorStatus | CallActivity | McpServerStates
)
