import { PythonSource } from './Experiments'
import { AgentMap, ToolStream, type Log } from './AgentMap'
import { Suspense, useState, useEffect } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { ArrowRight, Check, ShieldCheck, GitBranch, Clock3, Workflow } from 'lucide-react'
import { useLab, useData, pretty, write, Status, Loading, type List, type Paper } from './context'
import { Inspect, Values, fmt, type Dataset } from './Laboratory'
import { Exports } from './Research'
import { StudyPanel, Proposals, RepairPanel } from './Investigations'
import './autonomous.css'

export type Flow = {
  id: string
  objective: string
  kind: string
  stage: string
  status: string
  reason: string
  state: {
    plan: string[]
    gate_id: string | null
    active_id: string | null
    results: string[]
    evidence: string[]
  }
  used: Record<string, number>
  limits: Record<string, number>
  inputs: Record<string, unknown>
}
export type Run = {
  id: string
  status: string
  algorithm: string
  automation?: { role: string }
  name: string
  error: string
  metrics: Record<string, { value: number }>
}
type Agent = { id: string; stages: string[]; tools: string[] }
type Caps = {
  items: Agent[]
  budget: Record<string, number>
  resources: { memory_mb: number; timeout: number }
  enabled: boolean
}
type Claim = { claim_id: string; claim_text: string; review_status: string }
type Gate = {
  id: string
  flow_id: string
  digest: string
  kind: string
  agent: string
  decision?: { action: string; note: string }
  payload: {
    objective: string
    justification: string
    resources: Record<string, string | number>
    dataset: { name: string; version: number }
    details: Record<string, unknown>
    operations: {
      plan_id: string
      algorithm: string
      operation: string
      fingerprint: string
      hyperparameters: object
      validation: { valid: boolean }
    }[]
    quality?: { missing_rows: number; duplicates: number; quality: string[]; recommendations: string[] }
    warnings: { title: string; evidence: string }[]
    limitations: string[]
  }
}
type Plan = {
  fingerprint: string
  config: Record<string, unknown>
  code: string
  validation: { valid: boolean }
}
type Saved = {
  id: string
  category: string
  provenance: { artifacts: string[]; validity: string }
  content: object
  created_at: string
  updated_at: string
  expires_at: string
  review_status: string
}
export type Props = { wid: number; flow?: Flow; query: string; select: (id: string) => void }
export function useAct() {
  const { api, perform } = useLab()
  return (path: string, data?: unknown, method = 'POST', done?: (o: Flow) => void) =>
    perform(async () => {
      const value = await api('/v1' + path, write(method, data))
      done?.(value)
    })
}
const kinds = {
  investigation: 'Research investigation',
  reproduction: 'Experiment reproduction',
  discrepancy: 'Discrepancy investigation',
  optimization: 'Experiment optimization',
  hypothesis: 'Hypothesis research',
  complete: 'Complete research cycle',
}
const active = (w: Flow) => ['running', 'waiting_worker'].includes(w.status)
const stamp = (v: string) => new Date(v).toLocaleString()

export default function Autonomous({ page }: { page: string }) {
  const { project, go, intent } = useLab(),
    wid = project!.id
  const [selected, set] = useState(''),
    [creating, setCreating] = useState(page === 'Autonomous Research' && !!intent?.question)
  useEffect(() => {
    if (intent?.workflow) set(intent.workflow)
  }, [intent])
  const workflows = useData<List<Flow>>('/workflows?workspace_id=' + wid + '&limit=100', 2500)
  const flow = workflows.data?.items.find((x) => x.id === selected) || workflows.data?.items[0]
  const pending =
    workflows.data?.items.filter((w) => w.status === 'awaiting_approval' && w.state.gate_id) || []
  // A background workflow can reach a decision between the shell's overview polls.
  const client = useQueryClient()
  const pendingCount = workflows.data ? pending.length : undefined
  useEffect(() => {
    if (pendingCount !== undefined)
      void client.invalidateQueries({ queryKey: ['lab', '/overview?workspace_id=' + wid] })
  }, [client, pendingCount, wid])
  const select = (id: string) => {
    set(id)
    setCreating(false)
    go('Agent Activity')
  }
  const p = { flow, wid, query: '?workspace_id=' + wid + (flow ? '&flow_id=' + flow.id : ''), select }
  const studio = page === 'Autonomous Research',
    act = useAct()
  return (
    <div className="lab3 viewStack auto">
      <Loading query={workflows} />
      {flow && (
        <section className="card flowBar">
          <div className="flowPicker">
            <label>
              Research workflow
              <select value={flow.id} onChange={(e) => set(e.target.value)}>
                {workflows.data?.items.map((x) => (
                  <option key={x.id} value={x.id}>
                    {x.objective} · {x.id.slice(0, 6)}
                  </option>
                ))}
              </select>
            </label>
            <Status status={flow.status} />
            <span className="muted">{pretty(flow.stage)}</span>
          </div>
          <div className="row">
            {studio && (
              <button onClick={() => setCreating(!creating)}>
                {creating ? 'Close form' : 'New workflow'}
              </button>
            )}
            {page !== 'Agent Activity' && (
              <button className="secondary" onClick={() => go('Agent Activity')}>
                View activity
              </button>
            )}
            {flow.status === 'awaiting_approval' && page !== 'Approval Center' && (
              <button onClick={() => go('Approval Center')}>Review request</button>
            )}
            {flow.status === 'completed' && page !== 'Autonomous Reports' && (
              <button onClick={() => go('Autonomous Reports')}>Open research report</button>
            )}
            {[
              'draft',
              'paused',
              'running',
              'waiting_worker',
              'awaiting_approval',
              'changes_requested',
              'needs_review',
            ].includes(flow.status) && (
              <>
                {(flow.status === 'draft'
                  ? ['start']
                  : flow.status === 'paused'
                    ? ['resume']
                    : active(flow)
                      ? ['pause']
                      : []
                )
                  .concat('cancel')
                  .map((a) => (
                    <button
                      key={a}
                      className={a === 'cancel' ? 'danger' : a === 'start' ? '' : 'secondary'}
                      onClick={() => act('/workflows/' + flow.id + '/' + a)}
                    >
                      {a[0].toUpperCase() + a.slice(1)} workflow
                    </button>
                  ))}
              </>
            )}
          </div>
          {flow.reason && (
            <p role="alert" className="labWarning">
              {flow.reason}
            </p>
          )}
          {flow.status === 'paused' && (
            <p>Scheduling paused. Jobs already submitted keep their original limits.</p>
          )}
        </section>
      )}
      {studio && (!flow || creating) && <Builder {...p} />}
      {studio && flow && !creating && <Activity key={flow.id} flow={flow} />}
      {!flow &&
        !studio &&
        page !== 'Research Memory' &&
        !['Optimization Lab', 'Hypothesis Lab', 'Code Repair Lab'].includes(page) &&
        !workflows.isPending && (
          <section className="card empty">
            <Workflow />
            <h2>No workflows yet</h2>
            <button onClick={() => go('Autonomous Research')}>Plan an investigation</button>
          </section>
        )}
      {page === 'Agent Activity' && flow && <Activity key={flow.id} flow={flow} />}
      {page === 'Approval Center' && pending.length > 0 && (
        <section className="card queue">
          <div className="sectionHead">
            <h2>Workflows awaiting review</h2>
            <small>
              {pending.length} of {workflows.data?.items.length} loaded
            </small>
          </div>
          {pending.map((w) => (
            <button
              className="activityLink"
              aria-pressed={flow?.id === w.id}
              key={w.id}
              onClick={() => {
                set(w.id)
                go('Approval Center', { workflow: w.id, focus: w.state.gate_id! })
              }}
            >
              <ShieldCheck size={17} />
              <span>
                {w.objective}
                <small>Workflow · {w.id.slice(0, 8)}</small>
              </span>
              <Status status={w.stage} />
            </button>
          ))}
        </section>
      )}
      {page === 'Approval Center' && flow && (
        <Approvals key={flow.id + flow.state.gate_id + (intent?.focus || '')} {...p} />
      )}
      {page === 'Research Memory' && <Memory wid={wid} />}
      {page === 'Autonomous Reports' && flow && <Report flow={flow} />}
      {page === 'Optimization Lab' && (
        <>
          <StudyPanel {...p} />
          <details className="card" open={!flow}>
            <summary>Plan a new study</summary>
            <Builder {...p} initial="optimization" />
          </details>
        </>
      )}
      {page === 'Hypothesis Lab' && (
        <>
          <Proposals {...p} />
          <details className="card" open={!flow || !!intent?.gap}>
            <summary>Generate a new candidate</summary>
            <Builder {...p} initial="hypothesis" />
          </details>
        </>
      )}
      {page === 'Code Repair Lab' && <RepairPanel {...p} />}
    </div>
  )
}

function Builder({ wid, select, initial }: Props & { initial?: string }) {
  const { api, perform, busy, intent } = useLab()
  const caps = useData<Caps>('/system/agent-capabilities')
  const papers = useData<List<Paper>>('/workspaces/' + wid + '/papers?limit=100')
  const [kind, setKind] = useState(initial || (intent?.question ? 'hypothesis' : 'investigation')),
    [ids, pick] = useState<number[]>(intent?.papers?.slice(0, 8) || []),
    [dataset, choose] = useState(''),
    [base, setBase] = useState(''),
    [alg, setAlg] = useState('')
  const [objective, setObjective] = useState(intent?.question?.slice(0, 800) || ''),
    [error, setError] = useState('')
  const claims = useData<List<Claim>>(
    '/papers/' + ids[0] + '/claims?testable=true&limit=100',
    undefined,
    !!ids.length,
  )
  const data = useData<List<Dataset>>('/datasets?limit=100&workspace_id=' + wid)
  const versions = useData<(Dataset & { version_id: string })[]>(
    '/datasets/' + dataset + '/versions',
    undefined,
    !!dataset,
  )
  const runs = useData<List<Run>>('/runs?status=completed&limit=100&workspace_id=' + wid)
  const gaps = useData<List<{ id: string; title: string }>>('/research-gaps?limit=100&workspace_id=' + wid)
  const tune = ['complete', 'optimization'].includes(kind),
    repro = ['complete', 'reproduction'].includes(kind)
  const prior = ['discrepancy', 'optimization', 'hypothesis'].includes(kind)
  const baseline = runs.data?.items.find((r) => r.id === base)
  return (
    <form
      className="card creator"
      onSubmit={(e) => {
        e.preventDefault()
        const form = new FormData(e.currentTarget),
          read = (k: string) => String(form.get(k) || '')
        setError('')
        let settings
        try {
          settings = read('settings') ? JSON.parse(read('settings')) : null
        } catch {
          setError('Enter valid JSON for the baseline settings.')
          return
        }
        let candidates: unknown[]
        try {
          candidates = JSON.parse(read('candidates') || '[]')
          if (!Array.isArray(candidates)) throw Error()
        } catch {
          setError('Use a JSON list of candidate configurations.')
          return
        }
        if (alg)
          candidates = candidates.length
            ? candidates.map((x) => ({ algorithm: alg, ...(x as object) }))
            : [{ algorithm: alg }]
        const budget = Object.fromEntries(
          Object.keys(caps.data?.budget || {})
            .filter((k) => form.has('budget-' + k))
            .map((k) => [k, Number(read('budget-' + k))]),
        )
        const payload = {
          workspace_id: wid,
          objective,
          workflow_type: kind,
          paper_ids: ids,
          claim_id: prior && base ? null : read('claim') || null,
          baseline_id: (prior && base) || null,
          gap_id: read('gap') || null,
          dataset_version_id: read('version') || null,
          mode: read('mode'),
          depth: Number(read('depth')),
          request_key: crypto.randomUUID(),
          settings,
          use_ai: form.has('ai'),
          memory: form.has('memory'),
          reflection: form.has('reflection'),
          budget,
          discovery_provider: read('provider') || null,
          ...(tune
            ? {
                search: {
                  trials: Number(read('trials')),
                  seconds: Number(read('seconds')),
                  seed: Number(read('seed')),
                  sampler: read('sampler'),
                  metric: read('metric') || null,
                  candidates,
                },
              }
            : {}),
        }
        perform(async () => {
          const w = await api('/v1/workflows', write('POST', payload))
          select(w.id)
        }, 'Plan saved. Review the stages before starting.')
      }}
    >
      <div className="sectionHead">
        <div>
          <div className="eyebrow">01 / Research brief</div>
          <h2>What would you like to investigate?</h2>
        </div>
        <Workflow size={24} />
      </div>
      <label>
        Research objective
        <textarea
          required
          minLength={3}
          maxLength={800}
          rows={3}
          value={objective}
          onChange={(e) => setObjective(e.target.value)}
          placeholder="Compare the reported results and investigate differences in preprocessing."
        />
      </label>
      <div className="labGrid">
        <label>
          Workflow type
          <select
            value={kind}
            disabled={!!initial}
            onChange={(e) => {
              setKind(e.target.value)
              setBase('')
              setAlg('')
            }}
          >
            {Object.entries(kinds).map(([v, name]) => (
              <option key={v} value={v}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Retrieval mode
          <select name="mode">
            {['automatic', 'keyword', 'hybrid', 'graph', 'corrective', 'vector'].map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        </label>
        <label>
          Evidence depth
          <input name="depth" type="number" min={2} max={15} defaultValue={6} />
        </label>
      </div>
      <hr />
      <div className="eyebrow">02 / Sources</div>
      <Loading query={papers} />
      {prior && (
        <>
          <Loading query={runs} />
          <label>
            Completed baseline
            <select value={base} onChange={(e) => setBase(e.target.value)} required={kind !== 'hypothesis'}>
              <option value="">Select a run</option>
              {runs.data?.items
                .filter((r) => !r.automation || ['baseline', 'repair'].includes(r.automation.role))
                .map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.name} · {r.algorithm} · {r.id.slice(0, 8)}
                  </option>
                ))}
            </select>
          </label>
        </>
      )}
      <p className="muted">
        The first selection anchors the claim. Select additional papers to compare them.
        {prior && base ? ' Leave empty to use the baseline paper.' : ''}
      </p>
      <div className="sourceChoices">
        {papers.data?.items.map((p) => (
          <label key={p.id}>
            <input
              type="checkbox"
              disabled={!ids.includes(p.id) && ids.length >= 8}
              checked={ids.includes(p.id)}
              onChange={(e) => pick(e.target.checked ? [...ids, p.id] : ids.filter((i) => i !== p.id))}
            />
            {p.title}
          </label>
        ))}
        {papers.data?.total === 0 && <p>Add indexed papers in Paper Library to begin.</p>}
      </div>
      <div className="labGrid">
        {!(prior && base) && (
          <label>
            Scientific claim
            <select name="claim" required={repro} key={ids[0]}>
              <option value="">Choose a claim</option>
              {claims.data?.items
                .filter((c) => c.review_status !== 'rejected')
                .map((c) => (
                  <option value={c.claim_id} key={c.claim_id}>
                    {c.claim_text}
                  </option>
                ))}
            </select>
          </label>
        )}
        {repro && (
          <>
            <label>
              Dataset
              <select required value={dataset} onChange={(e) => choose(e.target.value)}>
                <option value="">Select data</option>
                {data.data?.items.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Frozen version
              <select name="version" required>
                {versions.data?.map((v) => (
                  <option key={v.version_id} value={v.version_id}>
                    v{v.version} · {v.rows} rows · {v.task_type}
                  </option>
                ))}
              </select>
            </label>
          </>
        )}
        {['hypothesis', 'complete'].includes(kind) && (
          <label>
            Research gap
            <select key={String(gaps.data?.items.length)} name="gap" defaultValue={intent?.gap || ''}>
              <option value="">Use retrieved evidence</option>
              {gaps.data?.items.map((g) => (
                <option key={g.id} value={g.id}>
                  {g.title}
                </option>
              ))}
            </select>
          </label>
        )}
      </div>
      {repro && (
        <details>
          <summary>Optional baseline settings</summary>
          <label>
            Experiment settings · JSON
            <textarea
              rows={5}
              name="settings"
              placeholder={
                '{"algorithm":"decision_tree","evaluation_metrics":["accuracy"],"verification_tolerance":{"accuracy":0.02}}'
              }
            />
          </label>
          <small>
            Leave blank to propose settings from the claim and dataset. Review assumptions and absolute
            tolerances before approving any run.
          </small>
        </details>
      )}
      {tune && (
        <>
          <h3>Validation search</h3>
          <div className="labGrid">
            <label>
              Candidate algorithm
              <select value={alg} onChange={(e) => setAlg(e.target.value)}>
                <option value="">Baseline adapter</option>
                {[
                  'logistic_regression',
                  'decision_tree',
                  'random_forest',
                  'knn',
                  'svm',
                  'xgboost',
                  'ridge',
                  'lasso',
                  'svr',
                  'decision_tree_regressor',
                  'kmeans',
                ].map((a) => (
                  <option key={a}>{a}</option>
                ))}
              </select>
            </label>
            <label>
              Objective metric
              <input name="metric" list="knownMetrics" placeholder="First registered metric" />
              <datalist id="knownMetrics">
                {Object.keys(baseline?.metrics || {}).map((m) => (
                  <option key={m}>{m}</option>
                ))}
              </datalist>
            </label>
            <label>
              Sampler
              <select name="sampler">
                <option>tpe</option>
                <option>grid</option>
                <option>random</option>
              </select>
            </label>
            {Object.entries({ trials: 10, seconds: 1200, seed: 42 }).map(([key, v]) => (
              <label key={key}>
                Study {key}
                <input name={key} type="number" min={key === 'seed' ? 0 : 1} defaultValue={v} />
              </label>
            ))}
          </div>
          <label>
            Candidate configurations · JSON list
            <textarea
              name="candidates"
              placeholder={
                '[{"hyperparameters":{"max_depth":3}}, {"hyperparameters":{"max_depth":6},"scaling":"robust"}]'
              }
            />
          </label>
          <small>
            Leave blank for a bounded search on the baseline algorithm. Each item can specify algorithm,
            hyperparameters, features, balance or scaling. The validation control uses a separate run.
          </small>
        </>
      )}
      <hr />
      <div className="eyebrow">03 / Permissions & limits</div>
      <Loading query={caps} />
      <div className="row">
        {['memory', 'reflection', 'ai'].map((k, i) => (
          <label key={k}>
            <input name={k} type="checkbox" defaultChecked={i < 2} />
            {['Use reviewed memory', 'Bounded reflection', 'Send objective to configured AI'][i]}
          </label>
        ))}
      </div>
      <label>
        External metadata search
        <select name="provider">
          <option value="">Local sources only</option>
          {['openalex', 'arxiv', 'crossref'].map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
      </label>
      <small>
        When enabled, the selected service receives your search objective. Keep credentials out of research
        text.
      </small>
      <details>
        <summary>Resource budgets and agent capabilities</summary>
        <div className="labGrid">
          {Object.entries(caps.data?.budget || {}).map(([k, v]) => (
            <label key={k}>
              Workflow {pretty(k)}
              <input name={'budget-' + k} type="number" defaultValue={v} readOnly={k === 'concurrent'} />
            </label>
          ))}
        </div>
        {caps.data?.items.map((x) => (
          <p key={x.id}>
            <b>{x.id}</b> · {x.stages.join(', ')}
          </p>
        ))}
      </details>
      <p className="notice">
        <ShieldCheck size={16} /> Human approval is mandatory for execution, repairs, a study, final
        evaluation and hypothesis experiments. Each job uses one CPU, {caps.data?.resources.memory_mb} MiB and
        up to {caps.data?.resources.timeout} seconds.
      </p>
      {error && <p role="alert">{error}</p>}
      <button className="actionBar" disabled={busy || (!ids.length && !base)}>
        Create research plan
      </button>
    </form>
  )
}

function RouteMap({ flow: w }: { flow: Flow }) {
  const steps = useData<
    List<{
      stage: string
      decision: { agent: string; limitations: string[]; tool_calls: string[]; next_action: string }
      duration_ms: number
    }>
  >('/workflows/' + w.id + '/tasks?limit=100', active(w) ? 2000 : undefined)
  const done = steps.data?.items || []
  return (
    <section className="card">
      <div className="sectionHead">
        <h2>
          <GitBranch size={17} /> Supervisor plan
        </h2>
        <Status status={w.kind} />
      </div>
      <p>{w.objective}</p>
      <ol className="routeMap">
        {w.state.plan.map((stage, i) => {
          const current = stage === w.stage && w.status !== 'completed',
            finished = done.some((d) => d.stage === stage)
          return (
            <li
              key={i}
              aria-current={current ? 'step' : undefined}
              className={current ? 'now' : finished ? 'done' : ''}
            >
              {finished ? <Check size={13} /> : i + 1} {pretty(stage)} <ArrowRight size={12} />
            </li>
          )
        })}
      </ol>
      <p className="muted">
        The supervisor can interrupt this plan for approval or a bounded repair. Trial and paired evaluation
        steps may repeat.
      </p>
      <Values
        data={{
          'Agent steps': (w.used.steps || 0) + ' / ' + w.limits.steps,
          Runs: (w.used.runs || 0) + ' / ' + w.limits.runs,
          Trials: (w.used.trials || 0) + ' / ' + w.limits.trials,
          Sources: w.state.evidence.length,
        }}
      />
      <Inspect title="Selected sources, settings and budgets" data={{ inputs: w.inputs, usage: w.used }} />
      <Loading query={steps} />
      {done.length > 0 && (
        <details>
          <summary>Agent decisions · {done.length}</summary>
          {done.map(({ stage, decision: d, duration_ms }, i) => (
            <div className="labLine" key={i}>
              <div>
                <strong>
                  {d.agent} · {stage}
                </strong>
                <p>{d.tool_calls.map(pretty).join(' · ')}</p>
                <small>
                  {d.limitations.join(' ')} Next · {d.next_action}
                </small>
              </div>
              <small>{duration_ms} ms</small>
            </div>
          ))}
        </details>
      )}
    </section>
  )
}
function Activity({ flow: w }: { flow: Flow }) {
  const client = useQueryClient()
  const [events, set] = useState<Log[]>([]),
    [failed, fail] = useState(false)
  const path = '/workflows/' + w.id
  const running = active(w)
  const [cursor, advance] = useState(0)
  const fallback = useData<List<Log>>(
    path + '/events?limit=100&after=' + cursor,
    running ? 3000 : undefined,
    failed,
  )
  useEffect(() => {
    const rows = fallback.data?.items
    if (!rows?.length) return
    set((old) =>
      Array.from(new Map([...old, ...rows].map((e) => [e.id, e])).values())
        .sort((a, b) => a.id - b.id)
        .slice(-600),
    )
    advance(rows.at(-1)!.id)
  }, [fallback.data])
  useEffect(() => {
    if (typeof EventSource === 'undefined') {
      fail(true)
      return
    }
    const es = new EventSource('/api/v1' + path + '/stream')
    let timer: number | undefined
    es.onopen = () => fail(false)
    es.onmessage = (e) => {
      const item = JSON.parse(e.data) as Log
      set((old) => (old.some((row) => row.id === item.id) ? old : [...old, item].slice(-600)))
      if (item.kind === 'checkpoint_saved' && !timer)
        timer = window.setTimeout(() => {
          timer = undefined
          client.invalidateQueries({ queryKey: ['lab', '/workflows/' + w.id + '/tasks?limit=100'] })
        }, 350)
    }
    es.onerror = () => {
      if (!running) es.close()
      fail(true)
    }
    return () => {
      es.close()
      window.clearTimeout(timer)
    }
  }, [path, w.id, running, client])
  const list = events
  return (
    <>
      <AgentMap flow={w} events={list} />
      <RouteMap flow={w} />
      {w.status === 'draft' && <ResourceRequest flow={w} />}
      <section className="card">
        <div className="sectionHead">
          <h2>
            <Clock3 size={17} /> Activity timeline
          </h2>
          <small>{list.length} events</small>
        </div>
        {w.state.active_id && (
          <p>
            Worker run · <code>{w.state.active_id}</code>
          </p>
        )}
        <Inspect title="Evidence references" data={w.state.evidence} />
        <ToolStream events={list} flow={w} />
        {failed && <Loading query={fallback} />}
        {!list.length && <p>No activity recorded yet.</p>}
      </section>
    </>
  )
}
function Approvals({ query, flow }: Props) {
  const gates = useData<List<Gate>>('/approvals' + query, flow && active(flow) ? 1500 : undefined)
  const [id, pick] = useState('')
  const { intent } = useLab()
  const selected =
    id ||
    gates.data?.items.find((g) => g.id === intent?.focus)?.id ||
    gates.data?.items.find((g) => g.id === flow?.state.gate_id)?.id ||
    gates.data?.items[0]?.id
  return (
    <>
      <section className="card">
        <h2>Review queue</h2>
        <Loading query={gates} />
        {gates.data?.total === 0 && <p>No approval requests for this workflow.</p>}
        {gates.data?.items.map((x) => (
          <button
            className={'paperButton ' + (x.id === selected ? 'activePaper' : '')}
            key={x.id}
            onClick={() => pick(x.id)}
          >
            {pretty(x.kind)} · {x.agent}
            <small>
              {x.decision?.action ||
                (flow?.status === 'awaiting_approval' && flow.state.gate_id === x.id
                  ? 'Pending review'
                  : 'Closed')}{' '}
              {x.decision?.note}
            </small>
          </button>
        ))}
      </section>
      {selected && <GateDetails key={selected} id={selected} flow={flow!} />}
    </>
  )
}
function GateDetails({ id, flow }: { id: string; flow: Flow }) {
  const gate = useData<Gate>('/approvals/' + id),
    g = gate.data,
    p = g?.payload
  const [plan, choose] = useState(''),
    [yes, check] = useState(false),
    [note, set] = useState('')
  const planId = plan || p?.operations[0]?.plan_id
  const code = useData<Plan>('/experiments/' + planId, undefined, !!planId)
  const { busy } = useLab(),
    act = useAct()
  if (!g || !p) return <Loading query={gate} />
  const unsafe =
    g.flow_id !== flow.id ||
    p.operations.some((o) => !o.validation?.valid) ||
    !!(
      code.data &&
      (!code.data.validation.valid ||
        p.operations.find((o) => o.plan_id === planId)?.fingerprint !== code.data.fingerprint)
    )

  return (
    <section className="card">
      <div className="eyebrow">
        {g.agent} / {pretty(g.kind)}
      </div>
      <h2>{p.objective}</h2>
      <p>{p.justification}</p>
      {p.operations.length > 0 && (
        <Values
          data={{
            Dataset: p.dataset.name,
            Version: p.dataset.version,
            CPU: p.resources.cpus,
            MiB: p.resources.memory_mb,
            'Seconds per job': p.resources.timeout,
            Network: p.resources.network,
          }}
        />
      )}
      <div className="labWarning">
        {p.quality && (
          <div>
            <b>
              {p.quality.missing_rows} incomplete rows · {p.quality.duplicates} duplicates
            </b>
            <p>{p.quality.recommendations.join(' ')}</p>
            <Inspect title="Dataset quality review" data={p.quality} />
          </div>
        )}
        {p.limitations.map((x, i) => (
          <p key={i}>{x}</p>
        ))}
        {p.warnings.map((x, i) => (
          <p key={i}>
            {x.title} · {x.evidence}
          </p>
        ))}
      </div>
      {Object.keys(p.details).length > 0 && (
        <details open>
          <summary>Registered protocol and changes</summary>
          <pre>{JSON.stringify(p.details, null, 2)}</pre>
        </details>
      )}
      {p.operations.length > 0 && (
        <>
          {' '}
          <label>
            Review operation
            <select value={planId} onChange={(e) => choose(e.target.value)}>
              {p.operations.map((x) => (
                <option value={x.plan_id} key={x.plan_id}>
                  {x.operation} · {x.algorithm} · {x.validation.valid ? 'validated' : 'invalid'}
                </option>
              ))}
            </select>
          </label>
          <Loading query={code} />
          {code.data && (
            <>
              <pre>
                {JSON.stringify(
                  {
                    parameters: code.data.config.hyperparameters,
                    features: code.data.config.features,
                    preprocessing: code.data.config.preprocessing,
                    metrics: code.data.config.evaluation_metrics,
                    tolerance: code.data.config.verification_tolerance,
                  },
                  null,
                  2,
                )}
              </pre>
              <Inspect title="Security validation" data={code.data.validation} />
              <details>
                <summary>Python source</summary>
                <Suspense fallback={<pre>{code.data.code}</pre>}>
                  <PythonSource code={code.data.code} />
                </Suspense>
              </details>
              <Inspect title="Full experiment configuration" data={code.data.config} />
              <Inspect title="Complete frozen request" data={p} />
            </>
          )}
        </>
      )}
      <small>SHA-256 · {g.digest}</small>
      {unsafe && (
        <p role="alert" className="error">
          A validation or version check failed. This request cannot be approved.
        </p>
      )}
      {g.decision && (
        <div className="selection">
          <b>{pretty(g.decision.action)}</b> · {g.decision.note}
        </div>
      )}
      {!g.decision &&
        g.flow_id === flow.id &&
        flow.state.gate_id === id &&
        flow.status === 'awaiting_approval' && (
          <>
            <label>
              Reviewer note
              <textarea value={note} onChange={(e) => set(e.target.value)} maxLength={600} />
            </label>
            <label>
              <input type="checkbox" checked={yes} onChange={(e) => check(e.target.checked)} />
              {p.operations.length
                ? 'I reviewed all ' +
                  p.operations.length +
                  ' operations, code, settings, warnings and limits.'
                : 'I reviewed the resource request, terms and applicable limits.'}
            </label>
            <div className="row">
              {['approve', 'reject', 'request-changes', 'clarify'].map((action) => (
                <button
                  key={action}
                  className={action === 'approve' ? '' : action === 'reject' ? 'danger' : 'secondary'}
                  disabled={
                    busy ||
                    (action === 'approve' && (!yes || unsafe || (p.operations.length > 0 && !code.data)))
                  }
                  onClick={() =>
                    act('/approvals/' + id + '/' + action, { digest: g.digest, reviewed: yes, note })
                  }
                >
                  {action === 'approve'
                    ? 'Approve frozen request'
                    : action === 'reject'
                      ? 'Reject'
                      : action === 'clarify'
                        ? 'Request clarification'
                        : 'Request changes'}
                </button>
              ))}
            </div>
            <small>
              Changes and clarification close this request. Start a revised workflow for another review.
            </small>
          </>
        )}
    </section>
  )
}
function Memory({ wid }: { wid: number }) {
  const list = useData<List<Saved>>('/memory?workspace_id=' + wid + '&limit=100')
  const act = useAct()
  return (
    <section className="card">
      <h2>Workspace memory</h2>
      <p>
        Only reviewed, current source references can inform later searches. Deleting a memory leaves the
        research record intact.
      </p>
      <Loading query={list} />
      {list.data?.total === 0 && <p>No saved memory.</p>}
      {list.data?.items.map((m) => (
        <article key={m.id} className="labLine">
          <div>
            <Status status={m.category} />
            <h3>
              {pretty(m.review_status)} · {stamp(m.created_at)}
            </h3>
            <small>
              Updated {stamp(m.updated_at)} · Valid until {stamp(m.expires_at)}
            </small>
            <Inspect title="Knowledge and provenance" data={{ content: m.content, sources: m.provenance }} />
          </div>
          <div className="row">
            {m.review_status !== 'accepted' && (
              <button onClick={() => act('/memory/' + m.id, { status: 'accepted' }, 'PATCH')}>Accept</button>
            )}
            <button
              className="secondary"
              onClick={() => act('/memory/' + m.id, { status: 'rejected' }, 'PATCH')}
            >
              Reject
            </button>
            <button
              className="danger"
              onClick={() => {
                if (confirm('Delete this saved memory?')) act('/memory/' + m.id, undefined, 'DELETE')
              }}
            >
              Delete
            </button>
          </div>
        </article>
      ))}
    </section>
  )
}
type Evidence = { paper_title: string; page_number: number; evidence_text: string; paper_id: number }
function Report({ flow: w }: { flow: Flow }) {
  const path = '/workflows/' + w.id + '/report'
  const q = useData<
    {
      summary: { verification: string; gap_titles: string[]; conflicts: number }
      evidence: { evidence?: Evidence[] }
      reproduction: { run: Run }[]
      limitations: string[]
      next_investigations: string[]
      hypotheses: { proposal: { title: string }; review_status: string }[]
      optimization: { results: { baseline_validation: number; best_validation: number } }[]
    } & Record<string, unknown>
  >(path, active(w) ? 4000 : undefined)
  const r = q.data,
    { open, project } = useLab()
  if (!r) return <Loading query={q} />
  return (
    <section className="card">
      <div className="sectionHead">
        <div>
          <div className="eyebrow">{w.status === 'completed' ? 'Research report' : 'Interim record'}</div>
          <h2>{w.objective}</h2>
        </div>
        <Exports url={path} />
      </div>
      <Values
        data={{
          Verification: pretty(r.summary.verification),
          Conflicts: r.summary.conflicts,
          'Research gaps': r.summary.gap_titles.length,
        }}
      />
      <h3>Reported evidence</h3>
      {r.evidence.evidence?.map((e, i) => (
        <blockquote key={i}>
          <p>{e.evidence_text.slice(0, 500)}</p>
          <button className="textButton" onClick={() => open(e.paper_id, project!.id, e.page_number)}>
            {e.paper_title} · p. {e.page_number}
          </button>
        </blockquote>
      ))}
      <h3>Reproduction measurements</h3>
      {!r.reproduction.length && <p>No reproduction run recorded.</p>}
      {r.reproduction.map(({ run }) => (
        <div key={run.id}>
          <strong>
            {run.algorithm} · {run.status}
          </strong>
          <Values data={Object.fromEntries(Object.entries(run.metrics).map(([k, x]) => [k, fmt(x.value)]))} />
        </div>
      ))}
      {r.optimization.map(({ results: v }, i) => (
        <Values
          key={i}
          data={{
            'Control validation': fmt(v.baseline_validation),
            'Selected validation': fmt(v.best_validation),
          }}
        />
      ))}
      {r.hypotheses.map((h, i) => (
        <p key={i}>
          {h.proposal.title} · {pretty(h.review_status)}
        </p>
      ))}
      <h3>Limitations and next investigations</h3>
      <ul>
        {[...r.limitations, ...r.next_investigations].map((v, i) => (
          <li key={i}>{v}</li>
        ))}
      </ul>
      {[
        'paper_comparison',
        'verification',
        'repairs',
        'optimization',
        'hypotheses',
        'approvals',
        'execution_ledger',
      ].map((k) => (
        <Inspect key={k} title={pretty(k)} data={r[k]} />
      ))}
    </section>
  )
}
function ResourceRequest({ flow: w }: { flow: Flow }) {
  const { go } = useLab(),
    act = useAct()
  const catalog = useData<{ key: string; name: string; license: string }[]>('/system/agent-catalog')
  const send = (body: object) =>
    act('/workflows/' + w.id + '/resources/request', body, 'POST', () => go('Approval Center'))
  return (
    <details className="card">
      <summary>Optional resource requests before starting</summary>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          send({ catalog_key: new FormData(e.currentTarget).get('source') })
        }}
      >
        <label>
          Catalog dataset
          <select name="source" required>
            <option value="">Choose an approved source</option>
            {catalog.data?.map((x) => (
              <option key={x.key} value={x.key}>
                {x.name} · {x.license}
              </option>
            ))}
          </select>
        </label>
        <p className="muted">
          Acquisition adds a library version. It leaves this plan’s data selection unchanged.
        </p>
        <button>Request data acquisition</button>
      </form>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          const data = new FormData(e.currentTarget)
          send({ budget: { ...w.limits, [String(data.get('key'))]: Number(data.get('limit')) } })
        }}
      >
        <div className="labGrid">
          <label>
            Budget to expand
            <select name="key">
              {Object.entries(w.limits)
                .filter(([k]) => k !== 'concurrent')
                .map(([k, v]) => (
                  <option key={k} value={k}>
                    {pretty(k)} · {v}
                  </option>
                ))}
            </select>
          </label>
          <label>
            New limit
            <input type="number" name="limit" required min={1} />
          </label>
        </div>
        <button>Request budget expansion</button>
      </form>
    </details>
  )
}
