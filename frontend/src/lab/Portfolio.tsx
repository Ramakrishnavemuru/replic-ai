import { ContextTabs, Journey } from './CommandCenter'
import { Evaluations } from './StudiesArchive'
import { useDebounced } from './context'
import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import {
  Activity,
  Archive,
  ArrowUpRight,
  ChartColumn,
  BookOpenCheck,
  FileDown,
  Gauge,
  GitBranch,
  Layers,
  ScrollText,
} from 'lucide-react'
import { useLab, useData, Loading, Pager, Status, pretty, type List, type Route } from './context'
import './portfolio.css'

type Mode = 'dashboard' | 'operations' | 'evaluation' | 'workspace' | 'reports'
type RecordItem = {
  title: string
  key: string
  kind: string
  at: string
  status: string
  paper_id: number | null
  workspace_id: number
}
type Claim = {
  claim_text: string
  claim_id: string
  paper_id: number
  source_references: { page_number: number; evidence_text: string }[]
}
export type Overview = {
  stats: Record<string, number> & {
    workflows: Record<string, number>
    optimization: Record<string, number>
    ingestion: Record<string, number>
  }
  services: Record<string, string | null>
  events: { agent: string; summary: string; status: string; at: string; workspace_id: number }[]
  runs: {
    title: string
    status: string
    metrics: Record<string, number | null>
    at: string
    id: string
    workspace_id: number
  }[]
}
const names: Record<string, string> = {
  paper: 'Paper analysis',
  comparison: 'Paper comparison',
  dataset: 'Dataset intelligence',
  experiment: 'Experiment reproduction',
  workflow: 'Autonomous research',
  optimization: 'Optimization',
  hypothesis: 'Hypothesis',
}
const stamp = (raw: string) =>
  new Date(raw).toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
const decimal = (v?: number | null) =>
  v == null ? '—' : Number(v.toFixed(4)).toLocaleString(undefined, { maximumFractionDigits: 4 })
const totals = [
  {
    label: 'Evidence',
    icon: Layers,
    fields: [
      ['indexed', 'Indexed papers'],
      ['gaps', 'Identified gaps'],
      ['datasets', 'Registered datasets'],
      ['analyzed', 'Analyzed datasets'],
    ],
  },
  {
    label: 'Experiment runs',
    icon: Activity,
    fields: [
      ['runs', 'All lab runs'],
      ['running', 'Running'],
      ['completed', 'Completed'],
      ['failed', 'Failed or timed out'],
    ],
  },
  {
    label: 'Claim outcomes',
    icon: BookOpenCheck,
    fields: [
      ['reproduced', 'Reproduced'],
      ['partially_reproduced', 'Partially reproduced'],
      ['inconclusive', 'Inconclusive'],
      ['contradicted', 'Contradicted'],
    ],
  },
  {
    label: 'Autonomous research',
    icon: GitBranch,
    fields: [
      ['studies', 'Optimization studies'],
      ['hypotheses', 'Proposed hypotheses'],
      ['active', 'Active workflows'],
      ['approvals', 'Pending reviews'],
    ],
  },
]
function Signals({ data: d }: { data: Overview }) {
  return (
    <section className="card">
      <h2>
        <Gauge size={17} /> Service status
      </h2>
      <div className="signalGrid">
        {Object.entries(d.services).map(([key, value]) => (
          <div key={key}>
            <small>{pretty(key)}</small>
            <b>{value ? (key === 'last_worker' ? stamp(value) : value) : 'Not observed'}</b>
          </div>
        ))}
        <div>
          <small>Vector-ready indexes</small>
          <b>{d.stats.vectors}</b>
        </div>
        <div>
          <small>Graph-ready indexes</small>
          <b>{d.stats.graph}</b>
        </div>
      </div>
      <p className="muted">
        Index counts reflect the last completed indexing jobs. Use Settings for a live service check. Each run
        requires a fresh sandbox preflight.
      </p>
    </section>
  )
}
function OverviewPanels({ operations }: { operations: boolean }) {
  const { go, choose } = useLab()
  const q = useData<Overview>('/overview', 10000)
  const { api, perform } = useLab()
  function visit(wid: number, route: Route) {
    perform(async () => {
      const p = await api('/v1/workspaces/' + wid)
      choose(p)
      go(route)
    })
  }
  const d = q.data
  if (!d?.stats) return <Loading query={q} />
  const s = d.stats
  return (
    <div className="folio">
      {operations ? (
        <>
          <Signals data={d} />
          <section className="card">
            <h2>Processing and execution</h2>
            <div className="signalGrid">
              {Object.entries({
                'Average ingestion (ms)': s.processing_ms,
                'Mean run duration (s)': s.execution_seconds,
                'Runs sampled': s.duration_sample,
                'Queued runs': s.queued,
                Running: s.running,
                'Failed or timed out': s.failed,
              }).map(([k, v]) => (
                <div key={k}>
                  <small>{k}</small>
                  <b>{decimal(v)}</b>
                </div>
              ))}
            </div>
            <p className="muted">
              Execution time includes the latest 100 finished jobs with recorded start times. A dash means no
              measurements.
            </p>
            {(['ingestion', 'workflows', 'optimization'] as const).map((k) => (
              <div className="lineItem" key={k}>
                <strong>{pretty(k)}</strong>
                <span>
                  {Object.entries(s[k])
                    .map(([state, n]) => pretty(state) + ' ' + n)
                    .join(' · ') || 'No jobs'}
                </span>
              </div>
            ))}
          </section>
        </>
      ) : (
        <>
          <div className="sectionHead">
            <div>
              <h2>Research progress</h2>
              <small>Latest verdict per current claim · Lab runs include exploratory trials</small>
            </div>
            <button className="secondary" onClick={() => go('Operations')}>
              Service status <ArrowUpRight size={14} />
            </button>
          </div>
          <div className="statPanels">
            {totals.map(({ label, icon: Icon, fields }) => (
              <section className="card" key={label}>
                <h3>
                  <Icon size={16} />
                  {label}
                </h3>
                {fields.map(([key, text]) => (
                  <div key={key}>
                    <span>{text}</span>
                    <b>{s[key]}</b>
                  </div>
                ))}
              </section>
            ))}
          </div>
          <div className="folioAction">
            <span>
              {s.approvals
                ? s.approvals + ' workflow decisions pending across workspaces'
                : 'No workflow approvals pending'}{' '}
              · {s.queued} queued runs
            </span>
            <button className="textButton" onClick={() => go('Approval Center')}>
              Review active workspace <ArrowUpRight size={14} />
            </button>
          </div>
        </>
      )}
      <div className="homeGrid">
        <section className="card">
          <h2>Measurements across workspaces</h2>
          {d.runs.map((x) => (
            <button
              key={x.id}
              className="folioResult"
              onClick={() => visit(x.workspace_id, 'Research Reports')}
            >
              <b>{x.title}</b>
              <small>
                {stamp(x.at)} · {pretty(x.status)}
              </small>
              <span>
                {Object.entries(x.metrics)
                  .map(([k, v]) => pretty(k) + ' ' + decimal(v))
                  .join(' · ') || 'No measured result'}
              </span>
            </button>
          ))}
          {!d.runs.length && <p className="muted">Run a reviewed experiment to record measurements.</p>}
        </section>
        <section className="card">
          <h2>Agent activity</h2>
          {d.events.map((x, i) => (
            <button key={i} className="folioResult" onClick={() => visit(x.workspace_id, 'Agent Activity')}>
              <b>
                {pretty(x.agent)} · {pretty(x.summary)}
              </b>
              <small>
                {stamp(x.at)} · {pretty(x.status)}
              </small>
            </button>
          ))}
          {!d.events.length && (
            <p className="muted">Start a workflow to track decisions and tool activity.</p>
          )}
        </section>
      </div>
      {!operations && <Signals data={d} />}
    </div>
  )
}
function Exports({ item }: { item: RecordItem }) {
  const { token } = useLab()
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const url = '/api/v1/portfolio/' + item.workspace_id
  const path = url + '/reports/' + item.kind + '/' + item.key
  const [show, toggle] = useState(false)
  const [section, select] = useState('')
  const data = useData<{
    rows: string[][]
    conclusion: string
    record: { run?: { artifacts?: { name: string; size: number }[] } }
  }>(path.slice(7), undefined, show)
  async function get(fmt: string) {
    setBusy(fmt)
    setError('')
    try {
      const res = await fetch(fmt === 'zip' ? url + '/packages/' + item.key : path + '?format=' + fmt, {
        headers: token && token !== 'cookie' ? { Authorization: 'Bearer ' + token } : {},
      })
      if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail || 'Export unavailable')
      save(await res.blob(), item.kind + '-' + item.key + '.' + fmt)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Download failed')
    } finally {
      setBusy('')
    }
  }
  return (
    <>
      <div className="row folioLinks">
        <button className="secondary" onClick={() => toggle(!show)} aria-expanded={show}>
          {show ? 'Close record' : 'Inspect'}
        </button>
        {[
          'pdf',
          'markdown',
          'json',
          'csv',
          ...(item.kind === 'experiment' && item.status === 'completed' ? ['zip'] : []),
        ].map((f) => (
          <button className="textButton" disabled={!!busy} key={f} onClick={() => get(f)}>
            {busy === f ? (
              'Preparing…'
            ) : f === 'zip' ? (
              <>
                <Archive size={14} /> Run package
              </>
            ) : (
              f.toUpperCase()
            )}
          </button>
        ))}
      </div>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {show && (
        <div className="folioDetail">
          <Loading query={data} />
          {data.data && (
            <>
              <div className="sectionHead">
                <h3>{item.title}</h3>
                <button
                  className="secondary"
                  onClick={(e) => {
                    const root = e.currentTarget.closest('.folioDetail')!
                    root.classList.add('printing')
                    try {
                      window.print()
                    } finally {
                      root.classList.remove('printing')
                    }
                  }}
                >
                  Print record
                </button>
              </div>
              <p>{data.data.conclusion}</p>
              <select value={section} aria-label="Preview section" onChange={(e) => select(e.target.value)}>
                <option value="">All sections</option>
                {[...new Set(data.data.rows.map((r) => r[0]))].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
              <div className="tableWrap" role="region" aria-label="Report findings" tabIndex={0}>
                <table>
                  <thead>
                    <tr>
                      <th>Section</th>
                      <th>Item</th>
                      <th>Finding</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.data.rows
                      .filter((r) => !section || r[0] === section)
                      .map(([section, k, v], i) => (
                        <tr key={i}>
                          <td>{section}</td>
                          <td>{k}</td>
                          <td>{v}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
              {data.data.record.run?.artifacts?.map((f) => (
                <a
                  key={f.name}
                  href={'/api/v1/runs/' + item.key + '/artifacts/' + encodeURIComponent(f.name)}
                  download
                >
                  {f.name} · {f.size} bytes
                </a>
              ))}
            </>
          )}
        </div>
      )}
    </>
  )
}
function save(blob: Blob, name: string) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 10000)
}
function Timeline({ reports }: { reports: boolean }) {
  const { project, open, go, api } = useLab()
  const wid = project!.id
  const [offset, move] = useState(0),
    [kind, filter] = useState(''),
    [selected, pick] = useState(''),
    [search, update] = useState('')
  const [word, find] = useState('')
  const match = useDebounced(word.trim().toLocaleLowerCase())
  const needle = useDebounced(search)
  const overview = useData<Overview>('/overview?workspace_id=' + wid, 10000, !reports)
  const details = useData<{ topic: string; description: string; paper_count: number }>('/workspaces/' + wid)
  const claims = useData<List<Claim>>(
    '/claims?workspace_id=' + wid + '&limit=100&q=' + encodeURIComponent(needle),
  )
  const claim = claims.data?.items?.find((x) => x.claim_id === selected)
  const root =
    '/portfolio?workspace_id=' +
    wid +
    (kind ? '&kind=' + kind : '') +
    (selected ? '&claim_id=' + selected : '')
  const page = useData<List<RecordItem>>(root + '&offset=' + offset, undefined, !match)
  // The portfolio API filters by kind and claim. Fetch further pages only during a text search.
  const catalog = useQuery({
    queryKey: ['lab', root, 'catalog'],
    enabled: !!match,
    queryFn: async ({ signal }) => {
      const records: RecordItem[] = []
      for (;;) {
        const response: List<RecordItem> = await api('/v1' + root + '&limit=100&offset=' + records.length, {
          signal,
        })
        if (!Array.isArray(response.items)) throw new Error('The catalog is unavailable.')
        records.push(...response.items)
        if (response.items.length < 100 || records.length >= response.total) break
      }
      return records
    },
  })
  const matches = catalog.data?.filter((r) =>
    [r.title, r.status, r.key, names[r.kind]].join(' ').toLocaleLowerCase().includes(match),
  )
  const query = match
    ? {
        ...catalog,
        data: matches ? { items: matches.slice(offset, offset + 12), total: matches.length } : undefined,
      }
    : page
  return (
    <div className="folio">
      {!reports && (
        <section className="card">
          <p className="eyebrow">WORKSPACE OBJECTIVE</p>
          <h2>{details.data?.topic || project!.name}</h2>
          <p>{details.data?.description || 'Edit this workspace to add an objective and scope.'}</p>
          <Loading query={details} />
          <ContextTabs />
          {overview.data?.stats && (
            <>
              <Journey s={overview.data.stats} papers={details.data?.paper_count || 0} />
              <div className="row">
                <button className="secondary" onClick={() => go('Agent Activity')}>
                  {overview.data.stats.active} active workflows
                </button>
                <button className="secondary" onClick={() => go('Approval Center')}>
                  {overview.data.stats.approvals} pending decisions
                </button>
                <button onClick={() => go('Experiment Studio')}>Plan an experiment</button>
              </div>
            </>
          )}
        </section>
      )}
      <section className="card">
        <h2>
          <ScrollText size={18} />
          {reports ? 'Scientific reports' : 'Research timeline'}
        </h2>
        <p className="muted">
          Newest first · {query.data?.total ?? '…'} records. Filter by claim to follow its source, linked
          datasets, comparisons and executions.
        </p>
        <label>
          Search records
          <input
            value={word}
            placeholder="Title, category, status or record ID"
            type="search"
            onChange={(e) => {
              find(e.target.value)
              move(0)
            }}
          />
        </label>
        <div className="folioFilters">
          <label>
            Record type
            <select
              value={kind}
              onChange={(e) => {
                filter(e.target.value)
                move(0)
              }}
            >
              <option value="">All records</option>
              {Object.entries(names).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <label>
            Find claims
            <input
              type="search"
              maxLength={250}
              value={search}
              placeholder="Search by claim text"
              onChange={(e) => {
                update(e.target.value)
                pick('')
                move(0)
              }}
            />
          </label>
          <label>
            Trace a claim
            <select
              value={selected}
              onChange={(e) => {
                pick(e.target.value)
                move(0)
              }}
            >
              <option value="">All claims</option>
              {claims.data?.items?.map((c) => (
                <option key={c.claim_id} value={c.claim_id}>
                  {c.claim_text}
                </option>
              ))}
            </select>
          </label>
        </div>
        <Loading query={claims} />
        {(claims.data?.total || 0) > 100 && (
          <small>Showing the first 100 matches. Narrow the claim search.</small>
        )}
        {claim && (
          <blockquote>
            {claim.claim_text}
            {claim.source_references.map((ref, i) => (
              <p key={i}>
                {ref.evidence_text}{' '}
                <button className="textButton" onClick={() => open(claim.paper_id, wid, ref.page_number)}>
                  View page {ref.page_number}
                </button>
              </p>
            ))}
          </blockquote>
        )}
        <Loading query={query} />
        {query.data && !Array.isArray(query.data.items) && (
          <p className="error" role="alert">
            The research catalog returned an invalid response. Your saved reports remain available below.
          </p>
        )}
        {query.data?.items?.map((x) => (
          <article className="folioRecord" key={x.kind + x.key}>
            <div className="sectionHead">
              <div>
                <small>
                  {stamp(x.at)} · {names[x.kind]}
                </small>
                <h3>{x.title}</h3>
              </div>
              <Status status={x.status || 'saved'} />
            </div>
            <div className="row">
              <code>{x.key}</code>
              {x.kind === 'experiment' && (
                <button className="textButton" onClick={() => go('Experiment History', { run: x.key })}>
                  Open run ↗
                </button>
              )}
              {x.kind === 'workflow' && (
                <button className="textButton" onClick={() => go('Agent Activity', { workflow: x.key })}>
                  Open events ↗
                </button>
              )}
              {x.paper_id && (
                <button className="textButton" onClick={() => open(x.paper_id!, wid)}>
                  Source paper <ArrowUpRight size={13} />
                </button>
              )}
            </div>
            <Exports item={x} />
          </article>
        ))}
        {query.data?.total === 0 && <p className="muted">No records match this selection.</p>}
        <Pager total={query.data?.total || 0} offset={offset} set={move} />
      </section>
    </div>
  )
}
type Score = Record<string, number | null>
type Benchmark = {
  corpus: string
  model: string
  revision: string
  embedding: string
  reranker: string
  documents: number
  chunks: number
  k: number
  methods: Record<string, { n: number; values: Score }>
}
const captions: Record<string, string> = {
  no_retrieval: 'LLM alone',
  keyword: 'BM25',
  vector: 'Vector',
  hybrid: 'Hybrid',
  hybrid_reranked: 'Hybrid + reranker',
  graph: 'Graph + hybrid',
  automatic: 'Automatic',
}
const metrics: Record<string, string> = {
  recall: 'Recall',
  precision: 'Precision',
  mrr: 'MRR',
  ndcg: 'NDCG',
  citation_correctness: 'Citation correctness',
  evidence_coverage: 'Evidence coverage',
  quote_faithfulness: 'Quote faithfulness',
  answer_completeness: 'Source completeness',
  target_recall: 'Model answer coverage',
  retrieval_ms: 'Retrieval (ms)',
  response_ms: 'Response (ms)',
  tokens: 'Tokens',
}
function Evaluation() {
  const q = useData<Benchmark>('/evaluations/retrieval')
  const [metric, set] = useState('recall')
  if (!q.data) return <Loading query={q} />
  const d = q.data
  if (!Object.keys(d.methods || {}).length) return <section className="card">Not evaluated.</section>
  const entries = Object.entries(captions)
  const max = ['tokens', 'retrieval_ms', 'response_ms'].includes(metric)
    ? Math.max(1, ...Object.values(d.methods).map((x) => x.values[metric] || 0))
    : 1
  function exportCSV() {
    const data = [
      ['Method', 'Questions', ...Object.values(metrics)],
      ...entries.map(([k, v]) => [
        v,
        d.methods[k]?.n || 0,
        ...Object.keys(metrics).map((m) => d.methods[k]?.values[m] ?? ''),
      ]),
    ]
    save(
      new Blob([data.map((row) => row.join(',')).join('\r\n')], { type: 'text/csv' }),
      'retrieval-evaluation.csv',
    )
  }
  return (
    <div className="folio">
      <section className="card">
        <div className="sectionHead">
          <div>
            <p className="eyebrow">CONTROLLED BENCHMARK · TOP {d.k}</p>
            <h2>{d.corpus}</h2>
            <p className="muted">
              {d.documents} synthetic papers · {d.chunks} indexed passages · {d.model}
            </p>
          </div>
          <button onClick={exportCSV}>
            <FileDown size={15} /> Export CSV
          </button>
        </div>
        <label>
          Comparison metric
          <select value={metric} onChange={(e) => set(e.target.value)}>
            {Object.entries(metrics).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </label>
        <figure aria-label={metrics[metric]}>
          {entries.map(([k, v]) => {
            const item = d.methods[k]
            const n = item?.values[metric]
            return (
              <div className="scoreLine" key={k}>
                <span>
                  {v} <small>n = {item?.n || 0}</small>
                </span>
                <div>
                  <i style={{ width: (100 * (n ?? 0)) / max + '%' }} />
                </div>
                <b>{!item ? 'Not evaluated.' : n == null ? 'N/A' : decimal(n)}</b>
              </div>
            )
          })}
        </figure>
        <small>
          Retrieval and citation metrics apply to the extractive evidence pipeline. Model answer coverage
          counts expected phrases in a separate local generation pass. Timing includes generation for response
          time. No statistical superiority is inferred.
        </small>
        <details>
          <summary>Benchmark configuration</summary>
          <p>Embedding · {d.embedding}</p>
          <p>Reranker · {d.reranker}</p>
          <p>Model digest · {d.revision}</p>
        </details>
      </section>
      <section className="card">
        <h2>
          <ChartColumn size={17} /> Results by method
        </h2>
        <div className="tableWrap" role="region" aria-label="Results by method" tabIndex={0}>
          <table>
            <thead>
              <tr>
                <th>Method</th>
                <th>n</th>
                {Object.keys(metrics).map((k) => (
                  <th key={k}>{metrics[k]}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {entries.map(([k, v]) => (
                <tr key={k}>
                  <th>{v}</th>
                  <td>{d.methods[k]?.n || 0}</td>
                  {Object.keys(metrics).map((m) => (
                    <td key={m}>{decimal(d.methods[k]?.values[m])}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
export default function Portfolio({ mode }: { mode: Mode }) {
  if (mode === 'evaluation') return <Evaluations retrieval={<Evaluation />} />
  if (mode === 'operations' || mode === 'dashboard')
    return <OverviewPanels operations={mode === 'operations'} />
  return <Timeline reports={mode === 'reports'} />
}
