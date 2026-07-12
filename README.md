<<<<<<< HEAD
# Startup Launch Agency

Turning ambitious startup ideas into launch-ready brands, products, and growth engines.

Startup Launch Agency partners with founders from early validation through go-to-market. We bring strategy, design, technology, and growth together in one focused team—helping startups move from concept to market with clarity and momentum.

## What We Do

- **Startup strategy** — market research, positioning, validation, and launch planning
- **Brand identity** — naming, messaging, visual identity, and brand guidelines
- **Product design** — user journeys, wireframes, prototypes, and interface design
- **Web development** — responsive, accessible, and conversion-focused digital experiences
- **Go-to-market** — launch campaigns, content systems, analytics, and growth experiments

## Who We Work With

We work with:

- First-time and experienced founders preparing to launch
- Early-stage teams refining their positioning or product
- Startups that need a reliable execution partner
- Businesses introducing a new product, service, or market offering

## Our Process

1. **Discover** — Align on the problem, audience, goals, and constraints.
2. **Define** — Shape the strategy, scope, milestones, and success metrics.
3. **Design** — Create the brand and product experience through rapid iteration.
4. **Build** — Develop, test, and prepare the launch-ready solution.
5. **Launch** — Go live with a coordinated rollout and measurement plan.
6. **Grow** — Learn from real users and improve through focused experiments.

## Why Startup Launch Agency

- One integrated partner across strategy, design, development, and growth
- A lean process designed for startup speed and changing priorities
- Clear milestones, practical communication, and measurable outcomes
- Founder-focused collaboration without unnecessary complexity

## Project Status

This repository is at an early stage. Project assets, implementation details, and setup instructions will be added as development progresses.

## Repository Structure

As the project grows, keep the repository organized around clear responsibilities. A typical structure may look like:

```text
.
├── src/          # Application source code
├── public/       # Static assets
├── docs/         # Project and process documentation
├── tests/        # Automated tests
└── README.md     # Project overview and setup guide
```

Update this section once the technology stack and final directory structure are established.

## Getting Started

The implementation has not yet been added. Once development begins, document the following here:

1. Required tools and runtime versions
2. Installation commands
3. Environment variables
4. Local development workflow
5. Testing and production build commands

## Contributing

Contributions and improvements are welcome. Before opening a pull request:

1. Create a focused branch for your change.
2. Follow the project's coding and documentation conventions.
3. Test your changes locally.
4. Describe what changed and why in the pull request.

For significant changes, open an issue first so the approach can be discussed.

## Contact

Interested in collaborating or launching a startup? Open an issue in this repository to start a conversation.

---

Built for founders ready to turn ideas into momentum.
=======
# AI Startup Launch Agency

A hackathon-ready live multi-agent startup consulting agency. The product accepts a startup idea, runs a typed dependency graph, shows agent collaboration and disagreement over SSE, performs one bounded targeted revision round, and delivers a CEO recommendation with downloadable provenance-backed reporting.

## Architecture

- `frontend/`: Next.js App Router, React, TypeScript, Tailwind CSS, Zustand, and runtime-validated SSE.
- `backend/`: FastAPI, Pydantic contracts, provider-neutral structured generation, SQLite snapshots, and deterministic orchestration.
- Every agent owns an independent prompt, allow-listed context schema, output schema, and agent class.
- The CEO makes semantic scoping and synthesis decisions; the orchestrator alone controls dependencies, concurrency, cancellation, retries, event ordering, and persistence.
- Market Research and Competitor Analysis run concurrently; Technical Architecture and GTM run concurrently after Product Strategy.
- The Reviewer identifies cross-artifact contradictions and can request one targeted revision per specialist in one bounded round before re-review.
- The backend is the canonical source of truth. SQLite recovers snapshots across restarts; SSE cursor seeding preserves monotonic event IDs.
- Fake structured generation is the credential-free default. An OpenAI-compatible strict JSON-schema adapter is opt-in.
- User-controlled cancel/retry, Markdown export, request IDs, Docker health checks, and deterministic demo outputs are included.

## Agent endpoints

All compatibility endpoints accept at least `{ "startup_idea": "..." }`. The live engagement route runs the complete structured graph; standalone endpoints preserve the original narrow compatibility contracts.

| Agent | Endpoint |
| --- | --- |
| Business Analyst | `POST /api/v1/agents/business-analyst` |
| Market Research | `POST /api/v1/agents/market-research` |
| Competitor Analysis | `POST /api/v1/agents/competitor-analysis` |
| Product Manager | `POST /api/v1/agents/product-manager` |
| Technical Architect | `POST /api/v1/agents/technical-architect` |
| Go-To-Market Strategist | `POST /api/v1/agents/go-to-market` |
| Reviewer | `POST /api/v1/agents/reviewer` |

Additional routes:

- `GET /health` — API health check.
- `GET /docs` — generated Swagger UI.
- `GET /openapi.json` — generated OpenAPI contract.
- `POST /api/v1/engagements` — create and start a live engagement.
- `GET /api/v1/engagements/{id}` — load the canonical resumable snapshot.
- `GET /api/v1/engagements/{id}/events` — replay and stream typed SSE events.
- `POST /api/v1/engagements/{id}/actions/cancel` — cancel owned active execution.
- `POST /api/v1/engagements/{id}/actions/retry` — reset and rerun failed or cancelled work.
- `GET /api/v1/engagements/{id}/report.md` — download a deterministic Markdown report.

## Run locally

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Run tests with:

```bash
cd backend
.venv/bin/python -m pytest -q
```

The backend defaults to deterministic structured generation and needs no credential. To use an OpenAI-compatible provider, copy `backend/.env.example` to `backend/.env` and configure:

```dotenv
AGENCY_LLM_PROVIDER=openai-compatible
AGENCY_LLM_BASE_URL=https://api.openai.com/v1
AGENCY_LLM_API_KEY=replace-me
AGENCY_LLM_MODEL=replace-me
```

The adapter requests strict JSON-schema output. Provider output is still validated by Pydantic and receives one correction attempt when schema validation fails.

### Frontend

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

The UI runs at `http://localhost:3000`.

### Docker Compose

```bash
docker compose up --build
```

This starts the web app on `http://localhost:3000`, the API on `http://localhost:8000`, and a named SQLite volume in credential-free fake-provider mode. The API container runs as a non-root user and exposes a health check.

## Folder structure

```text
.
├── .gitignore
├── README.md
├── backend
│   ├── .env.example
│   ├── pyproject.toml
│   ├── app
│   │   ├── main.py
│   │   ├── core/config.py
│   │   ├── llm/{ports,service,errors}.py
│   │   ├── agents/
│   │   │   ├── ceo/{prompt,schemas,agent}.py
│   │   │   ├── business_analyst/{prompt,schemas,agent,compat}.py
│   │   │   └── {market_research,competitor_analysis,product_manager,technical_architect,go_to_market,reviewer}/{prompt,schemas,agent,compat}.py
│   │   ├── application/orchestration/
│   │   │   ├── agent_runner.py
│   │   │   ├── context_builder.py
│   │   │   └── fake_runner.py
│   │   ├── infrastructure/
│   │   │   ├── llm/{factory,fake,fake_responses,openai_compatible}.py
│   │   │   ├── events/in_memory.py
│   │   │   └── repositories/{memory,sqlite}.py
│   │   └── api/v1/
│   └── tests/{agents,api,application,domain,llm}/
└── frontend
    ├── app/
    │   ├── globals.css
    │   ├── layout.tsx
    │   └── page.tsx
    ├── components/{agency,discussion,engagement,report}/
    ├── features/engagement/
    ├── types/engagement.ts
    ├── .env.local.example
    ├── next-env.d.ts
    ├── next.config.ts
    ├── package.json
    └── tsconfig.json
```

## File-by-file guide

### Root

- `.gitignore` — excludes local environments, caches, build output, dependencies, logs, and secrets.
- `README.md` — architecture, setup, endpoint catalog, structure, and explanation of every scaffold file.

### Backend configuration and entry point

- `backend/pyproject.toml` — Python package metadata plus FastAPI, httpx, Pydantic, and pytest dependencies.
- `backend/.env.example` — fake-mode defaults and opt-in OpenAI-compatible provider settings.
- `backend/app/__init__.py` — marks the application directory as a Python package.
- `backend/app/main.py` — creates FastAPI, configures CORS, mounts the v1 router, exposes `/health`, and closes provider resources at shutdown.
- `backend/app/core/__init__.py` — marks the core configuration directory as a Python package.
- `backend/app/core/config.py` — typed runtime, SSE, and model-provider settings loaded from environment variables or `.env`.

### Backend API layer

- `backend/app/api/__init__.py` — marks the API directory as a Python package.
- `backend/app/api/v1/__init__.py` — marks API version 1 as a Python package.
- `backend/app/api/v1/router.py` — composes all seven route modules beneath `/api/v1/agents`.
- `backend/app/api/v1/endpoints/__init__.py` — marks endpoint modules as a Python package.
- `backend/app/api/v1/endpoints/business_analyst.py` — exposes the Business Analyst endpoint.
- `backend/app/api/v1/endpoints/market_research.py` — exposes the Market Research endpoint.
- `backend/app/api/v1/endpoints/competitor_analysis.py` — exposes the Competitor Analysis endpoint.
- `backend/app/api/v1/endpoints/product_manager.py` — exposes the Product Manager endpoint.
- `backend/app/api/v1/endpoints/technical_architect.py` — exposes the Technical Architect endpoint.
- `backend/app/api/v1/endpoints/go_to_market.py` — exposes the Go-To-Market endpoint.
- `backend/app/api/v1/endpoints/reviewer.py` — exposes the Reviewer endpoint.

### Backend structured generation and orchestration

- `backend/app/llm/ports.py` — provider-neutral structured-generation request and client protocol.
- `backend/app/llm/service.py` — Pydantic validation and one bounded schema-correction retry.
- `backend/app/llm/errors.py` — provider and structured-output error taxonomy.
- `backend/app/infrastructure/llm/fake.py` — deterministic, schema-addressed fake client used by default.
- `backend/app/infrastructure/llm/fake_responses.py` — deterministic structured responses for the full graph, review, revision, and CEO synthesis.
- `backend/app/infrastructure/llm/openai_compatible.py` — strict JSON-schema chat-completions adapter.
- `backend/app/infrastructure/llm/factory.py` — configuration-driven provider selection.
- `backend/app/application/orchestration/context_builder.py` — explicit per-agent, review, and CEO-synthesis context allow-lists.
- `backend/app/application/orchestration/agent_runner.py` — bounded dependency graph, targeted revision, re-review, artifact projection, and CEO synthesis.
- `backend/app/application/orchestration/revision_policy.py` — one-round, one-request-per-target revision cap.
- `backend/app/application/task_registry.py` — owned detached tasks, duplicate prevention, cancellation, and shutdown.
- `backend/app/application/report_exporter.py` — deterministic Markdown report projection.

### Backend agent contracts

- `backend/app/agents/__init__.py` — marks specialist agent modules as a Python package.
- `backend/app/agents/base.py` — shared validated startup-idea input and placeholder response fields.
- `backend/app/agents/ceo/` — coordinator-only prompt, intake schema, project-brief schema, and agent.
- `backend/app/agents/business_analyst/`, `market_research/`, `competitor_analysis/`, `product_manager/`, `technical_architect/`, and `go_to_market/` — independent prompt, allow-listed context, output schema, structured agent, and compatibility contract packages.
- `backend/app/agents/reviewer/` — independent contradiction/evidence review prompt, typed findings, and targeted revision requests.

### Backend tests

- `backend/tests/__init__.py` — marks tests as a Python package.
- `backend/tests/test_agent_endpoints.py` — verifies health, all seven compatibility routes, contracts, and startup-idea validation.
- `backend/tests/llm/` — structured validation, retry, fake-client, request-shape, and provider-error tests.
- `backend/tests/agents/` — CEO and Business Analyst prompt-boundary and context-contract tests.
- `backend/tests/application/test_context_builder.py` — proves Business Analyst context isolation.
- `backend/tests/application/test_agent_runner.py` — verifies CEO → Business Analyst ordering, typed artifacts, provenance, report projection, and deterministic continuation.

### Frontend

- `frontend/package.json` — frontend dependencies and dev, build, start, and type-check scripts.
- `frontend/package-lock.json` — generated npm dependency lockfile for reproducible installs.
- `frontend/tsconfig.json` — strict TypeScript and `@/` path-alias configuration.
- `frontend/next-env.d.ts` — Next.js framework type declarations.
- `frontend/next.config.ts` — minimal Next.js configuration with React strict mode.
- `frontend/.env.local.example` — public backend API base URL template.
- `frontend/app/layout.tsx` — root HTML shell, metadata, and global stylesheet import.
- `frontend/app/page.tsx` — engagement-intake route.
- `frontend/app/engagements/[engagementId]/page.tsx` — live engagement route.
- `frontend/app/globals.css` — responsive visual foundation for the scaffolded interface.
- `frontend/components/engagement/brief-intake.tsx` — validates and submits a startup idea.
- `frontend/components/engagement/live-dashboard.tsx` — hydrates state and owns the SSE lifecycle.
- `frontend/features/engagement/` — typed API client, event stream, pure reducer, Zustand store, and reducer tests.
- `frontend/types/engagement.ts` — shared dashboard view models.

## Intentional boundaries

The demo deliberately does **not** include:

- Authentication, multi-tenant authorization, distributed queues, or horizontal workers.
- Persisted full SSE event history; restart recovery hydrates the canonical snapshot and seeds the next monotonic cursor.
- Real web research, competitor discovery, or externally sourced market evidence.
- Unbounded reviewer recursion or model-controlled scheduling.
- Live-provider verification unless valid credentials are supplied by the operator.

SQLite snapshot persistence is the default. Set `AGENCY_REPOSITORY_BACKEND=memory` only for disposable local runs.

## Milestone 2 live lifecycle

1. The intake screen posts a validated startup idea to `POST /api/v1/engagements`.
2. FastAPI returns a typed snapshot and starts the configured hybrid agency runner.
3. The dashboard loads the latest snapshot and opens an SSE connection with its last event ID.
4. Agent status, discussion, report, and completion events update the Zustand projection through a pure reducer.
5. Replayed IDs are ignored, sequence gaps trigger snapshot recovery, and schema-invalid events are rejected before reaching the reducer.
6. Runner exceptions persist a terminal failed snapshot and publish a typed `engagement.failed` event instead of leaving work active.

The deterministic continuation is intentionally not business intelligence. It demonstrates the complete production event path for specialists that have not yet moved to structured agents.

## Milestone 3 structured-agent lifecycle

1. The deterministic orchestrator sends only startup intake fields to the CEO agent.
2. The CEO returns a validated project brief and bounded Business Analyst assignment; it does not perform specialist analysis.
3. The project brief is persisted as a typed, versioned artifact.
4. `AgentContextBuilder` projects five approved brief fields into `BusinessAnalystContext`; assignments, transcript, confidence, provider data, and infrastructure state are excluded.
5. The Business Analyst returns a schema-validated business artifact linked to the CEO artifact through `source_artifact_ids`.
6. The artifact is projected into the discussion feed, Business Analysis report section, and agent status events.
7. Provider failures and exhausted schema retries enter the terminal failure path.

## Milestones 4–6 complete lifecycle

1. The orchestrator executes CEO → Business Analyst → parallel Market/Competition → Product → parallel Architecture/GTM.
2. Every node receives a typed allow-list and persists a versioned artifact with direct-input provenance.
3. The Reviewer checks latest artifact summaries, emits a visible challenge when needed, and requests at most one revision per target.
4. Deterministic policy permits one revision round only; revised artifacts link their original artifact and initiating review.
5. The Reviewer evaluates the revised artifact set once more, then the CEO synthesizes the final recommendation from latest artifacts and final review.
6. SQLite persists canonical snapshots. Interrupted active engagements become retryable failures on restart while SSE IDs remain monotonic.
7. Users can stop active work, retry failed/cancelled work, and export the completed report as Markdown.

Fake mode exercises this entire architecture without credentials. OpenAI-compatible mode changes only the structured-generation adapter, not agent contracts, orchestration, state, or the frontend.
>>>>>>> de3e333 (feat: add project files)
