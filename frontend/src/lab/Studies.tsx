import { useState } from 'react'
import { useLab, useData, type List, pretty, write, Status, Loading, Pager } from './context'
import { Picker, toggle, Source, type Evidence, type Study, Exports } from './Research'

type Value = {
  value: string
  chunk_id: string | null
  normalized: number
  normalized_unit: string
  metric: string
}
type Assessment = { paper_ids: number[]; measurements: (Value | null)[]; status: string; reasons: string[] }
type Comparison = Study & {
  generated: boolean
  outdated: boolean
  papers: { title: string; id: number }[]
  matrix: { category: string; field: string; different: boolean; cells: Value[][] }[]
  evidence: Record<string, Evidence>
  assessments: Assessment[]
  conflicts: {
    category: string
    issue: string
    claims: string[]
    possible_explanations: string[]
    supporting_evidence: Evidence[]
  }[]
}
const categories = ['general', 'methodology', 'datasets', 'settings', 'results', 'limitations']

export function Matrix({ data }: { data: Comparison }) {
  const [filter, set] = useState(''),
    [diff, only] = useState(false),
    [reported, show] = useState(true)
  const [hidden, hide] = useState<string[]>([])
  const names = new Map(data.papers.map((p) => [p.id, p.title]))
  const rows = data.matrix.filter(
    (r) =>
      !hidden.includes(r.category) &&
      (!diff || r.different) &&
      (!reported || r.cells.some((c) => c.length)) &&
      pretty(r.field + ' ' + r.category).includes(filter.toLowerCase()),
  )
  return (
    <div className="viewStack">
      <section className="card">
        <div className="sectionHead">
          <h2>Comparison matrix</h2>
          <Exports url={'/comparisons/' + data.id + '/export'} />
        </div>
        {data.outdated && <p className="error">Sources changed. Regenerate this comparison.</p>}
        <div className="row">
          <input
            placeholder="Filter rows"
            aria-label="Filter rows"
            value={filter}
            onChange={(e) => set(e.target.value)}
          />
          <label className="check">
            <input type="checkbox" checked={diff} onChange={() => only(!diff)} />
            Differences only
          </label>
          <label className="check">
            <input type="checkbox" checked={reported} onChange={() => show(!reported)} />
            Hide empty rows
          </label>
        </div>
        <div className="row followup">
          {[...new Set(data.matrix.map((x) => x.category))].map((c) => (
            <button key={c} aria-pressed={!hidden.includes(c)} onClick={() => hide(toggle(hidden, c))}>
              {pretty(c)}
            </button>
          ))}
        </div>
        <div className="tableWrap">
          <table className="matrix">
            <thead>
              <tr>
                <th>Dimension</th>
                {data.papers.map((p) => (
                  <th key={p.id}>{p.title}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.field} className={row.different ? 'different' : ''}>
                  <th>
                    <small>{row.category}</small>
                    <br />
                    {pretty(row.field)}
                  </th>
                  {row.cells.map((values, i) => (
                    <td key={i}>
                      {values.length ? (
                        values.map((v, j) => (
                          <div key={j}>
                            {!v.chunk_id && v.value}{' '}
                            {v.chunk_id ? (
                              <Source
                                item={data.evidence[v.chunk_id]}
                                label={v.value + ' · p. ' + data.evidence[v.chunk_id].page_number}
                              />
                            ) : (
                              <small>Library metadata</small>
                            )}
                          </div>
                        ))
                      ) : (
                        <small>Not reported</small>
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <small>
          Tinted rows differ. Missing fields reflect extraction coverage. Library metadata may include
          reviewer edits.
        </small>
      </section>
      <section className="card">
        <h2>Experimental comparability</h2>
        {data.assessments.map((a, i) => (
          <div key={i} className="rpBlock">
            <Status status={a.status} />
            <p>{a.paper_ids.map((id) => names.get(id)).join(' · ')}</p>
            <small>{a.reasons.map(pretty).join(' · ')}</small>
            {!data.outdated &&
              a.status === 'directly_comparable' &&
              a.measurements.every((v) => v && Number.isFinite(v.normalized) && v.normalized >= 0) && (
                <div role="img" aria-label="Directly comparable reported values">
                  {a.measurements.map(
                    (v, j) =>
                      v && (
                        <div key={j} className="metric">
                          <small>
                            {names.get(a.paper_ids[j])} · {v.metric} · {v.normalized}
                            {v.normalized_unit}
                          </small>
                          <progress
                            value={v.normalized}
                            max={
                              v.normalized_unit === '%'
                                ? 100
                                : Math.max(1, ...a.measurements.map((x) => x!.normalized))
                            }
                          />
                        </div>
                      ),
                  )}
                </div>
              )}
          </div>
        ))}
      </section>
      <section className="card">
        <h2>Potential conflicts ({data.conflicts.length})</h2>
        <p className="muted">Differences require review. No independent verification has been performed.</p>
        {data.conflicts.map((c, i) => (
          <div key={i} className="rpBlock">
            <Status status={c.category} />
            <h3>{c.issue}</h3>
            {c.supporting_evidence.map((e, k) => (
              <p key={k}>
                {c.claims[k]} <Source item={e} />
              </p>
            ))}
            <small>{c.possible_explanations.map(pretty).join(' · ')}</small>
          </div>
        ))}
      </section>
    </div>
  )
}

export function Comparisons() {
  const { api, project, perform, busy, go } = useLab(),
    w = project!.id
  const [id, select] = useState(''),
    [title, name] = useState(''),
    [ids, set] = useState<number[]>(useLab().intent?.papers || []),
    [cats, pick] = useState(categories)
  const list = useData<List<Study>>('/comparisons?workspace_id=' + w + '&limit=100')
  const result = useData<Comparison>('/comparisons/' + id, undefined, !!id)
  function choose(x?: Study) {
    select(x?.id || '')
    set(x?.paper_ids || [])
    name(x?.title || '')
    pick(x?.categories.length ? x.categories : categories)
  }
  function run() {
    perform(async () => {
      const body = {
        title: title.trim() || 'Comparison ' + ((list.data?.total || 0) + 1),
        paper_ids: ids,
        categories: cats,
      }
      const saved: Study = await api(
        '/v1/comparisons' + (id ? '/' + id : ''),
        id ? write('PATCH', body) : write('POST', { ...body, workspace_id: w }),
      )
      choose(saved)
      await api('/v1/comparisons/' + saved.id + '/run', write('POST'))
    })
  }
  return (
    <div className="research splitResearch">
      <aside className="card">
        <label>
          Saved comparisons
          <select value={id} onChange={(e) => choose(list.data?.items.find((x) => x.id === e.target.value))}>
            <option value="">New comparison</option>
            {list.data?.items?.map((x) => (
              <option value={x.id} key={x.id}>
                {x.title}
              </option>
            ))}
          </select>
        </label>
        <label>
          Comparison name
          <input
            value={title}
            maxLength={160}
            placeholder="Enter a title"
            onChange={(e) => name(e.target.value)}
          />
        </label>
        <Picker ids={ids} set={set} />
        <h3>Categories</h3>
        {categories.map((k) => (
          <label className="check" key={k}>
            <input type="checkbox" checked={cats.includes(k)} onChange={() => pick(toggle(cats, k))} />
            {k}
          </label>
        ))}
        <button className="wide" disabled={busy || ids.length < 2 || !cats.length} onClick={run}>
          {id ? 'Regenerate comparison' : 'Generate comparison'}
        </button>
        {id && (
          <>
            <button className="secondary wide" onClick={() => go('Research Gaps')}>
              Research gaps
            </button>
            <button
              className="textButton"
              onClick={() => {
                if (confirm('Delete this saved comparison?'))
                  perform(async () => {
                    await api('/v1/comparisons/' + id, write('DELETE'))
                    choose()
                  })
              }}
            >
              Delete comparison
            </button>
          </>
        )}
      </aside>
      <div className="rpMain">
        <Loading query={list} />
        {id && <Loading query={result} />}
        {id && result.data?.generated ? (
          <Matrix data={result.data} />
        ) : (
          <section className="card empty">
            <h2>Compare reported methods and results</h2>
            <p className="muted">
              Choose two to ten indexed papers. Each extracted value links back to its source.
            </p>
          </section>
        )}
      </div>
    </div>
  )
}

type Gap = {
  id: string
  title: string
  basis: string
  description: string
  category: string
  review_status: string
  supporting_evidence: Evidence[]
  evidence_strength: string
  estimated_feasibility: string
  suggested_investigation: string
  required_resources: string[]
  affected_papers: number[]
  limitations: string[]
  saved: boolean
}
function GapCard({ g }: { g: Gap }) {
  const { api, perform, busy, go } = useLab()
  const [editing, edit] = useState(false),
    [description, set] = useState(g.description)
  function update(body: object, review = false) {
    perform(async () => {
      await api(
        '/v1/research-gaps/' + g.id + (review ? '/review' : ''),
        write(review ? 'POST' : 'PATCH', body),
      )
      edit(false)
    })
  }
  return (
    <article className="card opportunity">
      <div className="sectionHead">
        <p className="eyebrow">
          {pretty(g.category)} · {pretty(g.basis)}
        </p>
        <Status status={g.review_status} />
      </div>
      <h2>{g.title}</h2>
      <div className="row">
        <button
          className="textButton"
          onClick={() =>
            go('Hypothesis Lab', {
              papers: g.affected_papers,
              question: g.suggested_investigation,
              gap: g.id,
            })
          }
        >
          Develop hypothesis
        </button>
        <button
          className="textButton"
          onClick={() =>
            go('Experiment Studio', { papers: g.affected_papers, question: g.suggested_investigation })
          }
        >
          Propose experiment
        </button>
      </div>
      {editing ? (
        <label>
          Description
          <textarea rows={4} value={description} maxLength={3000} onChange={(e) => set(e.target.value)} />
        </label>
      ) : (
        <p>{g.description}</p>
      )}
      <small>
        {g.affected_papers.length} supporting papers · {g.evidence_strength} evidence ·{' '}
        {g.estimated_feasibility} feasibility
      </small>
      <details>
        <summary>Investigation and evidence</summary>
        <h3>Suggested direction</h3>
        <p>{g.suggested_investigation}</p>
        <small>Resources · {g.required_resources.join(', ')}</small>
        <p>{g.limitations.join(' ')}</p>
        {g.supporting_evidence.map((e) => (
          <Source item={e} key={e.chunk_id} />
        ))}
      </details>
      <div className="row">
        <button disabled={busy} onClick={() => update({ status: 'accepted' }, true)}>
          Accept suggestion
        </button>
        <button className="secondary" disabled={busy} onClick={() => update({ status: 'rejected' }, true)}>
          Reject
        </button>
        <button
          disabled={busy || (editing && description.trim().length < 5)}
          className="secondary"
          onClick={() => (editing ? update({ description }) : edit(true))}
        >
          {editing ? 'Save edit' : 'Edit'}
        </button>
        <button disabled={busy} className="textButton" onClick={() => update({ saved: !g.saved })}>
          {g.saved ? 'Unsave' : 'Save opportunity'}
        </button>
      </div>
    </article>
  )
}

export function Gaps() {
  const [term, find] = useState('')
  const { api, project, perform, busy } = useLab()
  const [ids, set] = useState<number[]>(useLab().intent?.papers || []),
    [category, cat] = useState(''),
    [strength, level] = useState(''),
    [saved, save] = useState(false),
    [offset, page] = useState(0),
    [analysis, select] = useState(''),
    [status, review] = useState('')
  const root = '/research-gaps'
  const params = new URLSearchParams({
    workspace_id: String(project!.id),
    category,
    strength,
    saved: String(saved),
    analysis_id: analysis,
    status,
    offset: String(offset),
  }).toString()
  const list = useData<List<Gap>>(root + '?limit=12&' + params)
  function filters(label: string, value: string, update: (v: string) => void, values: string[]) {
    return (
      <label>
        {label}
        <select
          value={value}
          onChange={(e) => {
            update(e.target.value)
            page(0)
          }}
        >
          <option value="">All</option>
          {values.map((k) => (
            <option key={k} value={k}>
              {pretty(k)}
            </option>
          ))}
        </select>
      </label>
    )
  }
  return (
    <div className="research splitResearch">
      <aside className="card">
        <Picker ids={ids} set={set} />
        <button
          className="wide"
          disabled={ids.length < 2 || busy}
          onClick={() =>
            perform(async () => {
              const result = await api(
                '/v1' + root + '/analyze',
                write('POST', { paper_ids: ids, workspace_id: project!.id }),
              )
              select(result.id)
              page(0)
              cat('')
              level('')
              review('')
              save(false)
            })
          }
        >
          Analyze gaps
        </button>
        {analysis && (
          <button
            className="textButton"
            onClick={() => {
              select('')
              page(0)
            }}
          >
            Show all analyses
          </button>
        )}
        {filters('Gap category', category, cat, [
          'dataset',
          'methodology',
          'evaluation',
          'reproducibility',
          'generalizability',
          'contradictory_evidence',
        ])}
        {filters('Evidence strength', strength, level, ['limited', 'moderate'])}
        {filters('Review', status, review, ['pending', 'accepted', 'rejected'])}
        <label className="check">
          <input
            type="checkbox"
            checked={saved}
            onChange={() => {
              save(!saved)
              page(0)
            }}
          />
          Saved only
        </label>
      </aside>
      <div className="viewStack rpMain">
        <section className="card">
          <div className="sectionHead">
            <h2>
              {list.data?.total || 0} gap {list.data?.total === 1 ? 'candidate' : 'candidates'}
            </h2>
            <Exports url={root + '/export?' + params} />
          </div>
          <p className="muted">Scoped to selected papers. Novelty has not been independently verified.</p>
          <input
            type="search"
            aria-label="Search this page of gaps"
            placeholder="Search this page of gaps"
            value={term}
            onChange={(e) => find(e.target.value)}
          />
          <Loading query={list} />
          {!list.data?.total && <p>Select at least two indexed papers or adjust the filters.</p>}
        </section>
        {list.data?.items
          ?.filter((g) =>
            [
              g.title,
              g.description,
              g.suggested_investigation,
              ...g.supporting_evidence.map((e) => e.evidence_text),
            ]
              .join(' ')
              .toLowerCase()
              .includes(term.toLowerCase()),
          )
          .map((g) => (
            <GapCard g={g} key={g.id} />
          ))}
        <Pager total={list.data?.total || 0} offset={offset} set={page} />
      </div>
    </div>
  )
}
