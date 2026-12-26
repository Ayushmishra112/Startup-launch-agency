# AI Startup Launch Agency

Give it a startup idea and watch a team of AI agents work on it. A CEO agent scopes the brief, seven specialists research, challenge and revise the work, and you get a final recommendation you can export as Markdown.

![Eight AI agents seated at a long table, the reviewer raising an objection](docs/screenshot.png)

*Demo mode, using built-in sample responses.*

## How it works

```mermaid
graph LR
  A[Startup idea] --> B[CEO scopes the brief]
  B --> C[Business Analyst]
  C --> D[Market Research]
  C --> E[Competitor Analysis]
  D --> F[Product Manager]
  E --> F
  F --> G[Technical Architect]
  F --> H[Go-To-Market]
  G --> I[Reviewer]
  H --> I
  I -->|one revision round| J[Revised work]
  J --> I
  I --> K[CEO recommendation]
```

- **A council you can watch:** the agents sit round one table and speak in turn, at a pace you can read. Pause, step back, or open anyone's paper.
- **Independent review:** the Reviewer looks for contradictions and can ask each specialist for one revision.
- **Traceable output:** each piece of work records the earlier work it was based on.
- **Recoverable runs:** cancel or retry an engagement. Saved progress survives a server restart.

## Quick start

No API key is needed. By default the app runs in demo mode, which returns the same built-in sample responses for any idea. [Connect a model](#use-a-real-model) for real analysis.

### With Docker

```bash
docker compose up --build
```

Open `http://localhost:3001`.

If port 3001 is taken, pick another one:

```bash
WEB_PORT=4000 docker compose up --build
```

In PowerShell, run `$env:WEB_PORT=4000` first.

### Without Docker

Start the backend (Python 3.9+):

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

In a second terminal, start the frontend:

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

The app runs at `http://localhost:3001` and the API at `http://localhost:8000`.

## Use a real model

Copy `backend/.env.example` to `backend/.env` and set an OpenAI-compatible provider:

```dotenv
AGENCY_LLM_PROVIDER=openai-compatible
AGENCY_LLM_BASE_URL=https://api.openai.com/v1
AGENCY_LLM_API_KEY=replace-me
AGENCY_LLM_MODEL=replace-me
```

The model must support strict JSON-schema output. Docker Compose is set to demo mode, so use the setup without Docker for this.

## Tech stack

| Part | Built with |
| --- | --- |
| Frontend | Next.js, React, TypeScript, Tailwind CSS, Zustand |
| Backend | FastAPI, Pydantic, SQLite |
| Live updates | Server-Sent Events (SSE) |

## API

| Route | Purpose |
| --- | --- |
| `POST /api/v1/engagements` | Start an engagement |
| `GET /api/v1/engagements/{id}` | Get its current state |
| `GET /api/v1/engagements/{id}/events` | Stream live events |
| `POST /api/v1/engagements/{id}/actions/cancel` | Cancel active work |
| `POST /api/v1/engagements/{id}/actions/retry` | Retry failed or cancelled work |
| `GET /api/v1/engagements/{id}/report.md` | Download the report |

The single-agent routes under `/api/v1/agents` are placeholders. Use an engagement to run the agents.

Full API docs are at `http://localhost:8000/docs` while the backend is running.

## Run the tests

From `backend/`, with the virtual environment active:

```bash
python -m pytest -q
```

From `frontend/`:

```bash
npm test
npm run typecheck
```

## Project structure

```text
backend/app/
├── agents/          # One package per agent: prompt, schemas and logic
├── application/     # Orchestration, revision policy and report export
├── domain/          # Engagement and event models
├── infrastructure/  # Model providers, event streaming and storage
└── api/v1/          # HTTP routes
frontend/
├── app/             # Pages
├── components/      # The council table, report and transcript
├── public/council/  # Baked artwork and its credits
├── scripts/         # Rebuilds the artwork
└── features/        # Engagement state and live event handling
```

## Artwork

The characters are [Open Peeps](https://www.openpeeps.com) by Pablo Stanley (CC0), drawn through [react-peeps](https://github.com/CeamKrier/react-peeps) (MIT). See `frontend/public/council/CREDITS.txt`.

## Limits

- Agents don't browse the web, so check any market or competitor claims yourself.
- There is no login or multi-user access control.
- It runs on a single server, with no distributed job queue.
