import type { CompareResponse, Player, SimResult, Team } from './types'

const BASE = '/api'

async function json<T>(input: RequestInfo, init?: RequestInit): Promise<T> {
  const res = await fetch(input, init)
  if (!res.ok) {
    const body = await res.text().catch(() => '')
    throw new Error(`${res.status} ${res.statusText} ${body}`)
  }
  return res.json() as Promise<T>
}

export const api = {
  listTeams: () => json<Team[]>(`${BASE}/teams`),

  getRoster: (teamId: number) => json<Player[]>(`${BASE}/teams/${teamId}/roster`),

  simulate: (lineup: number[], sims = 10_000, seed: number | null = null) =>
    json<SimResult>(`${BASE}/simulate`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ lineup, sims, seed }),
    }),

  compare: (lineups: number[][], sims = 10_000, seed: number | null = null) =>
    json<CompareResponse>(`${BASE}/compare`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ lineups, sims, seed }),
    }),
}
