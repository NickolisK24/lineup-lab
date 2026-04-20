import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import type { LineupSnapshot, Player } from '../types'
import { CompareStrip } from './CompareStrip'

function player(id: number, name: string): Player {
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

function snapshot(id: string, teamName: string, avg: number): LineupSnapshot {
  return {
    id,
    teamName,
    players: [player(1, 'A'), player(2, 'B')],
    result: { avg_runs: avg, std: 2, p10: 1, p50: 4, p90: 8, distribution: {} },
  }
}

describe('CompareStrip', () => {
  it('renders nothing when empty', () => {
    const { container } = render(
      <CompareStrip snapshots={[]} onRemove={vi.fn()} />,
    )
    expect(container).toBeEmptyDOMElement()
  })

  it('shows each snapshot and its avg', () => {
    render(
      <CompareStrip
        snapshots={[snapshot('a', 'NYY', 4.3), snapshot('b', 'BOS', 4.8)]}
        onRemove={vi.fn()}
      />,
    )
    expect(screen.getByText('NYY')).toBeInTheDocument()
    expect(screen.getByText('BOS')).toBeInTheDocument()
    expect(screen.getByText('4.30')).toBeInTheDocument()
    expect(screen.getByText('4.80')).toBeInTheDocument()
  })
})
