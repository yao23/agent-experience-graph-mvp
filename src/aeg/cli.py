from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from aeg.models import EventType
from aeg.recorder import ExecutionRecorder


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a tiny Agent Experience Graph demo.")
    parser.add_argument("task", nargs="?", default="Refactor flaky agent workflow")
    args = parser.parse_args()

    recorder = ExecutionRecorder()
    run = recorder.start_run(args.task, agent_ids=["planner", "executor"], tags=["demo", "refactor"])
    recorder.record_event(run.id, "planner", EventType.MESSAGE, "Plan created", prompt_tokens=120, completion_tokens=60)
    recorder.record_event(run.id, "executor", EventType.TOOL_CALL, "Inspect files", tool_name="rg", prompt_tokens=40)
    recorder.record_event(run.id, "executor", EventType.RETRY, "Retried after stale context", prompt_tokens=80, completion_tokens=30)
    recorder.record_event(run.id, "executor", EventType.OUTPUT, "Patch completed", completion_tokens=200)
    analysis = recorder.finish_run(run.id)
    print(json.dumps(asdict(analysis), default=str, indent=2))
