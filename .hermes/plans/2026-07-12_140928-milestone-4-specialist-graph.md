# Milestone 4 — Specialist Dependency Graph

> **For Hermes:** Implement this milestone with strict TDD, then gate with focused verification and independent review before Milestone 5.

**Goal:** Replace deterministic Market, Competitor, Product, Architect, and GTM stages with independent schema-constrained agents executed through a deterministic dependency graph.

**Architecture:** The orchestrator owns dependencies, concurrency, state, and failure behavior. Each specialist owns an immutable prompt, allow-listed input schema, output schema, and agent adapter. Market + Competitor and Architect + GTM run through `asyncio.gather`; Product waits for both first-branch artifacts.

**Tech Stack:** FastAPI, Pydantic v2, asyncio, provider-neutral `StructuredGenerator`, pytest.

## Tasks

1. TDD Market Research prompt, context, output, agent, and fake response.
2. TDD Competitor Analysis prompt, context, output, agent, and fake response.
3. TDD Product Manager prompt, context, output, agent, and fake response.
4. TDD Technical Architect prompt, context, output, agent, and fake response.
5. TDD GTM prompt, context, output, agent, and fake response.
6. Extend `AgentContextBuilder` with explicit per-specialist allow-lists and tests.
7. Add deterministic graph stages with bounded `asyncio.gather` branches.
8. Persist typed artifacts with source provenance and project them into existing discussion/report events.
9. Preserve all seven compatibility endpoints.
10. Verify dependency order, actual overlap, failure-to-terminal-state behavior, contracts, frontend compatibility, and production build.

## Non-goals

- Reviewer and revisions (Milestone 5)
- CEO final synthesis (Milestone 5)
- Web browsing or external evidence retrieval
- SQLite, export, deployment, cancel/retry controls (Milestone 6)
