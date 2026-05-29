---
name: taiwan-power-conventions
description: Project conventions for taiwan-power-dashboard. Use when writing code, making commits, designing architecture, or asking about project setup for this project.
---

## Tech Stack

- Frontend: Next.js 16 (App Router), Tailwind CSS, Recharts
- Database: Supabase (PostgreSQL + pgvector)
- Vector DB: Chroma (via Docker)
- Agent: PydanticAI (from scratch, no prior experience)
- Package manager: uv (not pip)
- CI/CD: GitHub Actions + Vercel

## Commit Format (Conventional Commits)

feat: / fix: / chore: / docs: / test: / refactor: / ci:

## Python Conventions

- Version: 3.11.9 (pyenv local)
- Run with: `uv run python` (not `python` directly — conda intercepts)
- Tests: pytest, AAA pattern (Arrange / Act / Assert)
- Linting: ruff + black (via pre-commit)

## Next.js Conventions

- Next.js lives in `frontend/` (not `src/app/`) — monorepo layout separating JS and Python
- App Router only — no Pages Router
- API Routes in `frontend/src/app/api/*/route.js` — used as server-side proxies for external APIs
- No TypeScript — plain JS throughout Phase 1
- Tailwind CSS for all styling — no separate CSS files
- `npm` for package management inside `frontend/` — `uv` for Python root

## Taipower API

- Official JSON endpoint: `https://www.taipower.com.tw/d006/loadGraph/loadGraph/data/loadpara.json`
- Always prefer official JSON endpoint over `.txt` — structured data, no manual parsing needed
- Key fields:
  - `records[0].curr_load` — current load (萬瓩)
  - `records[0].curr_util_rate` — real-time utilization rate (%) — use this for Gauge
  - `records[1].fore_peak_resv_rate` — today's forecast peak reserve rate (%) — official indicator
  - `records[1].fore_peak_resv_indicator` — supply indicator: G / Y / O / R / B
  - `records[1].fore_peak_hour_range` — forecast peak hour range
  - `records[3].real_hr_maxi_sply_capacity` — real-time max supply capacity

## Gotchas

- Taipower API blocks requests without User-Agent header (CloudFront 403) — always set a browser User-Agent in server-side fetch
- Taipower API has no CORS support — must use Next.js API Route as server-side proxy
- `matchAll` requires `g` flag on regex — without it throws TypeError at runtime
- Vercel deployment: Root Directory must be set to `frontend`, Framework Preset must be manually set to Next.js — otherwise 404
- `npm install` must be run inside `frontend/` — running at repo root installs to wrong location
- conda and pyenv coexist; conda intercepts `python` command — always use `uv run python`
- ca-certificates post-install warning is a false alarm — confirmed working via `openssl version`
- .github/workflows/ requires `workflow` scope on GitHub token (not just `repo`)
- Docker Desktop must be manually opened once to initialize before `docker ps` works

## Folder Structure

frontend/            → Next.js (JS world — separate from Python)
  src/app/           → App Router pages and API routes
  src/app/api/       → Server-side proxy routes
src/agent/           → PydanticAI Agent
src/mcp_server/      → MCP Server
tests/               → pytest
docs/learning/       → per-phase learning notes
docs/decisions/      → architecture decision records
docs/bugs/           → bug and gotcha log
.agents/skills/      → Agent Skills