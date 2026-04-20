import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import type { SimResult } from '../types'
import { SimResults } from './SimResults'

const result: SimResult = {
  avg_runs: 4.37,
  std: 2.8,
  p10: 1,
  p50: 4,
  p90: 8,
  distribution: { '0': 100, '1': 200, '2': 300, '3': 400 },
}

describe('SimResults', () => {
  it('shows avg runs prominently when a result is present', () => {
    render(
      <SimResults
        result={result}
        loading={false}
        disabled={false}
        onSimulate={vi.fn()}
        onAddToCompare={vi.fn()}
      />,
    )
    expect(screen.getByText('4.37')).toBeInTheDocument()
    expect(screen.getByText(/10,000/)).toBeInTheDocument()
  })

  it('disables simulate button when disabled prop is true', () => {
    render(
      <SimResults
        result={null}
        loading={false}
        disabled={true}
        onSimulate={vi.fn()}
        onAddToCompare={vi.fn()}
      />,
    )
    expect(screen.getByRole('button', { name: /Simulate/i })).toBeDisabled()
  })
})
