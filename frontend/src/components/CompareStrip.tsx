import type { LineupSnapshot } from '../types'

interface Props {
  snapshots: LineupSnapshot[]
  onRemove: (id: string) => void
}

export function CompareStrip({ snapshots, onRemove }: Props) {
  if (snapshots.length === 0) return null

  const best = Math.max(...snapshots.map((s) => s.result.avg_runs))

  return (
    <aside
      aria-label="Compare lineups"
      className="sticky top-0 z-10 border-b border-slate-200 bg-slate-100 px-6 py-3"
    >
      <div className="mx-auto grid max-w-6xl grid-cols-1 gap-3 md:grid-cols-3">
        {snapshots.map((s) => {
          const isBest = s.result.avg_runs === best && snapshots.length > 1
          return (
            <button
              key={s.id}
              type="button"
              onClick={() => onRemove(s.id)}
              title="Click to remove"
              className={
                'rounded-md border bg-white p-3 text-left shadow-sm transition ' +
                (isBest
                  ? 'border-indigo-500 ring-2 ring-indigo-200'
                  : 'border-slate-200 hover:border-slate-300')
              }
            >
              <div className="flex items-baseline justify-between">
                <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  {s.teamName}
                </span>
                <span className="text-lg font-bold text-indigo-600 tabular-nums">
                  {s.result.avg_runs.toFixed(2)}
                </span>
              </div>
              <ol className="mt-1 list-decimal pl-4 text-xs text-slate-600">
                {s.players.map((p) => (
                  <li key={p.id} className="truncate">
                    {p.name}
                  </li>
                ))}
              </ol>
            </button>
          )
        })}
      </div>
    </aside>
  )
}
