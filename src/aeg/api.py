from __future__ import annotations

from dataclasses import asdict, is_dataclass
from datetime import datetime
from enum import Enum
from typing import Any

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel, Field
except ImportError as exc:  # pragma: no cover - exercised only without API deps
    raise RuntimeError(
        "FastAPI dependencies are not installed. Run: python3 -m pip install -e ."
    ) from exc

from aeg.models import EventType, RunStatus
from aeg.recorder import ExecutionRecorder


def encode(value: Any) -> Any:
    if is_dataclass(value):
        return {key: encode(item) for key, item in asdict(value).items()}
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [encode(item) for item in value]
    if isinstance(value, dict):
        return {key: encode(item) for key, item in value.items()}
    return value


class CreateRunRequest(BaseModel):
    task: str
    agent_ids: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EventRequest(BaseModel):
    agent_id: str
    type: EventType
    message: str
    tool_name: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class FinishRunRequest(BaseModel):
    status: RunStatus = RunStatus.SUCCEEDED


class RetrieveRequest(BaseModel):
    task: str
    tags: list[str] = Field(default_factory=list)
    limit: int = 5


recorder = ExecutionRecorder()
app = FastAPI(title="Agent Experience Graph", version="0.1.0")


@app.post("/runs")
def create_run(payload: CreateRunRequest) -> dict[str, Any]:
    agent_ids = payload.agent_ids or ["default"]
    return encode(
        recorder.start_run(
            task=payload.task,
            agent_ids=agent_ids,
            tags=payload.tags,
            metadata=payload.metadata,
        )
    )


@app.post("/runs/{run_id}/events")
def append_event(run_id: str, payload: EventRequest) -> dict[str, Any]:
    try:
        return encode(
            recorder.record_event(
                run_id=run_id,
                agent_id=payload.agent_id,
                event_type=payload.type,
                message=payload.message,
                tool_name=payload.tool_name,
                prompt_tokens=payload.prompt_tokens,
                completion_tokens=payload.completion_tokens,
                metadata=payload.metadata,
            )
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/runs/{run_id}/finish")
def finish_run(run_id: str, payload: FinishRunRequest) -> dict[str, Any]:
    try:
        return encode(recorder.finish_run(run_id, payload.status))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/runs/{run_id}")
def get_run(run_id: str) -> dict[str, Any]:
    try:
        return encode(recorder.store.get_run(run_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/runs/{run_id}/analysis")
def analyze_run(run_id: str) -> dict[str, Any]:
    try:
        return encode(recorder.analyze(run_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/workflows/retrieve")
def retrieve_workflows(payload: RetrieveRequest) -> dict[str, Any]:
    matches = recorder.retrieve_workflows(payload.task, payload.tags, payload.limit)
    return {"matches": encode(matches)}
