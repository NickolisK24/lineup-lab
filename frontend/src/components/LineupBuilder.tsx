import {
  DndContext,
  DragOverlay,
  PointerSensor,
  closestCenter,
  useDraggable,
  useDroppable,
  useSensor,
  useSensors,
  type DragEndEvent,
  type DragStartEvent,
} from '@dnd-kit/core'
import { useState } from 'react'
import type { Player } from '../types'

interface Props {
  roster: Player[]
  lineup: (Player | null)[] // length 9
  onChange: (lineup: (Player | null)[]) => void
}

const LINEUP_ZONE = 'lineup'
const BENCH_ZONE = 'bench'

export function LineupBuilder({ roster, lineup, onChange }: Props) {
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 4 } }),
  )
  const [activeId, setActiveId] = useState<string | null>(null)

  const inLineupIds = new Set(lineup.filter(Boolean).map((p) => p!.id))
  const bench = roster.filter((p) => !inLineupIds.has(p.id))

  const activePlayer = activeId
    ? roster.find((p) => String(p.id) === activeId) ?? null
    : null

  function handleDragStart(e: DragStartEvent) {
    setActiveId(String(e.active.id))
  }

  function handleDragEnd(e: DragEndEvent) {
    setActiveId(null)
    const over = e.over
    if (!over) return
    const playerId = Number(e.active.id)
    const player = roster.find((p) => p.id === playerId)
    if (!player) return

    const overId = String(over.id)

    if (overId.startsWith(`${LINEUP_ZONE}:`)) {
      const slot = Number(overId.split(':')[1])
      const next = [...lineup]
      // If player already in lineup, swap slots.
      const existingIdx = next.findIndex((p) => p?.id === player.id)
      if (existingIdx >= 0) {
        const displaced = next[slot]
        next[slot] = player
        next[existingIdx] = displaced
      } else {
        next[slot] = player
      }
      onChange(next)
      return
    }

    if (overId === BENCH_ZONE) {
      const next = [...lineup]
      const idx = next.findIndex((p) => p?.id === player.id)
      if (idx >= 0) {
        next[idx] = null
        onChange(next)
      }
    }
  }

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={closestCenter}
      onDragStart={handleDragStart}
      onDragEnd={handleDragEnd}
    >
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <Bench players={bench} />
        <Lineup players={lineup} />
      </div>
      <DragOverlay>
        {activePlayer ? <PlayerCard player={activePlayer} dragging /> : null}
      </DragOverlay>
    </DndContext>
  )
}

// --- Bench ------------------------------------------------------------------

function Bench({ players }: { players: Player[] }) {
  const { setNodeRef, isOver } = useDroppable({ id: BENCH_ZONE })
  return (
    <section
      ref={setNodeRef}
      aria-label="Bench"
      className={
        'rounded-lg border border-slate-200 bg-white p-4 ' +
        (isOver ? 'ring-2 ring-indigo-400' : '')
      }
    >
      <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
        Bench ({players.length})
      </h2>
      <ul className="space-y-2">
        {players.map((p) => (
          <li key={p.id}>
            <DraggablePlayer player={p} />
          </li>
        ))}
        {players.length === 0 && (
          <li className="text-sm italic text-slate-400">
            All players placed.
          </li>
        )}
      </ul>
    </section>
  )
}

// --- Lineup slots -----------------------------------------------------------

function Lineup({ players }: { players: (Player | null)[] }) {
  return (
    <section
      aria-label="Lineup"
      className="rounded-lg border border-slate-200 bg-white p-4"
    >
      <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
        Lineup
      </h2>
      <ol className="space-y-2">
        {players.map((p, i) => (
          <LineupSlot key={i} slot={i} player={p} />
        ))}
      </ol>
    </section>
  )
}

function LineupSlot({ slot, player }: { slot: number; player: Player | null }) {
  const { setNodeRef, isOver } = useDroppable({ id: `${LINEUP_ZONE}:${slot}` })
  return (
    <li
      ref={setNodeRef}
      className={
        'flex items-center gap-3 rounded-md border border-dashed border-slate-200 p-2 ' +
        (isOver ? 'border-indigo-400 bg-indigo-50' : '')
      }
    >
      <span className="w-6 text-sm font-bold text-slate-400">{slot + 1}.</span>
      {player ? (
        <DraggablePlayer player={player} />
      ) : (
        <span className="text-sm italic text-slate-400">empty</span>
      )}
    </li>
  )
}

// --- Player card ------------------------------------------------------------

function DraggablePlayer({ player }: { player: Player }) {
  const { attributes, listeners, setNodeRef, isDragging } = useDraggable({
    id: String(player.id),
  })
  return (
    <div
      ref={setNodeRef}
      {...attributes}
      {...listeners}
      className={'flex-1 ' + (isDragging ? 'opacity-30' : '')}
    >
      <PlayerCard player={player} />
    </div>
  )
}

export function PlayerCard({
  player,
  dragging = false,
}: {
  player: Player
  dragging?: boolean
}) {
  const { avg, obp, slg } = player.stats
  return (
    <div
      className={
        'cursor-grab select-none rounded-md bg-slate-50 px-3 py-2 text-sm ' +
        (dragging ? 'shadow-lg ring-2 ring-indigo-500' : 'hover:bg-slate-100')
      }
    >
      <div className="font-medium text-slate-900">{player.name}</div>
      <div className="mt-0.5 text-xs text-slate-500 tabular-nums">
        {fmt(avg)} / {fmt(obp)} / {fmt(slg)}
      </div>
    </div>
  )
}

function fmt(v: number): string {
  if (!Number.isFinite(v)) return '.---'
  return v.toFixed(3).replace(/^0/, '')
}
