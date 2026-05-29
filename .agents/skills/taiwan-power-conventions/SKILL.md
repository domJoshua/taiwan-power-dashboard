---
name: taiwan-power-conventions
description: Project conventions for taiwan-power-dashboard. Use when writing code, making commits, designing architecture, or asking about project setup for this project.
---

## Tech Stack

- Frontend: Next.js 14 (App Router), Tailwind CSS, Recharts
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

## Gotchas

- Taipower API has no CORS support — must use Next.js API Route as server-side proxy
- conda and pyenv coexist; conda intercepts `python` command — always use `uv run python`
- ca-certificates post-install warning is a false alarm — confirmed working via `openssl version`
- .github/workflows/ requires `workflow` scope on GitHub token (not just `repo`)
- Docker Desktop must be manually opened once to initialize before `docker ps` works

## Folder Structure

src/app/         → Next.js App Router
src/agent/       → PydanticAI Agent
src/mcp_server/  → MCP Server
tests/           → pytest
docs/learning/   → per-tech learning notes
docs/decisions/  → architecture decision records
docs/bugs/       → bug and gotcha log
.agents/skills/  → Agent Skills