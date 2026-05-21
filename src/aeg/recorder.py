from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, List

from aeg.analyzer import Analyzer
from aeg.models import AgentEvent, AgentRun, EventType, RunAnalysis, RunStatus, TokenUsage, WorkflowMatch
from aeg.retrieval import WorkflowRetriever
from aeg.storage import InMemoryTraceStore
from aeg.validation import ValidationSuite


class ExecutionRecorder:
    def __init__(
        self,
        store: InMemoryTraceStore = None,
        analyzer: Analyzer = None,
    ) -> None:
        self.store = store or InMemoryTraceStore()
        self.validation = ValidationSuite()
        self.analyzer = analyzer or Analyzer(self.validation)

    def start_run(
        self,
        task: str,
        agent_ids: Iterable[str],
        tags: Iterable[str] = (),
        metadata: dict = None,
    ) -> AgentRun:
        run = AgentRun(
            task=task,
            agent_ids=list(agent_ids),
            tags=list(tags),
            metadata=metadata or {},
        )
        return self.store.create_run(run)

    def record_event(
        self,
        run_id: str,
        agent_id: str,
        event_type: EventType,
        message: str,
        tool_name: str = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        metadata: dict = None,
    ) -> AgentEvent:
        event = AgentEvent(
            agent_id=agent_id,
            type=event_type,
            message=message,
            tool_name=tool_name,
            tokens=TokenUsage(prompt=prompt_tokens, completion=completion_tokens),
            metadata=metadata or {},
        )
        return self.store.append_event(run_id, event)

    def finish_run(self, run_id: str, status: RunStatus = RunStatus.SUCCEEDED) -> RunAnalysis:
        run = self.store.get_run(run_id)
        run.status = status
        run.ended_at = datetime.now(timezone.utc)
        return self.analyzer.analyze(run)

    def analyze(self, run_id: str) -> RunAnalysis:
        return self.analyzer.analyze(self.store.get_run(run_id))

    def retrieve_workflows(
        self, task: str, tags: Iterable[str] = (), limit: int = 5
    ) -> List[WorkflowMatch]:
        return WorkflowRetriever(self.store.list_runs()).retrieve(task=task, tags=tags, limit=limit)
