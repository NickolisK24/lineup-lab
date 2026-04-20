import { useEffect, useState } from 'react'
import { api } from './api'
import { LineupBuilder } from './components/LineupBuilder'
import { TeamSelector } from './components/TeamSelector'
import type { Player, Team } from './types'

const LINEUP_SIZE = 9

export function App() {
  const [teams, setTeams] = useState<Team[]>([])
  const [teamId, setTeamId] = useState<number | null>(null)
  const [roster, setRoster] = useState<Player[]>([])
  const [lineup, setLineup] = useState<(Player | null)[]>(() =>
    Array(LINEUP_SIZE).fill(null),
  )
  const [error, setError] = useState<string | null>(null)
  const [loadingRoster, setLoadingRoster] = useState(false)

  useEffect(() => {
    api
      .listTeams()
      .then(setTeams)
      .catch((e) => setError(String(e)))
  }, [])

  useEffect(() => {
    if (teamId == null) return
    setLoadingRoster(true)
    setError(null)
    api
      .getRoster(teamId)
      .then((r) => {
        setRoster(r)
        // Auto-fill the first 9 roster slots to give the user a starting lineup.
        setLineup(
          Array.from({ length: LINEUP_SIZE }, (_, i) => r[i] ?? null),
        )
      })
      .catch((e) => setError(String(e)))
      .finally(() => setLoadingRoster(false))
  }, [teamId])

  const lineupReady = lineup.every((p) => p !== null)

  return (
    <div className="min-h-screen">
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
            <div
              data-testid="lineup-status"
              className="text-sm text-slate-500"
            >
              {lineupReady
                ? 'Lineup complete. Ready to simulate.'
                : `${lineup.filter(Boolean).length} of ${LINEUP_SIZE} slots filled.`}
            </div>
          </>
        )}
      </main>
    </div>
  )
}
