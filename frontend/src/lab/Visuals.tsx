import { useState } from 'react'
import { pretty } from './context'

export const colors = ['#2486ec', '#11b6a3', '#9979ef', '#e69429', '#df6484', '#687d99']
export function Distribution({ entries, label }: { entries: [string, number][]; label: string }) {
  const [focus, set] = useState(-1)
  const total = entries.reduce((n, [, v]) => n + v, 0)
  let pos = 0
  const stops = entries.map(([, v], i) => {
    const a = pos
    pos += (v / (total || 1)) * 100
    return (focus < 0 || focus === i ? colors[i % 6] : 'var(--border)') + ' ' + a + '% ' + pos + '%'
  })
  const active = entries[focus]
  return (
    <div className="dist" role="group" aria-label={label}>
      <div
        className="distRing"
        style={{ background: total ? 'conic-gradient(' + stops.join(',') + ')' : 'var(--border)' }}
      >
        <div>
          <b>{active?.[1] ?? total}</b>
          <small>{active && total ? Math.round((active[1] / total) * 100) + '%' : 'Total'}</small>
        </div>
      </div>
      <div>
        {entries.map(([k, n], i) => (
          <button
            key={k}
            type="button"
            onFocus={() => set(i)}
            onMouseEnter={() => set(i)}
            onClick={() => set(i)}
            onBlur={() => set(-1)}
            onMouseLeave={() => set(-1)}
            aria-pressed={focus === i}
          >
            <i style={{ background: colors[i % 6] }} />
            {pretty(k)}
            <b>{n}</b>
          </button>
        ))}
        {!entries.length && <small>No observations yet.</small>}
      </div>
    </div>
  )
}

export function Series({
  points,
  label,
  unit = '',
  lower = false,
  showBest = false,
  select,
}: {
  points: { name: string; value: number }[]
  label: string
  unit?: string
  lower?: boolean
  showBest?: boolean
  select?: (index: number) => void
}) {
  const [at, set] = useState(-1)
  const values = points.map((p) => p.value)
  if (!values.length || !values.every(Number.isFinite)) return null
  let current = values[0]
  const best = showBest ? values.map((v) => (current = (lower ? Math.min : Math.max)(v, current))) : []
  if (points.length === 1)
    return (
      <figure className="singleObservation">
        <figcaption>{label}</figcaption>
        <p>
          <span>{points[0].name}</span>
          <b>
            {points[0].value}
            {unit}
          </b>
        </p>
        <small>One observation available.</small>
      </figure>
    )
  const min = Math.min(...values),
    max = Math.max(...values)
  const x = (i: number) => (points.length === 1 ? 50 : (i * 96) / (points.length - 1) + 2),
    y = (n: number) => (min === max ? 50 : 88 - (76 * (n - min)) / (max - min))
  const line = (nums: number[]) => nums.map((v, i) => x(i) + ',' + y(v)).join(' ')
  const active = points[at] || points[points.length - 1]
  return (
    <figure className="series">
      <figcaption>
        {label}
        <b>
          {active.name} · {Number(active.value.toPrecision(6))}
          {unit}
        </b>
      </figcaption>
      <div>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden>
          <polygon
            points={'2,100 ' + line(values) + ' ' + x(values.length - 1) + ',100'}
            fill="var(--accent)"
            opacity=".07"
          />
          <polyline points={line(values)} />
          {showBest && <polyline points={line(best)} strokeDasharray="4 4" style={{ stroke: 'var(--ok)' }} />}
        </svg>
        {points.map(({ value, name }, i) => (
          <button
            type="button"
            key={i}
            title={name + ' · ' + value + unit}
            aria-label={name + ' ' + value + unit}
            aria-pressed={i === at}
            style={{ left: x(i) + '%', top: y(value) + '%' }}
            onMouseEnter={() => set(i)}
            onFocus={() => set(i)}
            onClick={() => {
              set(i)
              select?.(i)
            }}
          />
        ))}
      </div>
      <small>
        {points[0].name} → {points[points.length - 1].name} · Range {min.toPrecision(4)} –{' '}
        {max.toPrecision(4)} {showBest && '· Dashed line shows best so far'}
      </small>
    </figure>
  )
}
export function Segments({
  options,
  selected,
  onChange,
  label,
}: {
  options: string[]
  selected: string
  onChange: (s: string) => void
  label: string
}) {
  return (
    <div className="segments" role="group" aria-label={label}>
      {options.map((k) => (
        <button type="button" key={k} aria-pressed={selected === k} onClick={() => onChange(k)}>
          {k}
        </button>
      ))}
    </div>
  )
}
