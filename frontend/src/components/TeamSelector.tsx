import type { Team } from '../types'

interface Props {
  teams: Team[]
  value: number | null
  onChange: (teamId: number) => void
  disabled?: boolean
}

export function TeamSelector({ teams, value, onChange, disabled }: Props) {
  return (
    <div className="flex items-center gap-3">
      <label htmlFor="team" className="text-sm font-medium text-slate-700">
        Team
      </label>
      <select
        id="team"
        value={value ?? ''}
        disabled={disabled || teams.length === 0}
        onChange={(e) => onChange(Number(e.target.value))}
        className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm
                   focus:outline-none focus:ring-2 focus:ring-indigo-500"
      >
        <option value="" disabled>
          Select a team…
        </option>
        {teams.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name} ({t.abbreviation})
          </option>
        ))}
      </select>
    </div>
  )
}
