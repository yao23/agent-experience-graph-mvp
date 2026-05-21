from __future__ import annotations

from typing import Iterable, List

from aeg.models import AgentRun, EventType, ValidationResult


class ValidationSuite:
    def __init__(
        self,
        max_failure_events: int = 2,
        max_total_tokens: int = 120_000,
        required_event_types: Iterable[EventType] = (EventType.OUTPUT,),
    ) -> None:
        self.max_failure_events = max_failure_events
        self.max_total_tokens = max_total_tokens
        self.required_event_types = tuple(required_event_types)

    def validate(self, run: AgentRun) -> List[ValidationResult]:
        event_types = {event.type for event in run.events}
        total_tokens = sum(event.tokens.total for event in run.events)
        failures = sum(1 for event in run.events if event.type == EventType.FAILURE)
        results = [
            ValidationResult(
                name="required_events",
                passed=all(event_type in event_types for event_type in self.required_event_types),
                detail="required trace phases are present",
            ),
            ValidationResult(
                name="failure_budget",
                passed=failures <= self.max_failure_events,
                detail=f"{failures} failure events observed; budget is {self.max_failure_events}",
            ),
            ValidationResult(
                name="token_budget",
                passed=total_tokens <= self.max_total_tokens,
                detail=f"{total_tokens} tokens observed; budget is {self.max_total_tokens}",
            ),
            ValidationResult(
                name="multi_agent_traceability",
                passed=bool(run.agent_ids) and all(event.agent_id for event in run.events),
                detail="all events are tied to an agent id",
            ),
        ]
        return results
