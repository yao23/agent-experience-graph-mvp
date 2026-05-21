from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class EventType(str, Enum):
    MESSAGE = "message"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    VALIDATION = "validation"
    RETRY = "retry"
    ROLLBACK = "rollback"
    FAILURE = "failure"
    CHECKPOINT = "checkpoint"
    HANDOFF = "handoff"
    OUTPUT = "output"


class RunStatus(str, Enum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


@dataclass
class TokenUsage:
    prompt: int = 0
    completion: int = 0

    @property
    def total(self) -> int:
        return self.prompt + self.completion


@dataclass
class AgentEvent:
    agent_id: str
    type: EventType
    message: str
    tool_name: Optional[str] = None
    tokens: TokenUsage = field(default_factory=TokenUsage)
    metadata: Dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=utc_now)


@dataclass
class AgentRun:
    task: str
    agent_ids: List[str]
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid4()))
    status: RunStatus = RunStatus.RUNNING
    started_at: datetime = field(default_factory=utc_now)
    ended_at: Optional[datetime] = None
    events: List[AgentEvent] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolUsageSummary:
    calls_by_tool: Dict[str, int]
    total_calls: int


@dataclass
class FailureSummary:
    failures: int
    retries: int
    rollbacks: int
    failure_messages: List[str]


@dataclass
class CostSummary:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost_usd: float


@dataclass
class ValidationResult:
    name: str
    passed: bool
    detail: str


@dataclass
class Recommendation:
    title: str
    rationale: str
    priority: int = 2


@dataclass
class RunAnalysis:
    run_id: str
    status: RunStatus
    cost: CostSummary
    tools: ToolUsageSummary
    failures: FailureSummary
    validation: List[ValidationResult]
    recommendations: List[Recommendation]


@dataclass
class WorkflowMatch:
    run_id: str
    task: str
    score: float
    reason: str
    recommended_tools: List[str]
    tags: List[str]


@dataclass
class CoordinationMessage:
    sender: str
    recipient: str
    intent: str
    task: str
    context: Dict[str, Any] = field(default_factory=dict)
    required_outputs: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=utc_now)
