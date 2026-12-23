# IGNITE Change Impact Analysis

**"If I Change This Code, What Breaks?"** — AI-powered PR blast radius analysis for Stellantis IGNITE Hackathon.

## Features
- GitHub PR analysis (clone + changed file detection)
- Tree-sitter Python AST parsing + NetworkX dependency graph
- Blast radius calculation & deterministic risk scoring (0–100)
- Gemini AI impact summary (rule-based fallback without key)
- Team impact via CODEOWNERS
- Test recommendations
- React Flow impact graph visualization
- Post analysis report as GitHub PR comment
- Analysis history dashboard

## Quick Start

1. Copy `.env.example` to `.env` and add your keys:
   ```
   GITHUB_TOKEN=ghp_...
   GEMINI_API_KEY=...
   ```

2. Run with Docker:
   ```bash
   docker-compose up --build
   ```

3. Open **http://localhost:5173**

4. Go to **New Analysis**, pick a demo preset or enter your repo + PR number.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/analyze/pr` | Start PR analysis |
| GET | `/analyze` | List recent analyses |
| GET | `/analyze/{id}` | Get analysis report |
| POST | `/github/comment` | Post report to GitHub PR |
| GET | `/health` | Health check |

## Run Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```


## LLM design
- Context: diff (capped per file and in total) plus static-analysis facts
- Output: schema-constrained JSON, validated with Pydantic
- Safety: the diff is treated as untrusted data; rule-based fallback on failure
- Evals: `cd backend && python -m evals.run` (needs `GEMINI_API_KEY`)

## Architecture
- **Backend:** FastAPI, Tree-sitter, NetworkX, GitPython, PyGithub, Gemini, SQLite
- **Frontend:** React, TypeScript, TailwindCSS, React Flow
