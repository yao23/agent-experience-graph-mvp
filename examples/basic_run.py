from aeg.models import EventType
from aeg.recorder import ExecutionRecorder


def main() -> None:
    recorder = ExecutionRecorder()
    run = recorder.start_run(
        task="Implement reusable retrieval for flaky code-editing workflows",
        agent_ids=["planner", "coder", "reviewer"],
        tags=["code-editing", "retrieval", "flaky-tests"],
    )

    recorder.record_event(run.id, "planner", EventType.MESSAGE, "Split work into plan, patch, verify")
    recorder.record_event(run.id, "coder", EventType.TOOL_CALL, "Search for failing tests", tool_name="rg", prompt_tokens=64)
    recorder.record_event(run.id, "coder", EventType.TOOL_CALL, "Run focused tests", tool_name="pytest", prompt_tokens=80)
    recorder.record_event(run.id, "coder", EventType.FAILURE, "Focused test exposed missing fixture", completion_tokens=30)
    recorder.record_event(run.id, "coder", EventType.RETRY, "Created fixture and reran focused tests", prompt_tokens=120)
    recorder.record_event(run.id, "reviewer", EventType.VALIDATION, "Verified retry path is stable", completion_tokens=48)
    recorder.record_event(run.id, "reviewer", EventType.OUTPUT, "Workflow can be reused for similar flaky tests", completion_tokens=80)

    analysis = recorder.finish_run(run.id)
    print("analysis:", analysis)

    matches = recorder.retrieve_workflows(
        "Reuse code editing workflow for flaky tests",
        tags=["flaky-tests"],
    )
    print("retrieval:", matches)


if __name__ == "__main__":
    main()
