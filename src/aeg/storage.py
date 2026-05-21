from __future__ import annotations

from typing import Dict, Iterable

from aeg.models import AgentEvent, AgentRun


class InMemoryTraceStore:
    """Small storage port that can be replaced by Neo4j or another trace store."""

    def __init__(self) -> None:
        self._runs: Dict[str, AgentRun] = {}

    def create_run(self, run: AgentRun) -> AgentRun:
        self._runs[run.id] = run
        return run

    def get_run(self, run_id: str) -> AgentRun:
        try:
            return self._runs[run_id]
        except KeyError as exc:
            raise KeyError(f"run not found: {run_id}") from exc

    def append_event(self, run_id: str, event: AgentEvent) -> AgentEvent:
        run = self.get_run(run_id)
        run.events.append(event)
        if event.agent_id not in run.agent_ids:
            run.agent_ids.append(event.agent_id)
        return event

    def list_runs(self) -> Iterable[AgentRun]:
        return tuple(self._runs.values())
