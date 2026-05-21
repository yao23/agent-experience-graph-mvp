# Agent Experience Graph (AEG)

Agent Experience Graph is a production-minded MVP for recording AI agent runs, analyzing execution quality, and retrieving reusable workflows instead of regenerating every solution from scratch.

The first milestone is an **Agent Execution Recorder + Analyzer**:

```text
Agent Run -> Trace -> Cost -> Failure -> Validation -> Tool Usage -> Retry -> Rollback -> Recommendation
```

## What Works In This MVP

- Multi-agent run recording with structured events
- Token and estimated cost tracking
- Tool usage, retry, rollback, and failure analysis
- Validation rules for required phases, error rate, cost, and output checks
- Workflow retrieval from past successful runs using tags, tasks, tools, and outcomes
- Structured coordination protocol for parent/child agent handoffs
- FastAPI app for ingestion and querying
- Dependency-light in-memory core that is easy to replace with Neo4j, pgvector, Qdrant, or OpenTelemetry exporters

## Quick Start

Install the package dependencies:

```bash
python3 -m pip install -e ".[dev]"
```

Run the example:

```bash
python3 examples/basic_run.py
```

Start the API:

```bash
uvicorn aeg.api:app --reload
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## API Shape

- `POST /runs` creates an agent run
- `POST /runs/{run_id}/events` appends trace events
- `POST /runs/{run_id}/finish` finalizes a run and returns analysis
- `GET /runs/{run_id}` fetches the trace
- `GET /runs/{run_id}/analysis` recomputes analysis
- `POST /workflows/retrieve` returns reusable prior workflows

## Architecture

```text
src/aeg/
  models.py       Dataclasses for runs, events, validation, recommendations
  recorder.py     High-level run lifecycle service
  analyzer.py     Cost, failures, retries, rollbacks, tool usage, recommendations
  retrieval.py    Workflow memory and similarity search
  validation.py   Trace quality gates
  coordinator.py  Structured multi-agent coordination protocol
  storage.py      In-memory storage port
  api.py          FastAPI transport
```

## Extension Points

The core services depend on small storage and retrieval boundaries. For production usage, replace:

- `InMemoryTraceStore` with Neo4j-backed trace persistence
- `WorkflowRetriever` scoring with embeddings from Qdrant or pgvector
- `Analyzer` cost tables with provider-specific OpenAI/Anthropic accounting
- `ValidationSuite` with project-specific CI, eval, and rollback checks
- API event creation with OpenTelemetry span ingestion

## PMF Metrics To Track

- Retrieval hit rate vs. regeneration
- Token savings per repeated workflow
- Retry reduction after recommendation adoption
- Workflow reuse by task family
- Power users by repeated successful retrievals
