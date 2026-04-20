# Lineup Lab

A full-stack MLB lineup optimizer. Pick any team, reorder the batting order
via drag-and-drop, and run a Monte Carlo simulation over a 24-state Markov
chain run-expectancy model to see which lineup order scores the most runs.

## Quickstart

```bash
make install        # sets up backend venv and frontend node_modules
make test           # runs backend pytest + frontend vitest
make dev            # backend on :8000, frontend on :5173
```

Then open <http://localhost:5173>.

## Architecture

```mermaid
flowchart LR
    subgraph Client [Browser]
        UI[React + Vite + Tailwind]
        DnD[dnd-kit lineup builder]
        Chart[Recharts histogram]
    end

    subgraph Server [FastAPI]
        Routes[/api routes/]
        Sim[sim/ — outcomes, markov, simulator]
        MLB[mlb_client with TTL cache]
    end

    MLBAPI[(statsapi.mlb.com)]
    DB[(SQLite — dev; Postgres-compatible)]

    UI --> Routes
    DnD --> UI
    Chart --> UI
    Routes --> Sim
    Routes --> MLB
    MLB --> MLBAPI
    Routes --> DB
```

## Methodology

The simulator models half-innings as a Markov chain over the **24
non-terminal base-out states** described in Tom Tango's
[*The Book: Playing the Percentages in Baseball*](http://www.insidethebook.com/),
with state transitions driven by per-batter plate-appearance outcome
distributions derived from season slash lines. References:

- Tango, Lichtman, Dolphin (2007), *The Book*, Ch. 1 — lineup effects.
- [Tango's RE24 tables](https://www.tangotiger.net/re24.html) — seed for our
  `sim/rem.py` (tests only).
- Mark Pankin (1978), *The Value of a Base Hit by Lineup Position*, SABR —
  early formal treatment of Markov run expectancy.

### What the MVP does model

- 24-state Markov chain: `(outs ∈ {0,1,2}, runners ∈ 8 base configs)`.
- Per-PA outcomes: `BB`, `1B`, `2B`, `3B`, `HR`, `OUT`.
- Base-to-base runner advancement (every runner advances exactly the hit's
  base count on `1B` / `2B` / `3B`; home on `HR`).
- Monte Carlo over 10,000 games per lineup by default.

### What it deliberately does not model (see `TODO.md`)

- Platoon splits / handedness
- Baserunner speed / stolen bases / extra-base advancement
- Pitcher matchups
- Errors, sac flies, wild pitches, double plays

These are v2 scope. The codebase keeps nullable columns for handedness and
sprint speed so adding them later is a no-op on the schema.

## Repo layout

```
backend/
  app/sim/       ← pure simulation logic (outcomes, markov, rem, simulator)
  app/routes.py  ← HTTP layer; thin adapters over app/sim and mlb_client
  app/mlb_client.py ← statsapi.mlb.com wrapper with 10-minute TTL cache
  tests/         ← pytest: thorough coverage of sim/* and routes
frontend/
  src/components/ ← TeamSelector, LineupBuilder, SimResults, CompareStrip
  src/api.ts     ← typed fetch client for the FastAPI server
```

## Tests

```bash
make test-backend    # ~40s — includes a 50k-game league-average sanity sim
make test-frontend   # ~10s — component smoke tests
```

The sim tests include:

- **League-average band** — 9 average batters → 3.9–4.6 r/g (see note below).
- **Zero floor** — all-outs lineup scores exactly 0.
- **Safety cap** — all-HR lineup raises `InningOverflowError` (catches bugs
  where outs never increment).
- **Determinism** — same seed → identical distribution.

> **Note on the league-average band:** a pure base-to-base model with no
> steals, no sac flies, and generic outs sims a touch below real MLB
> (~4.5 r/g). The v2 refinements are tracked in `TODO.md`.

## Roadmap

See [`TODO.md`](./TODO.md) for the full v2 list. Highlights:

- Platoon splits + handedness
- Baserunner speed / sprint-speed aware advancement
- Pitcher matchup layer (SP + bullpen)
- Historical / multi-season comparisons
- Saved lineups + auth
- Production deploy (Postgres, containerized)

## License

MIT.
