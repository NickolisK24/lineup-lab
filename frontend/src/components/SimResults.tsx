import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { SimResult } from '../types'

interface Props {
  result: SimResult | null
  loading: boolean
  disabled: boolean
  onSimulate: () => void
  onAddToCompare: () => void
}

export function SimResults({
  result,
  loading,
  disabled,
  onSimulate,
  onAddToCompare,
}: Props) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
          Simulation
        </h2>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={onSimulate}
            disabled={disabled || loading}
            className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium
                       text-white shadow-sm hover:bg-indigo-500
                       disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {loading ? 'Simulating…' : 'Simulate 10,000 games'}
          </button>
          <button
            type="button"
            onClick={onAddToCompare}
            disabled={!result || loading}
            className="rounded-md border border-indigo-600 px-4 py-2 text-sm
                       font-medium text-indigo-600 hover:bg-indigo-50
                       disabled:cursor-not-allowed disabled:border-slate-300
                       disabled:text-slate-300"
          >
            Add to compare
          </button>
        </div>
      </div>

      {result ? (
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-[200px_1fr]">
          <Stats result={result} />
          <Histogram result={result} />
        </div>
      ) : (
        <div className="mt-4 text-sm italic text-slate-400">
          Build a 9-player lineup and run a simulation to see runs per game.
        </div>
      )}
    </section>
  )
}

function Stats({ result }: { result: SimResult }) {
  return (
    <div className="flex flex-col justify-center">
      <div>
        <div className="text-xs uppercase tracking-wide text-slate-500">
          Avg runs / game
        </div>
        <div className="text-4xl font-bold text-indigo-600 tabular-nums">
          {result.avg_runs.toFixed(2)}
        </div>
        <div className="text-xs text-slate-400">
          σ = {result.std.toFixed(2)}
        </div>
      </div>
      <dl className="mt-3 grid grid-cols-3 gap-2 text-xs">
        {(['p10', 'p50', 'p90'] as const).map((k) => (
          <div key={k}>
            <dt className="uppercase tracking-wide text-slate-400">{k}</dt>
            <dd className="text-lg font-semibold tabular-nums">
              {result[k]}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  )
}

function Histogram({ result }: { result: SimResult }) {
  const data = Object.entries(result.distribution)
    .map(([runs, count]) => ({ runs: Number(runs), count }))
    .sort((a, b) => a.runs - b.runs)
  return (
    <div className="h-48 w-full" role="img" aria-label="Runs distribution">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="runs" tick={{ fontSize: 11 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip
            formatter={(v: number) => [v, 'games']}
            labelFormatter={(l) => `${l} runs`}
          />
          <Bar dataKey="count" fill="#4f46e5" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
