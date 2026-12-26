import { useState } from 'react'
import recorded from './benchmarks.json'
import { pretty } from './context'
import { Segments } from './Visuals'

type Entry = {
  name: string
  n: number
  source: string
  config: string
  values: Record<string, number | null>
}
const studies: Record<string, Entry[]> = recorded
const scope: Record<string, string> = {
  'Agents & repair':
    'Synthetic workflows per arm. Repair rates use one injected failure per arm. The single-service baseline has no MCP calls.',
  Reproduction:
    'One exploratory run per dataset and k. The original protocol is uncertain. Numerical agreement does not establish reproduction.',
  Optimization:
    'Budgeted validation trials per sampler. The final benchmark was previously exposed and remains exploratory.',
  Hypotheses: 'Paired seeds per exploratory contrast. These arms share the same synthetic study.',
  'Policy tests':
    'Unreviewed policy tests. Counts measure agreement with programmed expectations. Human validation has not been performed.',
}

export function Evaluations({ retrieval }: { retrieval: React.ReactNode }) {
  const [tab, choose] = useState('Retrieval')
  return (
    <div className="viewStack">
      <Segments
        label="Evaluation cohort"
        options={['Retrieval', ...Object.keys(studies)]}
        selected={tab}
        onChange={choose}
      />
      {tab === 'Retrieval' ? retrieval : <Archive key={tab} tab={tab} />}
    </div>
  )
}
function Archive({ tab }: { tab: string }) {
  const rows = studies[tab]
  const keys = Object.keys(rows[0]?.values || {})
  const [metric, pick] = useState(keys[0])
  const [active, select] = useState(0)
  const max = Math.max(0.0001, ...rows.map((r) => Math.abs(r.values[metric] ?? 0)))
  if (!rows.length) return <section className="card">Not evaluated.</section>
  const exportRows = () => {
    const a = document.createElement('a')
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify({ cohort: tab, scope: scope[tab], rows }, null, 2)], {
        type: 'application/json',
      }),
    )
    a.download = 'evaluation-' + tab.toLowerCase().replaceAll(/\W+/g, '-') + '.json'
    a.click()
    setTimeout(() => URL.revokeObjectURL(a.href), 1000)
  }
  return (
    <section className="card">
      <div className="sectionHead">
        <div>
          <p className="eyebrow">Recorded evaluation · archive</p>
          <h2>{tab}</h2>
        </div>
        <button onClick={exportRows}>Export JSON</button>
      </div>
      <p>{scope[tab]}</p>
      <label>
        Recorded metric
        <select value={metric} onChange={(e) => pick(e.target.value)}>
          {keys.map((k) => (
            <option key={k} value={k}>
              {pretty(k)}
            </option>
          ))}
        </select>
      </label>
      <figure className="archiveChart">
        <figcaption>{pretty(metric)}</figcaption>
        {rows.map((r, i) => {
          const value = r.values[metric]
          return (
            <button
              key={r.name}
              aria-pressed={i === active}
              onClick={() => select(i)}
              title={String(value ?? 'Not evaluated.')}
            >
              <span>
                {pretty(r.name)} · n = {r.n}
              </span>
              <span>
                <i style={{ width: (Math.abs(value ?? 0) * 100) / max + '%' }} />
              </span>
              <b>{value == null ? 'Not evaluated.' : Number(value.toFixed(6))}</b>
            </button>
          )
        })}
      </figure>
      <div className="selection">
        <b>{pretty(rows[active].name)}</b>
        <p>{pretty(rows[active].config)}</p>
        <small>Source · docs/{rows[active].source}</small>
      </div>
      <div className="tableWrap">
        <table>
          <thead>
            <tr>
              <th>Configuration</th>
              <th>n</th>
              {keys.map((k) => (
                <th key={k}>{pretty(k)}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={r.name}>
                <td>
                  <button className="textButton" onClick={() => select(i)}>
                    {pretty(r.name)}
                  </button>
                </td>
                <td>{r.n}</td>
                {keys.map((k) => (
                  <td key={k}>{r.values[k] ?? 'Not evaluated.'}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
