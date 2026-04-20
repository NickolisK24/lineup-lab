import { useEffect, useMemo, useState } from 'react'
import { api } from './api'
import { CompareStrip } from './components/CompareStrip'
import { LineupBuilder } from './components/LineupBuilder'
import { SimResults } from './components/SimResults'
import { TeamSelector } from './components/TeamSelector'
import type { LineupSnapshot, Player, SimResult, Team } from './types'

const LINEUP_SIZE = 9
const MAX_COMPARE = 3

export function App() {
  const [teams, setTeams] = useState<Team[]>([])
  const [teamId, setTeamId] = useState<number | null>(null)
  const [roster, setRoster] = useState<Player[]>([])
  const [lineup, setLineup] = useState<(Player | null)[]>(() =>
    Array(LINEUP_SIZE).fill(null),
  )
  const [error, setError] = useState<string | null>(null)
  const [loadingRoster, setLoadingRoster] = useState(false)
  const [simLoading, setSimLoading] = useState(false)
  const [result, setResult] = useState<SimResult | null>(null)
  const [snapshots, setSnapshots] = useState<LineupSnapshot[]>([])

  useEffect(() => {
    api.listTeams().then(setTeams).catch((e) => setError(String(e)))
  }, [])

  useEffect(() => {
    if (teamId == null) return
    setLoadingRoster(true)
    setError(null)
    setResult(null)
    api
      .getRoster(teamId)
      .then((r) => {
        setRoster(r)
        setLineup(Array.from({ length: LINEUP_SIZE }, (_, i) => r[i] ?? null))
      })
      .catch((e) => setError(String(e)))
      .finally(() => setLoadingRoster(false))
  }, [teamId])

  const teamName = useMemo(
    () => teams.find((t) => t.id === teamId)?.abbreviation ?? '',
    [teams, teamId],
  )

  const lineupReady = lineup.every((p): p is Player => p !== null)

  async function handleSimulate() {
    if (!lineupReady) return
    setSimLoading(true)
    setError(null)
    try {
      const ids = (lineup as Player[]).map((p) => p.id)
      const r = await api.simulate(ids, 10_000)
      setResult(r)
    } catch (e) {
      setError(String(e))
    } finally {
      setSimLoading(false)
    }
  }

  function handleAddToCompare() {
    if (!result || !lineupReady) return
    setSnapshots((prev) => {
      const next: LineupSnapshot = {
        id: crypto.randomUUID(),
        teamName,
        players: [...(lineup as Player[])],
        result,
      }
      return [next, ...prev].slice(0, MAX_COMPARE)
    })
  }

  function handleRemoveSnapshot(id: string) {
    setSnapshots((prev) => prev.filter((s) => s.id !== id))
  }

  return (
    <div className="min-h-screen">
      <CompareStrip snapshots={snapshots} onRemove={handleRemoveSnapshot} />

      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-2xl font-bold text-indigo-600">Lineup Lab</h1>
            <p className="text-sm text-slate-500">
              Monte Carlo MLB lineup optimizer
            </p>
          </div>
          <TeamSelector teams={teams} value={teamId} onChange={setTeamId} />
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-6 px-6 py-6">
        {error && (
          <div className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {teamId == null && !loadingRoster && (
          <div className="rounded-md border border-dashed border-slate-300 bg-white p-10 text-center text-slate-500">
            Pick a team to load the active roster.
          </div>
        )}

        {loadingRoster && (
          <div className="text-sm text-slate-500">Loading roster…</div>
        )}

        {!loadingRoster && roster.length > 0 && (
          <>
            <LineupBuilder
              roster={roster}
              lineup={lineup}
              onChange={setLineup}
            />
            <SimResults
              result={result}
              loading={simLoading}
              disabled={!lineupReady}
              onSimulate={handleSimulate}
              onAddToCompare={handleAddToCompare}
            />
          </>
        )}
      </main>
    </div>
  )
}
