export interface Team {
  id: number
  name: string
  abbreviation: string
}

export interface PlayerStats {
  pa: number
  bb: number
  h: number
  doubles: number
  triples: number
  hr: number
  avg: number
  obp: number
  slg: number
}

export interface Player {
  id: number
  name: string
  stats: PlayerStats
}

export interface SimResult {
  avg_runs: number
  std: number
  p10: number
  p50: number
  p90: number
  distribution: Record<string, number>
}

export interface CompareResponse {
  results: SimResult[]
  delta_runs_per_game: number
}

export interface LineupSnapshot {
  id: string
  teamName: string
  players: Player[]
  result: SimResult
}
