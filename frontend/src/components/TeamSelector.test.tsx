import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TeamSelector } from './TeamSelector'

const teams = [
  { id: 147, name: 'New York Yankees', abbreviation: 'NYY' },
  { id: 111, name: 'Boston Red Sox', abbreviation: 'BOS' },
]

describe('TeamSelector', () => {
  it('renders all teams', () => {
    render(<TeamSelector teams={teams} value={null} onChange={vi.fn()} />)
    expect(screen.getByText(/Yankees/)).toBeInTheDocument()
    expect(screen.getByText(/Red Sox/)).toBeInTheDocument()
  })
})
