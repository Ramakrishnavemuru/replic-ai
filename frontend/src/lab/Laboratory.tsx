import { Distribution } from './Visuals'
import { useState, useEffect } from 'react'
import { useData, useLab, Status, Loading, pretty, write, Pager, type Paper, type List } from './context'
import { Exports } from './Research'
import { Studio, History, Reports } from './Experiments'
import './laboratory.css'

export type Dataset = {
  id: string
  name: string
  version: number
  rows: number
  features: number
  format: string
  status: string
  warnings: number
  paper_id: number
  task_type: string
  target_column: string
  sha256: string
  archived: boolean
  source: { provider: string; version: string }
}
export type Warning = {
  title: string
  columns: string[]
  severity: string
  basis: string
  evidence: string
  recommendation: string
}
export type Profile = {
  rows: number
  features: number
  duplicates: number
  missing_rows: number
  columns: Record<
    string,
    {
      type: string
      unique: number
      missing_pct: number
      missing: number
      histogram?: number[]
      edges?: number[]
      iqr_outliers?: number
      z_outliers?: number
    }
  >
  quality: string[]
  leakage: Warning[]
  recommendations: string[]
  distribution: { counts?: { label: string; count: number; percent: number }[]; imbalance_ratio?: number }
  correlations: Record<string, Record<string, number | null>>
}
type Claim = {
  claim_id: string
  claim_text: string
  paper_id: number
  algorithm: string
  dataset: string
  review_status: string
  source_references: { page_number: number; evidence_text: string }[]
}
type Source = {
  key: string
  provider: string
  name: string
  description: string
  match: string
  version: string
  license: string
  url: string
}
export type Scope = {
  wid: number
  did: string
  pick: (id: string, v?: number) => void
  datasets: Dataset[]
  d?: Dataset
  path: string
  query: string
  select: React.ReactNode
  claimPicker: React.ReactNode
  claim?: Claim
  paper: string
  run: string
  setRun: (id: string) => void
  report: string
  setReport: (id: string) => void
  plan: string
  setPlan: (id: string) => void
}
export const fmt = (n?: number | null) => (n == null ? '—' : Number(n.toPrecision(5)).toString())
export function Inspect({ title, data }: { title: string; data: unknown }) {
  return (
    <details>
      <summary>{title}</summary>
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </details>
  )
}
export function Values({ data }: { data: Record<string, string | number> }) {
  return (
    <div className="labValues">
      {Object.entries(data).map(([k, v]) => (
        <div key={k}>
          <small>{pretty(k)}</small>
          <strong>{v}</strong>
        </div>
      ))}
    </div>
  )
}
export function Warnings({ rows }: { rows: Warning[] }) {
  return (
    <>
      {rows.map((f, i) => (
        <div key={i} className={'labWarning ' + f.severity}>
          <Status status={f.basis} />
          <b>{f.title}</b> {f.columns.join(', ')}
          <p>
            {f.evidence}. {f.recommendation}
          </p>
        </div>
      ))}
    </>
  )
}
function Summary() {
  const q = useData<Record<string, number>>('/lab/stats')
  return (
    <section className="lab3 card">
      <h2>Reproduction lab</h2>
      <Loading query={q} />
      {q.data && <Values data={q.data} />}
    </section>
  )
}
export default function Laboratory({ page }: { page: string }) {
  return page === 'Dashboard' ? <Summary /> : <ProjectLab page={page} />
}
function ProjectLab({ page }: { page: string }) {
  const { project } = useLab(),
    wid = project!.id
  const [data, setData] = useState({ id: '', v: 0 }),
    [paper, setPaper] = useState(''),
    [cid, setClaim] = useState(''),
    [run, setRun] = useState(''),
    [report, setReport] = useState(''),
    [plan, setPlan] = useState('')
  const { intent } = useLab()
  useEffect(() => {
    if (intent?.papers?.length) {
      setPaper(String(intent.papers[0]))
      setClaim(intent.claim || '')
      setPlan('')
    }
    if (intent?.dataset) setData({ id: intent.dataset, v: 0 })
    if (intent?.run) setRun(intent.run)
    if (intent?.plan) setPlan(intent.plan)
  }, [intent])
  const pick = (id: string, v = 0) => setData({ id, v })
  const list = useData<List<Dataset>>('/datasets?limit=100&workspace_id=' + wid),
    datasets = list.data?.items || []
  const did = datasets.find((x) => x.id === data.id)?.id || datasets[0]?.id || '',
    path = '/datasets/' + did
  const versions = useData<Dataset[]>(path + '/versions', undefined, !!did)
  const d = versions.data?.find((v) => v.version === data.v) || versions.data?.[0]
  const query = '?version_number=' + d?.version
  const selecting = page === 'Experiment Studio' || page === 'Dataset Library'
  const papers = useData<List<Paper>>('/workspaces/' + wid + '/papers?limit=100', undefined, selecting)
  const claims = useData<List<Claim>>(
    '/papers/' + paper + '/claims?testable=true&limit=100',
    undefined,
    !!paper,
  )
  const claim = claims.data?.items?.find((c) => c.claim_id === cid)
  const claimPicker = (
    <>
      <Loading query={papers} />
      {paper && <Loading query={claims} />}
      <div className="labGrid">
        <label>
          Source paper
          <select
            value={paper}
            onChange={(e) => {
              setPaper(e.target.value)
              setClaim('')
            }}
          >
            <option value="">Choose a paper</option>
            {papers.data?.items?.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title}
              </option>
            ))}
          </select>
        </label>
        <label>
          Testable claim
          <select disabled={!paper} value={cid} onChange={(e) => setClaim(e.target.value)}>
            <option value="">Choose a claim</option>
            {claims.data?.items
              .filter((c) => c.review_status !== 'rejected')
              .map((c) => (
                <option key={c.claim_id} value={c.claim_id}>
                  {c.claim_text}
                </option>
              ))}
          </select>
        </label>
      </div>
      {paper && claims.data?.total === 0 && (
        <p>No testable claims found. Check paper processing and extraction.</p>
      )}
      {claim && (
        <blockquote>
          {claim.claim_text}
          <p>
            {claim.dataset || 'Dataset unreported'} · {claim.algorithm || 'Algorithm unreported'} · Review{' '}
            {claim.review_status}
          </p>
          {claim.source_references.map((e) => (
            <small key={e.evidence_text}>
              Page {e.page_number} · {e.evidence_text}
            </small>
          ))}
        </blockquote>
      )}
    </>
  )
  const select = (
    <>
      <div className="labGrid">
        <label>
          Dataset
          <select value={did} onChange={(e) => pick(e.target.value)}>
            {datasets.map((x) => (
              <option key={x.id} value={x.id}>
                {x.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Data version
          <select value={d?.version || ''} onChange={(e) => pick(did, +e.target.value)}>
            {versions.data?.map((v) => (
              <option key={v.version} value={v.version}>
                v{v.version} · {v.source.provider} · {v.rows} rows
              </option>
            ))}
          </select>
        </label>
      </div>
      {!did && <p>Register a dataset in Dataset Library to continue.</p>}
      {d && (
        <small>
          {d.task_type} · {d.target_column || 'No target'} · SHA-256 {d.sha256}
        </small>
      )}
    </>
  )
  const scope = {
    wid,
    did,
    pick,
    datasets,
    d,
    path,
    query,
    select,
    claimPicker,
    claim,
    paper,
    run,
    setRun,
    report,
    setReport,
    plan,
    setPlan,
  }
  return (
    <div className="lab3 viewStack">
      <Loading query={list} />
      {page === 'Dataset Library' ? (
        <DataLibrary {...scope} />
      ) : page === 'Dataset Intelligence' ? (
        <>
          <section className="card">{select}</section>
          {d && <Intelligence key={path + query} {...scope} />}
        </>
      ) : page === 'Experiment Studio' ? (
        <Studio {...scope} />
      ) : page === 'Experiment History' ? (
        <History {...scope} />
      ) : (
        <Reports {...scope} />
      )}
    </div>
  )
}

function DataLibrary({ wid, claimPicker, claim, paper, datasets, pick }: Scope) {
  const { perform, go, api, busy } = useLab()
  const [q, search] = useState(''),
    [archive, toggle] = useState(false),
    [offset, move] = useState(0),
    [source, choose] = useState(''),
    [mode, change] = useState('upload')
  const sources = useData<{ items: Source[] }>(
    '/datasets/sources?workspace_id=' + wid + (claim ? '&claim_id=' + claim.claim_id : ''),
    undefined,
    mode === 'import',
  )
  const selected = sources.data?.items.find((x) => x.key === source)
  const list = useData<List<Dataset>>(
    '/datasets?workspace_id=' +
      wid +
      '&archived=' +
      archive +
      '&limit=12&offset=' +
      offset +
      '&q=' +
      encodeURIComponent(q),
  )
  function done(d: Dataset) {
    pick(d.id, d.version)
    go('Dataset Intelligence')
  }
  return (
    <>
      <section className="card">
        <div className="sectionHead">
          <h2>Register a dataset</h2>
          <div className="row">
            {['upload', 'import'].map((m) => (
              <button key={m} className={mode === m ? '' : 'secondary'} onClick={() => change(m)}>
                {m === 'upload' ? 'Local file' : 'Public catalog'}
              </button>
            ))}
          </div>
        </div>
        {claimPicker}
        {mode === 'upload' ? (
          <form
            onSubmit={(e) => {
              e.preventDefault()
              const body = new FormData(e.currentTarget)
              body.set('workspace_id', String(wid))
              if (paper) body.set('paper_id', paper)
              if (claim) body.set('claim_id', claim.claim_id)
              perform(async () => done(await api('/v1/datasets/upload', { method: 'POST', body })))
            }}
          >
            <div className="labGrid">
              <label>
                Dataset name
                <input name="name" placeholder="Defaults to filename" />
              </label>
              <label>
                Task
                <select name="task_type">
                  <option>classification</option>
                  <option>regression</option>
                  <option>clustering</option>
                </select>
              </label>
              <label>
                Target column
                <input name="target_column" placeholder="Optional for clustering" />
              </label>
            </div>
            <details>
              <summary>Version and provenance</summary>
              <div className="labGrid">
                <label>
                  Save as
                  <select name="dataset_id">
                    <option value="">New dataset</option>
                    {datasets.map((v) => (
                      <option key={v.id} value={v.id}>
                        New version of {v.name}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Source version
                  <input name="source_version" />
                </label>
                <label>
                  License
                  <input name="license" />
                </label>
                <label>
                  Description
                  <input name="description" />
                </label>
              </div>
            </details>
            <div className="uploadZone">
              <label>
                Choose tabular file
                <input required name="file" type="file" accept=".csv,.tsv,.json,.jsonl,.parquet" />
              </label>
              <button disabled={busy}>Upload and analyze</button>
            </div>
          </form>
        ) : (
          <>
            <Loading query={sources} />
            <label>
              Review candidate datasets
              <select value={source} onChange={(e) => choose(e.target.value)}>
                <option value="">Choose a source</option>
                {sources.data?.items.map((v) => (
                  <option key={v.key} value={v.key}>
                    {v.name} · {v.provider} · {v.version} · {v.match}
                  </option>
                ))}
              </select>
            </label>
            {selected && (
              <>
                <p>{selected.description}</p>
                <p>
                  <a href={selected.url} target="_blank" rel="noreferrer">
                    {selected.license}
                  </a>{' '}
                  · Confirm version and usage rights before import. Similar names alone cannot establish
                  identity.
                </p>
                <button
                  disabled={busy}
                  onClick={() =>
                    perform(async () =>
                      done(
                        await api(
                          '/v1/datasets/import',
                          write('POST', {
                            workspace_id: wid,
                            paper_id: Number(paper) || null,
                            claim_id: claim?.claim_id,
                            key: source,
                            terms_reviewed: true,
                          }),
                        ),
                      ),
                    )
                  }
                >
                  I reviewed the terms · Import
                </button>
              </>
            )}
          </>
        )}
      </section>
      <section className="card">
        <div className="sectionHead">
          <h2>Workspace datasets</h2>
          <div className="row">
            <input
              aria-label="Find datasets"
              placeholder="Search by name"
              value={q}
              onChange={(e) => {
                search(e.target.value)
                move(0)
              }}
            />
            <button
              className="secondary"
              onClick={() => {
                toggle(!archive)
                move(0)
              }}
            >
              {archive ? 'Active' : 'Archived'}
            </button>
          </div>
        </div>
        <Loading query={list} />
        {list.data?.total === 0 && <p className="muted">No matching datasets.</p>}
        {list.data?.items.map((d) => (
          <div key={d.id} className="labLine">
            <div>
              <strong>
                {d.name} · v{d.version}
              </strong>
              <p>
                {d.paper_id ? 'Paper #' + d.paper_id : 'Unlinked'} · {d.format.toUpperCase()} · {d.rows}{' '}
                records · {d.features} features · {d.warnings} warnings
              </p>
            </div>
            <div className="row">
              <Status status={d.status} />
              {!archive && <button onClick={() => done(d)}>Inspect</button>}
              <button
                className="secondary"
                onClick={() =>
                  perform(() => api('/v1/datasets/' + d.id, write('PATCH', { archived: !archive })))
                }
              >
                {archive ? 'Restore' : 'Archive'}
              </button>
              {archive && (
                <button
                  className="danger"
                  onClick={() => {
                    if (confirm('Permanently delete all unused versions of ' + d.name + '?'))
                      perform(() => api('/v1/datasets/' + d.id, write('DELETE')))
                  }}
                >
                  Delete
                </button>
              )}
            </div>
          </div>
        ))}
        <Pager total={list.data?.total || 0} offset={offset} set={move} />
      </section>
    </>
  )
}

function Bars({ rows, scale }: { rows: [string, number][]; scale: number }) {
  return (
    <div className="labBars">
      {rows.map(([k, n]) => (
        <div key={k}>
          <span>{k}</span>
          <meter min={0} max={Math.max(scale, 1)} value={n} />
          <b>{fmt(n)}</b>
        </div>
      ))}
    </div>
  )
}
export function Intelligence(scope: Scope) {
  const { path, query, d, pick } = scope
  const { go, api, perform } = useLab()
  const [col, choose] = useState(''),
    [filter, set] = useState(''),
    [offset, move] = useState(0)
  const stats = useData<Profile>(path + '/profile' + query),
    p = stats.data
  const preview = useData<{ columns: string[]; rows: unknown[][]; total: number }>(
    path + '/preview' + query + '&limit=12&offset=' + offset,
  )
  if (!p || !d) return <Loading query={stats} />
  const keys = Object.keys(p.columns),
    key = col || keys[0],
    c = p.columns[key],
    numeric = Object.keys(p.correlations)
      .filter((k) => k.toLowerCase().includes(filter.toLowerCase()))
      .slice(0, 25)
  return (
    <>
      <section className="card">
        <div className="sectionHead">
          <h2>Quality overview</h2>
          <Exports url={path + '/reports' + query} />
        </div>
        <Values
          data={{
            records: p.rows,
            features: p.features,
            rows_with_gaps: p.missing_rows,
            duplicate_rows: p.duplicates,
          }}
        />
        <div className="labGrid">
          <div>
            <h3>Duplicate records</h3>
            <Distribution
              entries={[
                ['Unique rows', p.rows - p.duplicates],
                ['Duplicates', p.duplicates],
              ]}
              label="Duplicate rows"
            />
          </div>
          <div>
            <h3>Missing values · %</h3>
            <Distribution
              label="Missing fields"
              entries={[
                ['Complete', p.rows - p.missing_rows],
                ['Incomplete', p.missing_rows],
              ]}
            />
            <Bars
              rows={keys.filter((k) => p.columns[k].missing).map((k) => [k, p.columns[k].missing_pct])}
              scale={100}
            />
            {!p.missing_rows && <small>No missing values detected.</small>}
          </div>
          {p.distribution.counts && (
            <div>
              <h3>Class distribution · %</h3>
              <Distribution
                label="Class counts"
                entries={p.distribution.counts.map((x) => [x.label, x.count])}
              />
              <Bars rows={p.distribution.counts.map((x) => [x.label, x.percent])} scale={100} />
              <small>Imbalance ratio {fmt(p.distribution.imbalance_ratio)}</small>
            </div>
          )}
        </div>
        <div className="leakPanel">
          <div className="sectionHead">
            <h3>Quality and leakage review</h3>
            <Status status={p.leakage.length + ' findings'} />
          </div>
          <small>
            Check the feature list and partition overlap before training. Split-specific checks are available
            in the studio.
          </small>
          {p.quality.map((k) => (
            <p key={k}>{k}</p>
          ))}
          <Warnings rows={p.leakage} />
          {p.recommendations.map((r) => (
            <p className="muted" key={r}>
              {r}
            </p>
          ))}
        </div>
        <details>
          <summary>Derive a new version</summary>
          <form
            onSubmit={(e) => {
              e.preventDefault()
              const f = new FormData(e.currentTarget)
              perform(async () => {
                const v = await api(
                  '/v1' + path + '/preprocess' + query,
                  write('POST', {
                    remove_duplicates: f.has('dedupe'),
                    drop_columns: f.getAll('remove'),
                    drop_missing: f.getAll('fill'),
                    task_type: f.get('task'),
                  }),
                )
                pick(v.id, v.version)
              })
            }}
          >
            <div className="labGrid">
              <label>
                Drop columns
                <select multiple name="remove">
                  {keys
                    .filter((k) => k !== d.target_column)
                    .map((k) => (
                      <option key={k}>{k}</option>
                    ))}
                </select>
              </label>
              <label>
                Drop rows missing
                <select multiple name="fill">
                  {keys.map((k) => (
                    <option key={k}>{k}</option>
                  ))}
                </select>
              </label>
              <label>
                Task
                <select name="task" defaultValue={d.task_type}>
                  <option>classification</option>
                  <option>regression</option>
                  <option>clustering</option>
                </select>
              </label>
            </div>
            <label>
              <input type="checkbox" name="dedupe" />
              Remove duplicate rows
            </label>
            <button>Create derived version</button>
          </form>
        </details>
        <div className="row">
          <button onClick={() => go('Experiment Studio')}>Open studio</button>
          <a download href={'/api/v1' + path + '/download' + query}>
            Download version
          </a>
        </div>
      </section>
      <section className="card">
        <h2>Feature distributions</h2>
        <div className="featureRail">
          {keys.map((k) => (
            <button key={k} aria-pressed={key === k} onClick={() => choose(k)}>
              <b>{k}</b>
              <small>
                {p.columns[k].type} · {fmt(p.columns[k].missing_pct)}% missing
              </small>
              <small>{p.columns[k].iqr_outliers ?? '—'} IQR flags</small>
            </button>
          ))}
        </div>
        <Warnings rows={p.leakage.filter((x) => x.columns.includes(key))} />
        <label>
          Column
          <select value={key} onChange={(e) => choose(e.target.value)}>
            {keys.map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
        </label>
        <Values
          data={{
            type: c.type,
            unique: c.unique,
            missing: c.missing,
            IQR_outliers: c.iqr_outliers ?? '—',
            Z_outliers: c.z_outliers ?? '—',
          }}
        />
        {c.histogram && (
          <>
            <div role="group" aria-label="Histogram" className="labHist">
              {c.histogram.map((n, i) => (
                <div
                  key={i}
                  role="img"
                  tabIndex={0}
                  aria-label={n + ' observations, ' + fmt(c.edges?.[i]) + ' to ' + fmt(c.edges?.[i + 1])}
                  title={fmt(c.edges?.[i]) + ' to ' + fmt(c.edges?.[i + 1])}
                  style={{ height: (100 * n) / Math.max(1, ...c.histogram!) + '%' }}
                >
                  {n}
                </div>
              ))}
            </div>
            <div className="sectionHead">
              <small>{fmt(c.edges?.[0])}</small>
              <small>{fmt(c.edges?.at(-1))}</small>
            </div>
            <Bars
              scale={p.rows}
              rows={[
                ['IQR flags', c.iqr_outliers || 0],
                ['Z-score flags', c.z_outliers || 0],
              ]}
            />
          </>
        )}
        <Inspect title="Column statistics" data={c} />
        <h3>Pearson correlations</h3>
        <input
          aria-label="Filter heatmap"
          placeholder="Filter columns · up to 25"
          value={filter}
          onChange={(e) => set(e.target.value)}
        />
        <div className="tableWrap" role="region" aria-label="Pearson correlations" tabIndex={0}>
          <table className="labHeat">
            <thead>
              <tr>
                <th>Feature</th>
                {numeric.map((k, i) => (
                  <th title={k} key={k}>
                    {i + 1}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {numeric.map((k, i) => (
                <tr key={k}>
                  <th>
                    <button className="textButton" onClick={() => choose(k)}>
                      {i + 1} · {k}
                    </button>
                  </th>
                  {numeric.map((j) => {
                    const v = p.correlations[k][j]
                    return (
                      <td
                        key={j}
                        title={k + ' × ' + j}
                        style={{
                          backgroundColor:
                            'rgba(' +
                            (v && v < 0 ? '206,119,65' : '54,144,189') +
                            ',' +
                            Math.abs(v || 0) * 0.55 +
                            ')',
                        }}
                      >
                        {v?.toFixed(2) ?? '—'}
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section className="card">
        <h2>Data preview</h2>
        <Loading query={preview} />
        <div className="tableWrap" role="region" aria-label="Data preview" tabIndex={0}>
          <table>
            <thead>
              <tr>
                {preview.data?.columns.map((k) => (
                  <th key={k}>{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {preview.data?.rows.map((r, i) => (
                <tr key={i}>
                  {r.map((v, j) => (
                    <td key={j}>{String(v ?? '—')}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <Pager total={p.rows} offset={offset} set={move} />
      </section>
    </>
  )
}
