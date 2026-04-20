# TODO / v2 Roadmap

Everything that was deliberately cut from the v0.1.0 MVP, plus anything I
noticed and deferred during the build.

## Model realism

- [ ] **Platoon splits / handedness.** `Player.bats` and `Player.throws`
  columns already exist (nullable) in `app/models.py`. Add platoon-adjusted
  outcome distributions once we also know the opposing pitcher's hand.
- [ ] **Pitcher matchup layer.** Adjust the batter's outcome distribution
  against the expected starter + likely bullpen sequence.
- [ ] **Baserunner speed.** Use `Player.sprint_speed` (nullable column
  already reserved) to parameterize first-to-third on a single, scoring
  from second on a single, etc. Right now every runner advances exactly
  `n` bases on an `n`-base hit.
- [ ] **Stolen bases, WP/PB, errors.** Not modeled at all in v1.
- [ ] **Sac flies and productive outs.** All outs are generic; no runner
  advancement on a fly out with a runner on third.
- [ ] **Double plays.** A grounder with a runner on first at 0/1 out should
  probabilistically turn two.
- [ ] **Strikeouts as a distinct outcome** (useful once we model
  productive outs vs DPs).

## Data

- [ ] **Prior-season fallback.** Today is early season; YTD slash lines
  are small-sample. Fall back to last year's line (or a Steamer-style
  projection) when current-season PA < threshold.
- [ ] **Multi-season comparisons.** Pick a team's 1998 lineup and compare
  to their 2024 lineup.
- [ ] **DL / inactive filtering.** Right now we skip players with 0 PAs,
  which incidentally filters pitchers, but an explicit position filter
  would be cleaner.

## UX

- [ ] **Saved lineups + auth.** Database schema is already there
  (`sim_results` table, JSON lineup column).
- [ ] **Compare ≥3 lineups** with a real side-by-side chart, not just the
  strip.
- [ ] **Mobile-first layout.** MVP is desktop-only.
- [ ] **Position badges on player cards.**
- [ ] **Drag-to-reorder within the Lineup column** without routing through
  the Bench (we already swap on drop-into-slot, but sortable lineup
  would be more natural).

## Engineering

- [ ] **Deploy pipeline.** Postgres, Docker, Fly/Render. The schema is
  already Postgres-compatible.
- [ ] **Vectorize Monte Carlo.** The inner loop currently samples one PA
  at a time; a vectorized implementation sampling all outcomes for a
  whole game in one numpy call would drop the 50k-game test from ~25s to
  < 2s.
- [ ] **Lineup-comparison API** that runs both lineups with the **same
  seed** so the delta is purely from ordering, not RNG variance.
- [ ] **Async MLB client.** `httpx.AsyncClient` + async routes would let
  the roster endpoint fan out stats fetches in parallel instead of
  N sequential round-trips per player.
- [ ] **Persist sim results** to `sim_results` table (table exists, not
  yet written to).
- [ ] **CI** (GitHub Actions) running `make test` on PRs.

## Model validation

- [ ] **Calibrate to real league RE24.** Compare simulator's empirical
  per-state run expectancy to published Tango tables and tune the
  advancement model until they agree within a threshold.
- [ ] **Lineup-order effect magnitude sanity check.** The consensus
  result from *The Book* is that optimal vs worst order differs by only
  ~10-15 runs per 162-game season. Assert our sim produces deltas in the
  right ballpark.
