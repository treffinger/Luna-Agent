from shared_models.agent_activity import CallActivity, OrchestratorStatus, SubagentActivity
from shared_models.chat_elements import Message, MessageReaction, ReadReceipt

IncomingElement = Message | MessageReaction | ReadReceipt | SubagentActivity | OrchestratorStatus | CallActivity
