from __future__ import annotations

import re
from typing import Iterable, List, Set

from aeg.models import AgentRun, EventType, RunStatus, WorkflowMatch


def _terms(value: str) -> Set[str]:
    return {term for term in re.split(r"[^a-z0-9]+", value.lower()) if term}


class WorkflowRetriever:
    def __init__(self, runs: Iterable[AgentRun]) -> None:
        self.runs = runs

    def retrieve(
        self, task: str, tags: Iterable[str] = (), limit: int = 5
    ) -> List[WorkflowMatch]:
        query_terms = _terms(task) | {tag.lower() for tag in tags}
        matches: List[WorkflowMatch] = []
        for run in self.runs:
            if run.status != RunStatus.SUCCEEDED:
                continue
            run_terms = _terms(run.task) | {tag.lower() for tag in run.tags}
            if not query_terms or not run_terms:
                continue
            overlap = query_terms & run_terms
            union = query_terms | run_terms
            score = len(overlap) / len(union)
            if score == 0:
                continue
            tools = sorted(
                {
                    event.tool_name
                    for event in run.events
                    if event.type == EventType.TOOL_CALL and event.tool_name
                }
            )
            matches.append(
                WorkflowMatch(
                    run_id=run.id,
                    task=run.task,
                    score=round(score, 4),
                    reason=f"matched terms: {', '.join(sorted(overlap))}",
                    recommended_tools=tools,
                    tags=run.tags,
                )
            )
        return sorted(matches, key=lambda item: item.score, reverse=True)[:limit]
