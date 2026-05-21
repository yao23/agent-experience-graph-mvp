from __future__ import annotations

from typing import Dict, List

from aeg.models import CoordinationMessage


class CoordinationProtocol:
    def __init__(self) -> None:
        self.messages: List[CoordinationMessage] = []

    def handoff(
        self,
        sender: str,
        recipient: str,
        task: str,
        intent: str = "delegate",
        context: Dict[str, object] = None,
        required_outputs: List[str] = None,
    ) -> CoordinationMessage:
        message = CoordinationMessage(
            sender=sender,
            recipient=recipient,
            intent=intent,
            task=task,
            context=context or {},
            required_outputs=required_outputs or [],
        )
        self.messages.append(message)
        return message

    def inbox(self, agent_id: str) -> List[CoordinationMessage]:
        return [message for message in self.messages if message.recipient == agent_id]
