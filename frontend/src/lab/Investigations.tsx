import { PythonSource, LogView } from './Experiments'
import { Suspense, useState } from 'react'
import { useData, useLab, Loading, Status, pretty, type List } from './context'
import { type Run, type Props, useAct } from './Autonomous'
import { Inspect, Values, fmt } from './Laboratory'
import { Exports } from './Research'
type Trial = {
  id: string
  run_id: string
  status: string
  number: number
  value: number | null
  params: { configuration: { algorithm: string; hyperparameters: Record<string, number | string> } }
  cost: { duration: number; peak_kib: number }
}
type Study = {
  id: string
  status: string
  spec: { metric: string; trials: number; direction: string; limitation: string }
  trials: Trial[]
  results: {
    baseline_validation: number
    best_validation: number
    absolute_difference: number
    relative_improvement: number
    total_cpu_seconds: number
    improved: boolean
    successful: number
    failed: number
    pruned: number
    best_configuration: object
    final_metrics?: Record<string, { value: number }>
  }
}
type Hypothesis = {
  flow_id: string
  id: string
  review_status: string
  proposal: {
    title: string
    research_question: string
    null_hypothesis: string
    alternative_hypothesis: string
    independent_variables: string[]
    dependent_variables: string[]
    control_variables: string[]
    success_criteria: string[]
    source_references: { paper_id: number; paper_title: string; page_number: number; evidence_text: string }[]
    feasibility: string
    limitations: string[]
    proposed_experiment: object
  }
  design: object
  evaluation: { status?: string; mean_gain?: number; paired_values?: number[][] }
}
type Repair = {
  approval_id?: string
  run_id?: string
  id: string
  attempt: number
  outcome: string
  original: string
  proposed: string
  review: { valid: boolean; diff: string; validation: object; pytest: object }
  diagnosis: {
    category: string
    logs: string
    runtime_error: string
    exit_code: number
    confirmed: string[]
    possible: string[]
    proposal: object
  }
}
function Chart({ study: x }: { study: Study }) {
  const { go } = useLab()
  const [axis, set] = useState('number'),
    [selected, pick] = useState('')
  const options = [
    ...new Set(
      x.trials.flatMap((t) =>
        Object.keys(t.params.configuration.hyperparameters || {}).filter(
          (k) => typeof t.params.configuration.hyperparameters[k] === 'number',
        ),
      ),
    ),
  ]
  const trials = x.trials.filter(
    (t) =>
      t.value != null &&
      (!axis.startsWith('param:') ||
        typeof t.params.configuration.hyperparameters[axis.slice(6)] === 'number'),
  )
  const t = trials.find((t) => t.id === selected) || trials[0]
  if (!trials.length)
    return (
      <p>
        Waiting for validated measurements.{' '}
        {axis !== 'number' && <button onClick={() => set('number')}>Show all trials</button>}
      </p>
    )
  const vals = trials.map((t) => t.value!),
    xs = trials.map((t) =>
      axis.startsWith('param:')
        ? Number(t.params.configuration.hyperparameters[axis.slice(6)])
        : axis === 'number'
          ? t.number + 1
          : axis === 'time'
            ? t.cost.duration
            : t.cost.peak_kib / 1024,
    )
  const lo = Math.min(...vals),
    hi = Math.max(...vals)
  const px = (i: number) => 40 + (460 * (xs[i] - Math.min(...xs))) / (Math.max(...xs) - Math.min(...xs) || 1)
  const py = (v: number) => (lo === hi ? 95 : 160 - (130 * (v - lo)) / (hi - lo))
  const best = vals.map((_, i) =>
    i ? (x.spec.direction === 'minimize' ? Math.min : Math.max)(...vals.slice(1, i + 1)) : vals[0],
  )
  return (
    <div className="trialFigure">
      <div>
        <h3>Validation {x.spec.metric}</h3>
        <label>
          Horizontal axis
          <select value={axis} onChange={(e) => set(e.target.value)}>
            <option value="number">Trial number</option>
            <option value="time">Duration · seconds</option>
            <option value="memory">Peak memory · MiB</option>
            {options.map((k) => (
              <option key={k} value={'param:' + k}>
                {pretty(k)}
              </option>
            ))}
          </select>
        </label>
      </div>
      <svg viewBox="0 0 550 205" role="img" aria-label="Validation performance by trial or resource">
        <path d="M40 20V165H515" fill="none" stroke="var(--border)" />
        <text x="1" y="18">
          {hi === lo ? '' : fmt(hi)}
        </text>
        <text x="1" y={hi === lo ? 85 : 163}>
          {fmt(lo)}
        </text>
        {axis === 'number' && (
          <polyline
            fill="none"
            stroke="#178676"
            strokeWidth={2.5}
            points={best
              .map((v, i) => px(i) + ',' + py(v))
              .slice(1)
              .join(' ')}
          />
        )}
        {trials[0].number < 0 && (
          <path d={'M40 ' + py(vals[0]) + 'H515'} stroke="var(--muted)" strokeDasharray="4 5" />
        )}
        {vals.map((v, i) => (
          <g key={i}>
            <circle
              style={{ cursor: 'pointer' }}
              onClick={() => pick(trials[i].id)}
              cx={px(i)}
              cy={py(v)}
              r={trials[i] === t ? 7 : 4}
              fill={trials[i].number >= 0 ? 'var(--accent)' : 'var(--muted)'}
            >
              <title>
                {xs[i]} · {v}
              </title>
            </circle>
            {(axis === 'number'
              ? i === 0 || i === vals.length - 1 || vals.length < 10
              : xs.indexOf(xs[i]) === i && (xs[i] === Math.min(...xs) || xs[i] === Math.max(...xs))) && (
              <text x={px(i)} y="187" textAnchor="middle">
                {fmt(xs[i])}
              </text>
            )}
          </g>
        ))}
      </svg>
      <small>
        {trials[0].number < 0 ? 'Dashed line · validation control.' : 'Control unavailable on this axis.'}{' '}
        {axis === 'number' ? 'Green line · best trial so far.' : ''} All trials remain in the table.
      </small>
      <div className="selection">
        <select aria-label="Inspect trial" value={t.id} onChange={(e) => pick(e.target.value)}>
          {trials.map((r) => (
            <option key={r.id} value={r.id}>
              {r.number < 0 ? 'Control' : 'Trial ' + (r.number + 1)} · {fmt(r.value)}
            </option>
          ))}
        </select>
        <span>
          {pretty(t.status)} · {fmt(t.cost.duration)} s · {fmt(t.cost.peak_kib / 1024)} MiB
        </span>
        {t.run_id && (
          <button className="secondary" onClick={() => go('Experiment History', { run: t.run_id })}>
            Inspect run artifacts
          </button>
        )}
      </div>
      <Values data={t.params.configuration.hyperparameters} />
    </div>
  )
}

export function StudyPanel({ query, flow }: Props) {
  const q = useData<List<Study>>('/optimization/studies' + query, 2000)
  return (
    <section className="card">
      <Loading query={q} />
      {!q.data?.items.length && <p>No optimization study for this workflow.</p>}
      {q.data?.items.map((x) => {
        const r = x.results
        return (
          <article key={x.id}>
            <div className="sectionHead">
              <h2>
                {x.spec.direction} · {x.spec.metric}
              </h2>
              <Status status={flow?.status === 'paused' ? 'paused' : x.status} />
            </div>
            <p>{x.spec.limitation}</p>
            <progress max={x.spec.trials} value={r.successful + r.failed} />
            <small>
              {' '}
              {r.successful + r.failed} / {x.spec.trials} trials · {r.failed} failed · {r.pruned} pruned
            </small>
            <Values
              data={{
                'Control validation': fmt(r.baseline_validation),
                'Best validation': fmt(r.best_validation),
                'Absolute change': fmt(r.absolute_difference),
                'Relative gain':
                  r.relative_improvement == null ? '—' : fmt(100 * r.relative_improvement) + '%',
                'Final benchmark': fmt(r.final_metrics?.[x.spec.metric]?.value),
                'CPU seconds': fmt(r.total_cpu_seconds),
              }}
            />
            {r.improved === false && (
              <p className="labWarning">No validation improvement over the control.</p>
            )}
            <Chart study={x} />
            <Inspect title="Best configuration" data={r.best_configuration} />
            <div className="tableWrap">
              <table>
                <thead>
                  <tr>
                    {['Trial', 'Configuration', 'Status', 'Validation', 'Time · s', 'Peak MiB'].map((k) => (
                      <th key={k}>{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {x.trials.map((t) => (
                    <tr key={t.id}>
                      <td>{t.number < 0 ? 'Control' : t.number + 1}</td>
                      <td>
                        {t.params.configuration.algorithm}
                        <Inspect title="Parameters" data={t.params.configuration} />
                      </td>
                      <td>{t.status}</td>
                      <td>{fmt(t.value)}</td>
                      <td>{fmt(t.cost.duration)}</td>
                      <td>{fmt(t.cost.peak_kib / 1024 || null)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <small>
              Whole configurations are sampled together. Individual parameter importance cannot be inferred
              from this design.
            </small>
            <Exports url={'/optimization/studies/' + x.id + '/export'} />
          </article>
        )
      })}
    </section>
  )
}
export function Proposals({ query, wid }: Props) {
  const { open, intent } = useLab()
  const [all, show] = useState(!!intent?.focus)
  const [marked, select] = useState<string[]>([])
  const q = all ? '?workspace_id=' + wid + '&limit=100' : query
  const hs = useData<List<Hypothesis>>('/hypotheses' + q, 3000)
  const act = useAct(),
    { go } = useLab()
  return (
    <section className="card">
      <div className="sectionHead">
        <h2>Hypothesis candidates</h2>
        <label>
          <input
            type="checkbox"
            checked={all}
            onChange={() => {
              show(!all)
              select([])
            }}
          />{' '}
          Across workflows
        </label>
      </div>
      <Loading query={hs} />
      {marked.length > 1 && (
        <div className="tableWrap">
          <table>
            <thead>
              <tr>
                {['Candidate', 'Alternative', 'Criteria', 'Feasibility', 'Evaluation'].map((t) => (
                  <th key={t}>{t}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {hs.data?.items
                .filter((h) => marked.includes(h.id))
                .map((h) => (
                  <tr key={h.id}>
                    <td>{h.proposal.title}</td>
                    <td>{h.proposal.alternative_hypothesis}</td>
                    <td>{h.proposal.success_criteria.join(' · ')}</td>
                    <td>{h.proposal.feasibility}</td>
                    <td>{h.evaluation.status || 'Untested'}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      )}
      {!hs.data?.items.length && <p>No candidate has been generated for this workflow.</p>}
      {hs.data?.items
        .slice()
        .sort((a, b) => Number(b.id === intent?.focus) - Number(a.id === intent?.focus))
        .map((h) => {
          const p = h.proposal,
            url = '/hypotheses/' + h.id
          return (
            <article key={h.id} className="hypCard">
              {all && (
                <button className="textButton" onClick={() => go('Agent Activity', { workflow: h.flow_id })}>
                  Workflow · {h.flow_id.slice(0, 8)} ↗
                </button>
              )}
              <div className="sectionHead">
                <h2>{p.title}</h2>
                <div className="row">
                  <Status status={h.review_status} />
                  <Status status={h.evaluation.status || 'untested'} />
                  <label>
                    <input
                      type="checkbox"
                      checked={marked.includes(h.id)}
                      onChange={(e) =>
                        select(e.target.checked ? [...marked, h.id] : marked.filter((id) => id !== h.id))
                      }
                    />
                    Compare
                  </label>
                </div>
              </div>
              <p>{p.research_question}</p>
              <p>
                <b>Null</b> · {p.null_hypothesis}
              </p>
              <p>
                <b>Alternative</b> · {p.alternative_hypothesis}
              </p>
              <small>Feasibility · {p.feasibility}. Novelty has not been independently verified.</small>
              <Values
                data={{
                  Independent: p.independent_variables.join(', '),
                  Dependent: p.dependent_variables.join(', '),
                  Controls: p.control_variables.join(', '),
                }}
              />
              <p>Success criteria · {p.success_criteria.join(' · ')}</p>
              <details>
                <summary>Draft a revised research question</summary>
                <form
                  onSubmit={(e) => {
                    e.preventDefault()
                    go('Autonomous Research', {
                      question: String(new FormData(e.currentTarget).get('question')),
                      papers: [...new Set(p.source_references.map((x) => x.paper_id))],
                    })
                  }}
                >
                  <label>
                    New objective
                    <textarea required name="question" defaultValue={p.research_question} />
                  </label>
                  <small>Revisions start a new investigation and preserve the recorded candidate.</small>
                  <button>Use in new workflow</button>
                </form>
              </details>
              <Inspect title="Proposed experiment" data={p.proposed_experiment} />
              {p.source_references.slice(0, 2).map((x, i) => (
                <blockquote key={i}>
                  {x.evidence_text.slice(0, 280)}
                  <p>
                    <button className="textButton" onClick={() => open(x.paper_id, wid, x.page_number)}>
                      {x.paper_title} · p. {x.page_number}
                    </button>
                  </p>
                </blockquote>
              ))}
              <Inspect title="Design, citations and limitations" data={p} />
              <p>{p.limitations.join(' ')}</p>
              {['candidate', 'under_review', 'rejected'].includes(h.review_status) && (
                <div className="row">
                  {['under_review', 'accepted_for_investigation', 'rejected'].map((k) => (
                    <button
                      key={k}
                      className={k.startsWith('accepted') ? '' : 'secondary'}
                      onClick={() => act(url + '/review', { status: k })}
                    >
                      {pretty(k)}
                    </button>
                  ))}
                </div>
              )}
              {h.review_status === 'accepted_for_investigation' &&
                (p.feasibility === 'low' ? (
                  <p>Review a compatible baseline and generate an executable contrast.</p>
                ) : (
                  <form
                    onSubmit={(e) => {
                      e.preventDefault()
                      const f = new FormData(e.currentTarget)
                      act(
                        url + '/design-experiment',
                        {
                          seeds: String(f.get('seeds')).split(',').map(Number),
                          minimum_effect: Number(f.get('effect')),
                          reviewed: true,
                        },
                        'POST',
                        () => go('Approval Center', { workflow: h.flow_id }),
                      )
                    }}
                  >
                    <p>
                      Two runs per seed. Success requires a mean paired gain above the registered threshold.
                      This exploratory design has no significance test.
                    </p>
                    <label>
                      Paired seeds
                      <input name="seeds" defaultValue="42" required pattern="[0-9]+(, *[0-9]+)*" />
                    </label>
                    <label>
                      Minimum effect
                      <input name="effect" type="number" step="any" min={0} defaultValue={0} required />
                    </label>
                    <button>Register design for approval</button>
                  </form>
                ))}
              {h.evaluation.status && (
                <>
                  <Values data={{ 'Mean paired gain': fmt(h.evaluation.mean_gain) }} />
                  <Inspect title="Observed pairs" data={h.evaluation} />
                </>
              )}
            </article>
          )
        })}
    </section>
  )
}

export function RepairPanel({ query, wid, select, flow }: Props) {
  const { go, api, perform, busy } = useLab()
  const [validation, show] = useState<{ id: string; review: Repair['review'] }>()
  const runs = useData<List<Run>>('/runs?workspace_id=' + wid + '&limit=100')
  const list = useData<List<Repair>>('/repairs' + query, 3000)
  const [id, pick] = useState(''),
    key = id || list.data?.items[0]?.id
  const detail = useData<Repair>('/repairs/' + key, 3000, !!key)
  const failures =
    runs.data?.items.filter(
      (r) =>
        ['failed', 'timed_out'].includes(r.status) &&
        (!r.automation || ['baseline', 'repair'].includes(r.automation.role)),
    ) || []
  const x = detail.data,
    d = x?.diagnosis,
    act = useAct()
  return (
    <>
      <section className="card">
        <h2>Failed reproductions</h2>
        <Loading query={runs} />
        {!failures.length && <p>No eligible failures recorded.</p>}
        {failures.map((r) => (
          <div className="labLine" key={r.id}>
            <div>
              <b>
                {r.name} · {r.algorithm}
              </b>
              <p>{r.error}</p>
            </div>
            <button onClick={() => act('/runs/' + r.id + '/repair', undefined, 'POST', (o) => select(o.id))}>
              Analyze and propose
            </button>
          </div>
        ))}
      </section>
      <section className="card">
        <h2>Repair history</h2>
        <Loading query={list} />
        {list.data?.total === 0 && <p>No repair attempts in this workflow.</p>}
        {list.data?.items.map((i) => (
          <button className="secondary" key={i.id} onClick={() => pick(i.id)}>
            Attempt {i.attempt} · {pretty(i.outcome)}
          </button>
        ))}
        {x && d && (
          <>
            <h3>
              {pretty(d.category)} · exit {d.exit_code ?? 'unknown'}
            </h3>
            <details open>
              <summary>Runtime error and logs</summary>
              <p className="error">{d.runtime_error}</p>
              {d.logs && <LogView text={d.logs} />}
            </details>
            <div className="row">
              <Status status={x.outcome} />{' '}
              {x.approval_id && (
                <button onClick={() => go('Approval Center', { workflow: flow?.id, focus: x.approval_id })}>
                  Inspect approval
                </button>
              )}
              {x.run_id && (
                <button className="secondary" onClick={() => go('Experiment History', { run: x.run_id })}>
                  Inspect retry
                </button>
              )}
            </div>
            <Inspect title="Repair rationale" data={d.proposal} />
            <p>Confirmed · {d.confirmed.join(' ')}</p>
            <p>Assessment · {d.possible.join(' ')}</p>
            {x.proposed && (
              <>
                <div className="row">
                  <Status status={x.review.valid ? 'validated' : 'failed'} />
                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={() =>
                      perform(
                        async () =>
                          show({
                            id: x.id,
                            review: await api('/v1/repairs/' + x.id + '/validate', { method: 'POST' }),
                          }),
                        'Repair validation completed',
                      )
                    }
                  >
                    Recheck contract
                  </button>
                </div>
                {validation?.id === x.id && (
                  <Inspect title="Latest validation response" data={validation.review} />
                )}
                <div className="repairGrid">
                  <div>
                    <h3>Original</h3>
                    <Suspense fallback={<pre>{x.original}</pre>}>
                      <PythonSource
                        name="original"
                        code={x.original}
                        changed={changedLines(x.review.diff)[0]}
                      />
                    </Suspense>
                  </div>
                  <div>
                    <h3>Proposed</h3>
                    <Suspense fallback={<pre>{x.proposed}</pre>}>
                      <PythonSource
                        name="proposed"
                        code={x.proposed}
                        changed={changedLines(x.review.diff)[1]}
                      />
                    </Suspense>
                  </div>
                </div>
                <details open>
                  <summary>Unified diff · Python and settings</summary>
                  <pre className="diffLines">
                    {x.review.diff.split('\n').map((s, i) => (
                      <span
                        key={i}
                        className={s.startsWith('+') ? 'added' : s.startsWith('-') ? 'removed' : ''}
                      >
                        {s}
                        {'\n'}
                      </span>
                    ))}
                  </pre>
                </details>
                <Inspect title="Security and pytest checks" data={x.review} />
              </>
            )}
          </>
        )}
      </section>
    </>
  )
}

// Interpret server unified hunk positions without executing or changing either file.
export function changedLines(diff: string) {
  const lines: number[][] = [[], []]
  let left = 0,
    right = 0
  for (const s of (diff || '').split('\n')) {
    const h = /^@@ -(\d+)(?:,\d+)? \+(\d+)/.exec(s)
    if (h) {
      left = Number(h[1])
      right = Number(h[2])
      continue
    }
    if (!left && !right) continue
    if (s.startsWith('-')) lines[0].push(left++)
    else if (s.startsWith('+')) lines[1].push(right++)
    else if (s.startsWith(' ')) {
      left++
      right++
    }
  }
  return lines
}
