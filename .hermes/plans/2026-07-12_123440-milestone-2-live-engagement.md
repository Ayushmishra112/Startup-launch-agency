# Milestone 2 — Live Engagement Lifecycle Implementation Plan

> **For Hermes:** Implement only this approved milestone using strict vertical TDD. Stop for approval before Milestone 3.

**Goal:** Replace fixture-only dashboard state with a real engagement lifecycle, replayable SSE events, and a deterministic fake agency runner from idea submission through completion.

**Architecture:** FastAPI remains the source of truth. An application service coordinates a repository, event broker, and fake runner through narrow ports. The Next.js client loads a snapshot, reduces typed SSE events into Zustand state, and reconnects safely without introducing LLM behavior.

**Tech Stack:** FastAPI, Pydantic, asyncio, SSE, pytest, Next.js, TypeScript, Zustand, Vitest, Tailwind CSS.

---

### Task 1: Domain contracts and in-memory repository

**Files:**
- Create: `backend/app/domain/{__init__,enums,engagement,events,ports}.py`
- Create: `backend/app/infrastructure/repositories/{__init__,memory}.py`
- Test: `backend/tests/domain/test_engagement_repository.py`

**Steps:** Write failing repository/domain tests; verify RED; add typed engagement, agent, report, and event models plus in-memory repository; verify GREEN.

### Task 2: Replayable event broker

**Files:**
- Create: `backend/app/infrastructure/events/{__init__,in_memory}.py`
- Test: `backend/tests/application/test_event_broker.py`

**Steps:** Test monotonic per-engagement IDs, replay after ID, and subscriber wake-up; implement asyncio condition-backed broker; run focused and full backend tests.

### Task 3: Deterministic engagement runner

**Files:**
- Create: `backend/app/application/{__init__,engagement_service}.py`
- Create: `backend/app/application/orchestration/{__init__,fake_runner}.py`
- Test: `backend/tests/application/test_fake_runner.py`

**Steps:** Test status transitions, meaningful messages, report updates, and completion; implement deterministic fixture runner using the production event contract; keep delay injectable.

### Task 4: Engagement and SSE API

**Files:**
- Create: `backend/app/api/dependencies.py`
- Create: `backend/app/api/v1/endpoints/{engagements,events}.py`
- Modify: `backend/app/api/v1/router.py`
- Modify: `backend/app/core/config.py`
- Test: `backend/tests/api/test_engagements.py`

**Steps:** Test create/validation/snapshot/not-found and SSE formatting/replay boundary; expose `POST /engagements`, `GET /engagements/{id}`, and `GET /engagements/{id}/events`; preserve existing routes.

### Task 5: Frontend event contracts and reducer

**Files:**
- Create: `frontend/features/engagement/{types,event-reducer,store,api,event-stream}.ts`
- Create: `frontend/features/engagement/event-reducer.test.ts`
- Modify: `frontend/package.json`

**Steps:** Add Zustand and Vitest; test event reduction before implementation; implement snapshot hydration, monotonic event handling, agent/message/report updates, connection state, and reconnect snapshot recovery.

### Task 6: Idea intake and live dashboard wiring

**Files:**
- Create: `frontend/components/engagement/brief-intake.tsx`
- Create: `frontend/components/engagement/live-dashboard.tsx`
- Create: `frontend/app/engagements/[engagementId]/page.tsx`
- Modify: `frontend/app/page.tsx`
- Modify existing dashboard panel components only where server state requires it.

**Steps:** Add idea submission; navigate to engagement route; hydrate dashboard; attach SSE; render connection/error states; retain approved Milestone 1 composition.

### Task 7: Verification and documentation

**Files:**
- Modify: `README.md`

**Commands:**
- `backend/.venv/bin/python -m pytest -q`
- `frontend/npm test -- --run`
- `frontend/npm run typecheck`
- `frontend/npm run build`
- Live FastAPI + Next.js browser walkthrough at desktop and 390px.

**Acceptance:** An idea creates an engagement, real SSE events visibly advance agents and report sections, a refresh reconstructs state, the fake runner completes deterministically, existing agent routes still pass, and no Milestone 3 LLM code is introduced.

**Risks:** In-memory state is intentionally single-process and non-durable; SQLite is Milestone 6. SSE replay is memory-bounded for the demo. Background execution must not be coupled to request-scoped objects.
