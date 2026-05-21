from __future__ import annotations

from collections import Counter
from typing import List

from aeg.models import (
    AgentRun,
    CostSummary,
    EventType,
    FailureSummary,
    Recommendation,
    RunAnalysis,
    ToolUsageSummary,
)
from aeg.validation import ValidationSuite


class Analyzer:
    def __init__(
        self,
        validation: ValidationSuite,
        input_cost_per_1k: float = 0.005,
        output_cost_per_1k: float = 0.015,
    ) -> None:
        self.validation = validation
        self.input_cost_per_1k = input_cost_per_1k
        self.output_cost_per_1k = output_cost_per_1k

    def analyze(self, run: AgentRun) -> RunAnalysis:
        prompt_tokens = sum(event.tokens.prompt for event in run.events)
        completion_tokens = sum(event.tokens.completion for event in run.events)
        tool_counts = Counter(
            event.tool_name for event in run.events if event.type == EventType.TOOL_CALL and event.tool_name
        )
        failure_messages = [
            event.message for event in run.events if event.type in (EventType.FAILURE, EventType.ROLLBACK)
        ]
        failures = FailureSummary(
            failures=sum(1 for event in run.events if event.type == EventType.FAILURE),
            retries=sum(1 for event in run.events if event.type == EventType.RETRY),
            rollbacks=sum(1 for event in run.events if event.type == EventType.ROLLBACK),
            failure_messages=failure_messages,
        )
        cost = CostSummary(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
            estimated_cost_usd=round(
                (prompt_tokens / 1000 * self.input_cost_per_1k)
                + (completion_tokens / 1000 * self.output_cost_per_1k),
                6,
            ),
        )
        tools = ToolUsageSummary(calls_by_tool=dict(tool_counts), total_calls=sum(tool_counts.values()))
        validation = self.validation.validate(run)
        return RunAnalysis(
            run_id=run.id,
            status=run.status,
            cost=cost,
            tools=tools,
            failures=failures,
            validation=validation,
            recommendations=self._recommend(run, failures, tools),
        )

    def _recommend(
        self, run: AgentRun, failures: FailureSummary, tools: ToolUsageSummary
    ) -> List[Recommendation]:
        recommendations: List[Recommendation] = []
        if failures.retries:
            recommendations.append(
                Recommendation(
                    title="Promote the successful retry path",
                    rationale="The run recovered after retries; persist the recovered step sequence as a reusable workflow.",
                    priority=1,
                )
            )
        if failures.rollbacks:
            recommendations.append(
                Recommendation(
                    title="Add a pre-flight validation gate",
                    rationale="Rollback occurred; validate assumptions before mutating external state.",
                    priority=1,
                )
            )
        if tools.total_calls > 8:
            recommendations.append(
                Recommendation(
                    title="Compress tool chain",
                    rationale="High tool-call count suggests a reusable macro workflow or stronger retrieval query could save tokens.",
                    priority=2,
                )
            )
        if not run.tags:
            recommendations.append(
                Recommendation(
                    title="Tag the workflow",
                    rationale="Tags improve retrieval quality for future agents solving similar tasks.",
                    priority=3,
                )
            )
        return recommendations
