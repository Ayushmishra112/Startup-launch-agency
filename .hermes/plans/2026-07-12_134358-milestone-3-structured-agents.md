# Milestone 3 — Structured CEO and Business Analyst Vertical Slice

> **For Hermes:** Implement only this approved milestone with strict TDD. Stop for approval before specialist expansion.

**Goal:** Replace the first two deterministic stages with independent, schema-constrained CEO and Business Analyst agents while preserving the proven Milestone 2 control plane.

**Architecture:** A provider-neutral `StructuredLLM` port accepts a system prompt, explicitly shaped context, and a Pydantic output model. The deterministic orchestrator invokes CEO and Business Analyst agents; agents never schedule infrastructure. Fake mode is the default and remains fully testable. An OpenAI-compatible adapter is opt-in through environment configuration.

**Tech Stack:** FastAPI, Pydantic v2, httpx, asyncio, pytest, OpenAI-compatible chat-completions JSON schema.

---

### Task 1: Structured generation port and retrying service

**Files:**
- Create: `backend/app/llm/{__init__,ports,service,errors}.py`
- Test: `backend/tests/llm/test_structured_generation.py`

Test and implement typed generation, Pydantic validation, one schema retry, and terminal provider errors.

### Task 2: Fake and OpenAI-compatible adapters

**Files:**
- Create: `backend/app/infrastructure/llm/{__init__,fake,openai_compatible}.py`
- Modify: `backend/pyproject.toml`
- Test: `backend/tests/llm/test_openai_compatible.py`

Test request shape, JSON-schema response format, HTTP/provider failures, response extraction, and deterministic fake outputs without network calls.

### Task 3: Independent CEO package

**Files:**
- Create: `backend/app/agents/ceo/{__init__,prompt,schemas,agent}.py`
- Test: `backend/tests/agents/test_ceo_agent.py`

CEO input is startup idea plus user constraints only. Output is normalized project brief and bounded assignments. Prompt explicitly forbids specialist analysis.

### Task 4: Independent Business Analyst package

**Files:**
- Replace scaffold module with package: `backend/app/agents/business_analyst/{__init__,prompt,schemas,agent}.py`
- Update compatibility endpoint import.
- Test: `backend/tests/agents/test_business_analyst_agent.py`

Business Analyst input contains only CEO-approved brief fields. Output covers problem, customer, value proposition, assumptions, goals, confidence, and open questions.

### Task 5: Context allow-list builder

**Files:**
- Create: `backend/app/application/orchestration/context_builder.py`
- Test: `backend/tests/application/test_context_builder.py`

Prove that the Business Analyst receives required project-brief fields and cannot receive unrelated transcript, report, provider, or infrastructure data.

### Task 6: Hybrid engagement runner

**Files:**
- Create: `backend/app/application/orchestration/agent_runner.py`
- Refactor shared event projection helpers out of the deterministic runner where justified.
- Modify: `backend/app/api/dependencies.py`, `backend/app/core/config.py`
- Test: `backend/tests/application/test_agent_runner.py`

Run real CEO and Business Analyst agents, project their typed artifacts into messages/report state, then continue remaining specialists through deterministic Milestone 2 steps. Keep failure behavior unchanged.

### Task 7: Configuration, documentation, and verification

**Files:**
- Modify: `backend/.env.example`, `README.md`

Modes:
- `fake` default: no credential, deterministic structured agent output.
- `openai-compatible`: base URL, API key, model, timeout.

Verification:
- Full backend and frontend suites.
- Fake-mode browser engagement.
- Request-shape adapter tests.
- Optional live smoke test only when credentials are already configured.
- Independent code review and ad-hoc production build.

**Non-goals:** No Market, Competitor, PM, Architect, GTM, or Reviewer LLM implementation; no tool calling; no web research; no free-form CEO routing; no provider-specific SDK lock-in.
