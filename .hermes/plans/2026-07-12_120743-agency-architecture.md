# AI Startup Launch Agency Architecture Plan

> **For Hermes:** Implement only one approved milestone at a time. Stop for user review after every milestone.

**Goal:** Build a believable digital startup consultancy where independent specialist agents collaborate through typed artifacts, challenges, revisions, and a CEO coordinator while a live dashboard makes the engagement legible to judges.

**Architecture:** Use a typed event-driven engagement engine rather than a hard-coded chain. A deterministic application orchestrator owns execution, retries, and state; the CEO LLM decides assignments and synthesis within bounded schemas but never controls infrastructure or writes specialist analysis. Agent contexts are assembled per task from selected artifacts, not from a global transcript.

**Tech Stack:** Next.js App Router, TypeScript, Tailwind CSS, Zustand, FastAPI, Python, Pydantic, asyncio, Server-Sent Events, provider-neutral structured LLM adapter.

---

## 1. Architectural decisions

1. Separate the CEO agent from the orchestration engine. The CEO is an AI decision-maker; the engine is reliable control-plane code.
2. Model the workflow as a dependency graph, not a fixed sequence. Default graph: CEO brief → Business Analyst → Market Research and Competitor Analysis in parallel → Product Manager → Technical Architect and GTM in parallel → Reviewer → bounded revisions → CEO recommendation.
3. Make discussion messages projections of real work events. Do not spend extra LLM calls fabricating a fake chat transcript.
4. Use typed, versioned artifacts. Every output records its author, source artifact IDs, revision, confidence, assumptions, and timestamp.
5. Use SSE for the demo. Traffic is server-to-client, browser support is native, reconnect behavior is simple, and WebSockets add no current product value.
6. Keep infrastructure replaceable through three narrow ports only: structured LLM, engagement repository, and event broker. Avoid an enterprise abstraction hierarchy.
7. Bound revision loops to one pass for the hackathon. This makes disagreements visible while controlling latency, cost, and runaway behavior.
8. The server is the source of truth. The frontend maintains a live projection reduced from snapshots plus SSE events.

## 2. Proposed folder structure

```text
backend/app/
├── main.py
├── api/
│   ├── dependencies.py
│   └── v1/
│       ├── router.py
│       └── endpoints/
│           ├── engagements.py
│           ├── events.py
│           ├── reports.py
│           └── agents.py
├── domain/
│   ├── enums.py
│   ├── engagement.py
│   ├── tasks.py
│   ├── artifacts.py
│   ├── events.py
│   └── ports.py
├── application/
│   ├── engagement_service.py
│   ├── event_service.py
│   └── orchestration/
│       ├── engine.py
│       ├── graph.py
│       ├── context_builder.py
│       └── revision_policy.py
├── agents/
│   ├── base.py
│   ├── ceo/{agent.py,prompt.py,schemas.py}
│   ├── business_analyst/{agent.py,prompt.py,schemas.py}
│   ├── market_research/{agent.py,prompt.py,schemas.py}
│   ├── competitor_analysis/{agent.py,prompt.py,schemas.py}
│   ├── product_manager/{agent.py,prompt.py,schemas.py}
│   ├── technical_architect/{agent.py,prompt.py,schemas.py}
│   ├── go_to_market/{agent.py,prompt.py,schemas.py}
│   └── reviewer/{agent.py,prompt.py,schemas.py}
├── infrastructure/
│   ├── llm/{structured_llm.py,fake_llm.py}
│   ├── repositories/{memory.py,sqlite.py}
│   └── events/in_memory.py
└── core/{config.py,logging.py}

frontend/
├── app/
│   ├── page.tsx
│   └── engagements/[engagementId]/page.tsx
├── components/
│   ├── agency/agency-roster.tsx
│   ├── agency/agent-card.tsx
│   ├── discussion/discussion-feed.tsx
│   ├── discussion/discussion-event.tsx
│   ├── report/live-report.tsx
│   ├── report/report-section.tsx
│   └── engagement/engagement-header.tsx
├── features/engagement/
│   ├── api.ts
│   ├── event-stream.ts
│   ├── event-reducer.ts
│   ├── store.ts
│   └── types.ts
├── lib/{env.ts,format.ts}
└── styles/globals.css
```

Tests mirror these boundaries under `backend/tests/{domain,application,api,agents}` and `frontend` focuses on reducer and critical component behavior.

## 3. Agent contracts and responsibilities

Every agent package owns an immutable system prompt, its own input schema, its own output schema, and an adapter implementing `AgentRunner`. Shared envelope fields are allowed; specialist content is not shared through one universal schema.

- CEO intake output: normalized project brief, objective, constraints, task assignments, dependency hints. No specialist conclusions.
- Business Analyst output: problem, customer, value proposition, assumptions, goals.
- Market Research output: trends, TAM/SAM/SOM with methodology, segments, pain points, opportunities, risks.
- Competitor output: comparison matrix, SWOT, market gap, differentiation strategy.
- Product Manager output: MVP scope, user stories, priorities, roadmap, success metrics.
- Technical Architect output: architecture, model recommendations, data/database, APIs, infrastructure, deployment, technical risks.
- GTM output: ICP, pricing hypotheses, channels, launch plan, growth loops, experiments.
- Reviewer output: omissions, contradictions, weak claims, targeted revision requests, confidence score, executive summary.
- CEO final output: recommendation, key decisions, unresolved risks, next 30-day plan, artifact references. It synthesizes; it does not create missing analysis.

All outputs include `confidence`, `assumptions`, `open_questions`, and `source_artifact_ids`. Research claims additionally include lightweight evidence/citation fields.

## 4. API surface

Primary product endpoints:

- `POST /api/v1/engagements` — validate idea, create engagement, return `202` with ID and initial state.
- `GET /api/v1/engagements/{id}` — canonical resumable snapshot.
- `GET /api/v1/engagements/{id}/events` — SSE stream with event IDs and heartbeat.
- `POST /api/v1/engagements/{id}/actions/start` — explicitly start if creation does not auto-start.
- `POST /api/v1/engagements/{id}/actions/cancel` — cancel future work.
- `POST /api/v1/engagements/{id}/actions/retry` — retry one failed task.
- `GET /api/v1/engagements/{id}/report` — assembled current/final report.

Developer endpoints:

- `POST /api/v1/agents/{agent_key}/run` — independently exercise an agent with its typed context.
- Existing individual agent routes may become thin compatibility aliases during migration, then be removed before release.

## 5. Core data models

- `Engagement`: ID, idea, status, timestamps, current phase, task IDs, artifact IDs, final report ID.
- `ProjectBrief`: normalized idea, objective, constraints, geography, audience, success definition.
- `AgentTask`: ID, agent key, instruction, status, dependency artifact IDs, attempts, start/end times.
- `AgentState`: waiting/working/completed/error, current task, progress label, confidence, latest artifact ID.
- `AgentArtifact[T]`: ID, author, artifact type, version, typed payload, confidence, assumptions, sources, parent IDs.
- `DiscussionMessage`: speaker, audience, message kind, text, related task/artifact, timestamp.
- `AgencyEvent`: monotonic event ID, engagement ID, event type, timestamp, typed payload.
- `RevisionRequest`: reviewer finding, target agent, required correction, affected artifact IDs, severity.
- `FinalReport`: section references, CEO recommendation, confidence, unresolved risks, completion status.

## 6. Execution flow

1. User submits an idea; API creates an engagement and emits `engagement.created`.
2. CEO receives only the idea and optional constraints, produces a typed project brief and assignments.
3. Business Analyst receives the project brief and emits a business artifact.
4. Market Research and Competitor Analysis run concurrently with deliberately selected business fields.
5. Product Manager receives the business artifact plus selected market and competitor findings.
6. Technical Architect and GTM run concurrently from the approved MVP and their required upstream slices.
7. Reviewer receives all final specialist artifacts, not internal prompts or the entire event feed.
8. Reviewer emits findings and targeted revision requests.
9. The engine allows at most one revision per targeted agent, then re-runs review once if needed.
10. CEO receives artifact summaries plus review output and produces the final recommendation.
11. Report assembler projects typed artifacts into the live report; it does not ask another LLM to rewrite everything.

## 7. Context minimization

`ContextBuilder` uses an explicit allow-list per agent. It passes artifact fields and IDs, never a global transcript. Examples:

- Market Research: project brief + BA problem/customer/assumptions.
- Product Manager: BA goals/value proposition + market segments/pain points + competitor gaps.
- Architect: MVP, non-functional constraints, scale assumptions; no marketing prose.
- GTM: ICP candidates, value proposition, segments, differentiation, MVP capabilities; no infrastructure detail.
- Reviewer: all final typed artifacts and provenance.

This lowers token cost, reduces role contamination, and makes agent behavior testable.

## 8. Streaming and discussion strategy

Use `text/event-stream` with events such as:

- `engagement.created`
- `ceo.assignment_created`
- `agent.status_changed`
- `agent.message_created`
- `artifact.created`
- `review.challenge_created`
- `revision.requested`
- `report.section_updated`
- `engagement.completed`
- `engagement.failed`

Each event has an ID so `Last-Event-ID` can support replay. The initial implementation uses an asyncio queue broker; the interface permits Redis Streams later. A heartbeat every 15–20 seconds prevents proxy timeouts.

The live discussion is derived from meaningful lifecycle and artifact-summary events. Agents do not generate theatrical messages disconnected from actual work.

## 9. Frontend state management

Use a small Zustand engagement store with a pure event reducer:

- `snapshot`: canonical server state.
- `agentsById`: roster statuses and confidence.
- `messages`: ordered discussion feed.
- `reportSections`: artifact-backed live sections.
- `connection`: connecting/live/reconnecting/offline.
- `selectedAgent` and UI-only panel state.

Load a snapshot first, then attach EventSource and reduce incoming events. On reconnect or sequence gap, reload the snapshot. Avoid Redux and TanStack Query until caching needs justify them.

## 10. UI direction

- Left: fixed agency roster with CEO visually distinct, status pulse, current assignment, confidence, and error/retry affordance.
- Center: dominant live engagement timeline with directed assignments, findings, challenges, revisions, and subtle timestamps. It is an operations feed, not chat bubbles.
- Right: sticky report canvas with section completion, recently updated highlight, confidence, and export affordance.
- Header: project title, engagement phase, elapsed time, connection indicator, cancel control.
- Mobile: roster becomes horizontal strip; report becomes a tab/drawer; feed remains primary.
- Motion: restrained status transitions and report-update highlights; never fake progress percentages.

## 11. Reliability and guardrails

- Validate every model response against Pydantic and retry structured generation once.
- Per-agent timeout and cancellation propagation.
- Idempotent task IDs and artifact versions.
- One bounded revision cycle in demo mode.
- Fake deterministic LLM adapter for repeatable UI/demo tests.
- Persist engagement snapshots to SQLite before public demo; in-memory event fan-out remains acceptable for one process.
- Log correlation by engagement, task, and artifact IDs; never log secrets or full private prompts.

## 12. Milestones and approval gates

### Milestone 1 — Dashboard experience shell

Build the Tailwind dashboard with realistic static fixture state: agency roster, operational discussion feed, live report, responsive behavior, and accessibility. No backend behavior changes. User reviews the visual direction before it becomes expensive to change.

Verification: typecheck, production build, browser inspection at desktop and mobile widths, keyboard/focus review.

### Milestone 2 — Engagement lifecycle and real SSE

Add typed domain/event models, create/snapshot/events endpoints, in-memory repository/broker, and connect the dashboard to real event streaming using a deterministic fake engagement runner.

Verification: API contract tests, reconnect/event-order tests, end-to-end submit-to-complete demo with fake data.

### Milestone 3 — LLM runtime plus CEO and Business Analyst

Add provider-neutral structured generation, DI, independent CEO and BA packages, prompt contracts, context builder, and one real vertical AI slice.

Verification: schema validation, context allow-list tests, fake-provider tests, one opt-in live provider smoke test.

### Milestone 4 — Specialist dependency graph

Implement Market, Competitor, PM, Architect, and GTM agents with typed artifacts and bounded parallel execution.

Verification: graph dependency tests, parallel scheduling test, failure isolation, per-agent contract tests.

### Milestone 5 — Reviewer, disagreement, and revision loop

Implement contradiction findings, targeted revision requests, one bounded revision pass, final review, and CEO synthesis.

Verification: contradiction fixture, revision routing, loop bound, final report provenance.

### Milestone 6 — Demo hardening

Add SQLite persistence, retry/cancel controls, polished loading/error states, export, observability, deterministic demo scenario, and deployment configuration.

Verification: restart recovery, complete timed rehearsal, mobile pass, accessibility pass, production builds, API test suite.

## 13. Risks and tradeoffs

- Real multi-agent execution can be slow. Parallelize independent branches, stream useful events immediately, and keep demo prompts concise.
- Agent conversation can become theater. Ground every visible statement in a task, artifact, or review finding.
- CEO autonomy can become unreliable. Keep execution deterministic and let the CEO choose only within typed bounded decisions.
- Research accuracy is the weakest demo claim without tools. Label estimates, require methodology/evidence fields, and avoid presenting unsupported TAM as fact.
- Over-abstraction will kill hackathon velocity. Build only the three external ports and the domain graph needed now.

## 14. Approval requested

Approve or revise this architecture before Milestone 1. No implementation begins until approval. After each milestone, stop for explicit approval before proceeding to the next.
