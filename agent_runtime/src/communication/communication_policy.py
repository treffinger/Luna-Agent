from .policy_violation_error import PolicyViolationError


class CommunicationPolicy:
    def __init__(self, orchestrator_id: str, chat_app_queues: set[str]) -> None:
        self._orchestrator_id = orchestrator_id
        self._chat_app_queues = chat_app_queues

    def check(self, sender_id: str, recipient_id: str) -> None:
        if recipient_id in self._chat_app_queues and sender_id != self._orchestrator_id:
            raise PolicyViolationError(
                f"Only the orchestrator can send messages to the user. Report to the orchestrator ({self._orchestrator_id}) instead."
            )
