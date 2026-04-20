# Changelog

All notable changes to this project will be documented here.

## [0.1.0] — 2026-04-20

Initial MVP release.

### Added

- **Backend (FastAPI + SQLAlchemy + SQLite)**
  - 24-state Markov chain with base-to-base runner advancement
    (`app/sim/markov.py`).
  - Per-PA outcome distribution derivation from season slash lines
    (`app/sim/outcomes.py`); strict validation — negative or non-normalized
    probabilities raise `InvalidStatsError`.
  - Seeded league-average Run Expectancy Matrix (`app/sim/rem.py`), used only
    to sanity-check simulator output in tests.
  - Monte Carlo simulator (`app/sim/simulator.py`) with deterministic
    `numpy.random.default_rng(seed)` sampling, persistent batter index
    across innings, and a 100-PA-per-inning safety cap that raises
    `InningOverflowError`.
  - MLB Stats API wrapper (`app/mlb_client.py`) with a 10-minute TTL cache
    around every request; injectable `httpx` transport for tests.
  - REST endpoints: `GET /api/teams`, `GET /api/teams/{id}/roster`,
    `POST /api/simulate`, `POST /api/compare`, with Pydantic validation
    (9-unique-player enforcement).
  - SQLAlchemy schema with nullable `bats`, `throws`, `sprint_speed`, and
    `platoon_splits` columns reserved for v2 to avoid future migrations.
  - 70 pytest tests covering every outcome × state combination plus a
    50k-game league-average sanity band.

- **Frontend (React + Vite + TypeScript + Tailwind)**
  - 30-team selector pulling live from `/api/teams`.
  - Drag-and-drop lineup builder (`@dnd-kit/core`) with Bench ↔ 9-slot
    Lineup zones, slot numbering, and swap-on-drop behavior.
  - Simulation results panel with Recharts histogram of the full runs
    distribution, plus avg / σ / p10 / p50 / p90 stats.
  - Compare strip pinned to the top of the page, snapshotting up to three
    lineups side-by-side and highlighting the best performer.
  - Vitest smoke tests for every component.

- **Tooling**
  - `make install`, `make dev`, `make test`, `make build`, `make clean`.
  - Postgres-compatible schema (no SQLite-only types).
  - `.gitignore` covering `__pycache__`, `.venv`, `node_modules`, `dist`,
    local SQLite files.
