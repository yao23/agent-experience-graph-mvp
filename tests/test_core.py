import unittest

from aeg.coordinator import CoordinationProtocol
from aeg.models import EventType, RunStatus
from aeg.recorder import ExecutionRecorder


class ExecutionRecorderTests(unittest.TestCase):
    def test_analyzes_tokens_failures_tools_and_recommendations(self):
        recorder = ExecutionRecorder()
        run = recorder.start_run("Fix flaky tests", ["planner"], tags=["tests"])

        recorder.record_event(run.id, "planner", EventType.TOOL_CALL, "Search", tool_name="rg", prompt_tokens=100)
        recorder.record_event(run.id, "planner", EventType.FAILURE, "Bad assumption", completion_tokens=20)
        recorder.record_event(run.id, "planner", EventType.RETRY, "Try narrower search", prompt_tokens=50)
        recorder.record_event(run.id, "planner", EventType.OUTPUT, "Fixed", completion_tokens=80)

        analysis = recorder.finish_run(run.id, RunStatus.SUCCEEDED)

        self.assertEqual(analysis.cost.total_tokens, 250)
        self.assertEqual(analysis.tools.calls_by_tool["rg"], 1)
        self.assertEqual(analysis.failures.failures, 1)
        self.assertTrue(any(item.name == "required_events" and item.passed for item in analysis.validation))
        self.assertTrue(any(item.title == "Promote the successful retry path" for item in analysis.recommendations))

    def test_retrieves_successful_matching_workflows(self):
        recorder = ExecutionRecorder()
        run = recorder.start_run("Generate migration plan for agent workflow", ["agent"], tags=["migration"])
        recorder.record_event(run.id, "agent", EventType.TOOL_CALL, "Inspect graph", tool_name="neo4j")
        recorder.record_event(run.id, "agent", EventType.OUTPUT, "Done")
        recorder.finish_run(run.id, RunStatus.SUCCEEDED)

        failed = recorder.start_run("Generate migration plan for billing", ["agent"], tags=["migration"])
        recorder.record_event(failed.id, "agent", EventType.OUTPUT, "Nope")
        recorder.finish_run(failed.id, RunStatus.FAILED)

        matches = recorder.retrieve_workflows("agent workflow migration", tags=["migration"])

        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].run_id, run.id)
        self.assertEqual(matches[0].recommended_tools, ["neo4j"])

    def test_coordination_handoff(self):
        protocol = CoordinationProtocol()
        protocol.handoff(
            sender="planner",
            recipient="coder",
            task="Implement trace recorder",
            required_outputs=["patch", "tests"],
        )

        inbox = protocol.inbox("coder")

        self.assertEqual(len(inbox), 1)
        self.assertEqual(inbox[0].sender, "planner")
        self.assertEqual(inbox[0].required_outputs, ["patch", "tests"])


if __name__ == "__main__":
    unittest.main()
