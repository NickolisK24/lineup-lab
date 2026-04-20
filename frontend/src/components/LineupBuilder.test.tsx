import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import type { Player } from '../types'
import { LineupBuilder } from './LineupBuilder'

function makePlayer(id: number, name: string): Player {
  return {
    id,
    name,
    stats: {
      pa: 600,
      bb: 60,
      h: 150,
      doubles: 30,
      triples: 3,
      hr: 20,
      avg: 0.25,
      obp: 0.32,
      slg: 0.41,
    },
  }
}

describe('LineupBuilder', () => {
  it('shows bench and 9 lineup slots', () => {
    const roster = Array.from({ length: 12 }, (_, i) =>
      makePlayer(1000 + i, `Player ${i}`),
    )
    const lineup = Array<Player | null>(9).fill(null)

    render(
      <LineupBuilder roster={roster} lineup={lineup} onChange={vi.fn()} />,
    )

    expect(screen.getByLabelText('Bench')).toBeInTheDocument()
    expect(screen.getByLabelText('Lineup')).toBeInTheDocument()
    // 9 "empty" placeholders
    expect(screen.getAllByText('empty')).toHaveLength(9)
  })

  it('hides lineup players from the bench', () => {
    const roster = [makePlayer(1, 'Alice'), makePlayer(2, 'Bob')]
    const lineup: (Player | null)[] = [roster[0], ...Array(8).fill(null)]
    render(
      <LineupBuilder roster={roster} lineup={lineup} onChange={vi.fn()} />,
    )
    const benchCount = screen.getByLabelText('Bench').textContent ?? ''
    expect(benchCount).toContain('Bench (1)')
  })
})
