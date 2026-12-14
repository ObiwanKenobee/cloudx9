# ORACLE: Tactical Intelligence

> The Intelligence Behind Victory.

AI-powered esports intelligence platform for professional VALORANT coaching. Built for the **Cloud9 × JetBrains: Sky's The Limit Hackathon 2026**.

## What It Does

ORACLE transforms competitive match data into strategic knowledge:

- **Opponent DNA** — Behavioral fingerprinting of teams and players
- **Tactical X-Ray** — Pattern discovery across historical matches
- **Foresight Engine** — Predictive tendency analysis with confidence scoring
- **Counter-Strategy Lab** — Evidence-backed tactical response generation
- **Coach AI Copilot** — Natural-language interface for scouting queries

## Quick Start

```bash
# Clone and start everything
git clone https://github.com/your-org/oracle-tactical-intelligence
cd oracle-tactical-intelligence
cp .env.example .env          # add your LLM API key
docker compose up --build
```

- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs
- API: http://localhost:8000

## Development Setup

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Data

Place GRID match data files in `data/raw/`. The ingestion pipeline normalizes them into DuckDB.

```bash
cd backend
python -m app.data.ingest --source ../data/raw
```

Sample data is included in `data/samples/` for demo purposes.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Tailwind CSS, Recharts |
| Backend | Python, FastAPI, Pydantic |
| Data | DuckDB, SQLAlchemy |
| ML | scikit-learn, statistical modeling |
| AI | LLM integration (OpenAI-compatible) |
| Infra | Docker, Docker Compose |

## JetBrains Tools Used

- **PyCharm** — Backend and ML development
- **WebStorm** — Frontend engineering
- **DataGrip** — Database schema inspection and query development
- **Junie** — AI-assisted code generation and refactoring

## License

MIT — see [LICENSE](LICENSE)
