# IGNITE Change Impact Analysis

**"If I Change This Code, What Breaks?"** AI-powered PR blast radius analysis, built for the Stellantis IGNITE Hackathon.

Predicts what a GitHub PR could break using dependency-graph analysis, then uses Gemini with diff context and schema-validated output to guide reviewers.

## How It Works
1. You give a repo URL and PR number.
2. The app fetches the changed files and diff.
3. It builds a dependency graph of the Python code.
4. It finds affected files and calculates a risk score (no AI here).
5. Gemini reads the diff and these results, then writes the reviewer summary.

**Example:** if `services/payment.py` changes, the app traces which files depend on it and tells reviewers what to check.

**Limitation:** dependency analysis works on Python code only.

![Impact analysis report](docs/screenshot.png)

## Features
- GitHub PR analysis (clone + changed file detection)
- Tree-sitter Python AST parsing + NetworkX dependency graph
- Blast radius calculation and deterministic risk scoring (0-100)
- Gemini impact summary, with a rule-based fallback
- Team impact via CODEOWNERS
- Test recommendations
- React Flow impact graph
- Post the report as a GitHub PR comment
- Analysis history dashboard

## LLM Design
- **Context:** the code diff (capped per file and in total) plus static-analysis facts
- **Output:** schema-constrained JSON, validated with Pydantic
- **Safety:** the system prompt treats the diff as untrusted data
- **Fallback:** rule-based summary if the key is missing or the API call fails

## Eval Results
Model: `gemini-3.5-flash-lite`, 5 cases on the bundled demo repo

| Check | Score |
|---|---|
| Valid structured output | 5/5 |
| Only real module names | 5/5 |
| Summary mentions the change | 5/5 |

This is a small smoke test, not a full benchmark.

```bash
cd backend
python -m evals.run   # needs GEMINI_API_KEY
```

## Quick Start
1. Copy `.env.example` to `.env` and add your keys:
   ```
   GITHUB_TOKEN=your_github_token
   GEMINI_API_KEY=your_gemini_key
   ```
2. Run with Docker:
   ```bash
   docker-compose up --build
   ```
3. Open http://localhost:5173
4. Go to **New Analysis**, then pick a demo preset or enter a repo and PR number.

## API Endpoints
| Method | Path | Description |
|---|---|---|
| POST | `/analyze/pr` | Start PR analysis |
| GET | `/analyze` | List recent analyses |
| GET | `/analyze/{id}` | Get analysis report |
| POST | `/github/comment` | Post report to a GitHub PR |
| GET | `/health` | Health check |

## Tests
```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

## Architecture
- **Backend:** FastAPI, Tree-sitter, NetworkX, GitPython, PyGithub, Gemini, SQLite
- **Frontend:** React, TypeScript, TailwindCSS, React Flow
