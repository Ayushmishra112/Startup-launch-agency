# Milestone 6 — Demo Hardening

> **For Hermes:** Prioritize demo reliability and visible controls. Use strict TDD for behavior changes.

**Goal:** Make engagements recoverable, controllable, exportable, observable, and deployable for the public hackathon demo.

**Architecture:** SQLite persists canonical snapshots while SSE fan-out remains in-memory. A task registry owns detached engagement runs and cancellation. Retry resets a failed/cancelled engagement while preserving ID and monotonic event cursor. Report export is deterministic projection, not another LLM call.

## Tasks

1. TDD SQLite repository parity and restart recovery.
2. Add repository listing and broker cursor seeding for monotonic post-restart events.
3. Replace FastAPI `BackgroundTasks` execution with an owned task registry.
4. TDD cancel and retry state transitions, idempotency, and API contracts.
5. Add `cancelled` terminal status/event to backend and frontend reducers.
6. TDD deterministic Markdown report assembly and download endpoint.
7. Add dashboard cancel, retry, and export controls with accessible states.
8. Add request IDs and structured engagement lifecycle logging without prompts/secrets.
9. Add backend/frontend Dockerfiles, compose configuration, and health checks.
10. Run restart recovery, timed fake-mode rehearsal, desktop/mobile visual pass, keyboard/accessibility check, security scans, tests, audit, typecheck, and production builds.

## Tradeoffs

- Persist snapshots, not the full event history. Snapshot hydration guarantees restart recovery; broker cursors are seeded from persisted `last_event_id`.
- Retry reruns the complete deterministic graph rather than one arbitrary internal task. This is safer and clearer for the demo.
- Export Markdown rather than PDF to avoid a fragile rendering dependency under time pressure.
