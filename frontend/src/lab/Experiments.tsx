import { lazy, Suspense, useState, useEffect } from 'react'
import { Series } from './Visuals'
export const PythonSource = lazy(() => import('./CodeView'))
import { useData, useLab, Loading, Pager, Status, pretty, write, type List } from './context'
import { Exports } from './Research'
import {
  fmt,
  Values,
  Warnings,
  Inspect,
  type Dataset,
  type Profile,
  type Scope,
  type Warning,
} from './Laboratory'

type Model = {
  parameters: Record<string, (string | number)[]>
  metrics: string[]
  available: boolean
  resources: string
}
type Registry = { models: Record<string, Record<string, Model>>; resources: { image_id: string } }
type Reference = {
  reported: { claim_text: string; dataset: string; algorithm: string }
  evidence: { page_number: number; evidence_text: string }[]
}
type Config = {
  objective: string
  dataset: Dataset
  task_type: string
  algorithm: string
  features: string[]
  hyperparameters: Record<string, string | number>
  preprocessing: Record<string, unknown>
  split_configuration: Record<string, number | string>
  evaluation_metrics: string[]
  verification_tolerance: Record<string, number>
  assumptions: string[]
  methodology_deviations: string[]
  resources: { image_id: string; memory_mb: number; timeout: number; cpus: number }
  origins: Record<string, string>
  sources: unknown
  published_results: Reference[]
  leakage: Warning[]
  positive_label?: string
}
type Plan = {
  id: string
  name: string
  version: number
  status: string
  config: Config
  code: string
  fingerprint: string
  validation: { valid: boolean; checks: string[]; errors: string[]; code_hash: string }
  decisions: unknown[]
}
type Run = {
  id: string
  plan_id: string
  version: number
  name: string
  paper: string
  dataset: string
  dataset_version: number
  algorithm: string
  seed: number
  status: string
  error: string
  created_at: string
  duration: number
  logs: string
  events: { message: string; at: string; status: string }[]
  metrics: Record<string, { value: number | null; status: string; folds: (number | null)[] }>
  verification_id: string
  verification_status: string
  artifacts: { name: string; size: number }[]
  manifest: {
    resources?: Record<string, number>
    confusion?: number[][]
    classes?: string[]
    classification_report?: unknown
    roc?: Point[]
    pr?: Point[]
    scatter?: Point[]
    history?: { epoch: number; train_loss: number; validation_loss: number }[]
  }
}
type Point = [number, number]
type RecordView = {
  id: string
  status: string
  run_id: string
  created_at: string
  claims: Reference[]
  configuration: Config
  discrepancies: { setting: string; basis: string; recommendation: string; evidence: unknown }[]
  limitations: string[]
  comparison: {
    metric: string
    original_value: number | null
    original_unit: string
    measured: number | null
    difference?: {
      published: number
      observed: number
      within: boolean
      signed: number
      tolerance: number
      unit: string
      absolute: number
      relative: number | null
    }
    status: string
    comparability: { grade: string; different: string[]; missing: string[] }
    aggregate: unknown
    explanation: string[]
  }[]
}

function selectOptions(values: string[]) {
  return values.map((x) => (
    <option key={x} value={x}>
      {pretty(x)}
    </option>
  ))
}
function Quality({ path, query }: { path: string; query: string }) {
  const q = useData<Profile>(path + '/profile' + query)
  return (
    <>
      <Loading query={q} />
      {q.data && (
        <>
          <Values
            data={{ rows: q.data.rows, missing_rows: q.data.missing_rows, duplicate_rows: q.data.duplicates }}
          />
          <Warnings rows={q.data.leakage} />
          {[...q.data.quality, ...q.data.recommendations].map((x) => (
            <p key={x} className="muted">
              {x}
            </p>
          ))}
        </>
      )}
    </>
  )
}
function Start({ scope, registry }: { scope: Scope; registry: Registry }) {
  const { api, perform, busy, go } = useLab()
  const { intent } = useLab()
  const { wid, d, claim, setPlan } = scope
  const [strategy, split] = useState(''),
    [column, group] = useState(''),
    [algo, choose] = useState('')
  const models = registry.models[d?.task_type || 'classification']
  return (
    <form
      className="viewStack studioForm"
      onSubmit={(e) => {
        e.preventDefault()
        if (!claim || !d) return
        const form = new FormData(e.currentTarget)
        const settings = algo
          ? {
              algorithm: algo,
              split_configuration: {
                strategy:
                  strategy ||
                  (d.task_type === 'clustering'
                    ? 'full'
                    : algo === 'ann'
                      ? 'train_validation_test'
                      : d.task_type === 'classification'
                        ? 'stratified'
                        : 'random'),
                group_column: strategy === 'group' ? column : null,
                time_column: strategy === 'time_series' ? column : null,
              },
              features: form.getAll('feature'),
              preprocessing: { scaling: form.get('scale'), missing_values: form.get('impute') },
              evaluation_metrics: [form.get('metric')],
              verification_tolerance: { [String(form.get('metric'))]: Number(form.get('tolerance')) },
            }
          : undefined
        perform(async () => {
          const x = await api(
            '/v1/experiments',
            write('POST', {
              workspace_id: wid,
              dataset_id: d.id,
              dataset_version: d.version,
              claim_id: claim.claim_id,
              name: form.get('name'),
              requirements: form.get('requirements'),
              use_ai: form.has('ai'),
              settings,
            }),
          )
          setPlan(x.id)
        }, 'Review the generated settings before approval')
      }}
    >
      <StudioSteps hasData={!!d} initial={!!algo && !!models[algo]} />
      <section className="card">
        <h2 id="claim">1 · Select evidence</h2>
        {scope.claimPicker}
      </section>
      <section className="card">
        <h2 id="dataset">2 · Choose data</h2>
        {scope.select}
        <p>
          <button className="secondary" type="button" onClick={() => go('Dataset Library')}>
            Register dataset
          </button>
        </p>
        {d && (
          <>
            <h3 id="quality">3 · Check quality</h3>
            <Quality path={scope.path} query={scope.query} />
          </>
        )}
      </section>
      <section className="card">
        <h2 id="draft-algorithm">4 · Configure a plan</h2>
        <p className="muted">
          Choose an algorithm to set scaling, partition and metric options, or generate a draft from the
          evidence. Review and approval follow separately.
        </p>
        <label>
          Experiment name
          <input required name="name" defaultValue="Reproduction" />
        </label>
        <label>
          Requirements
          <input
            defaultValue={intent?.question || ''}
            name="requirements"
            placeholder="Record methodology constraints for review"
          />
        </label>
        {d && (
          <Initial
            key={scope.path + scope.query}
            scope={scope}
            models={models}
            algo={algo}
            choose={choose}
            strategy={strategy}
            split={split}
            group={group}
          />
        )}
        <label>
          <input type="checkbox" name="ai" />
          Ask the configured model to suggest an algorithm from cited evidence
        </label>
        <button id="draft-plan" disabled={busy || !claim || !d || (!!algo && !models[algo])}>
          Generate plan
        </button>
      </section>
    </form>
  )
}
const strategies = [
  'random',
  'stratified',
  'train_validation_test',
  'kfold',
  'stratified_kfold',
  'group',
  'time_series',
]
function Initial({
  scope,
  models,
  algo,
  choose,
  strategy,
  split,
  group,
}: {
  scope: Scope
  models: Record<string, Model>
  algo: string
  choose: (s: string) => void
  strategy: string
  split: (s: string) => void
  group: (s: string) => void
}) {
  const q = useData<Profile>(scope.path + '/profile' + scope.query)
  const fields = Object.keys(q.data?.columns || {}).filter((k) => k !== scope.d?.target_column)
  return (
    <>
      <label>
        Initial algorithm
        <select value={algo} onChange={(e) => choose(e.target.value)}>
          <option value="">Propose from evidence</option>
          {selectOptions(Object.keys(models).filter((k) => models[k].available))}
        </select>
      </label>
      {algo && models[algo] && (
        <div key={algo}>
          <p>
            <small>
              {models[algo].resources} · Review hyperparameters and additional metrics after generating a
              draft.
            </small>
          </p>
          <div className="labGrid" id="draft-processing">
            <label>
              Feature scaling
              <select name="scale" defaultValue="standard">
                {selectOptions(['standard', 'none', 'minmax', 'robust'])}
              </select>
            </label>
            <label>
              Missing values
              <select name="impute">{selectOptions(['median', 'mean', 'most_frequent', 'constant'])}</select>
            </label>
            <label>
              <span id="draft-split">Initial split</span>
              <select value={strategy} onChange={(e) => split(e.target.value)}>
                <option value="">Task default</option>
                {selectOptions(scope.d?.task_type === 'clustering' ? ['full'] : strategies)}
              </select>
            </label>
            {['time_series', 'group'].includes(strategy) && (
              <label>
                Partition column
                <select required onChange={(e) => group(e.target.value)}>
                  <option value="">Choose column</option>
                  {selectOptions(fields)}
                </select>
              </label>
            )}
            <label id="draft-metrics">
              Primary metric<select name="metric">{selectOptions(models[algo].metrics)}</select>
            </label>
            <label>
              Absolute tolerance
              <input name="tolerance" type="number" step="any" min={0} required defaultValue={0.02} />
            </label>
          </div>
          <small>
            Choose the tolerance in native metric units before execution. Check feature units before scaling.
          </small>
          <details>
            <summary>Choose initial features</summary>
            {fields.map((k) => (
              <label key={k}>
                <input type="checkbox" name="feature" value={k} defaultChecked />
                {k}
              </label>
            ))}
          </details>
        </div>
      )}
    </>
  )
}

export function Studio(scope: Scope) {
  const { plan, setPlan, wid } = scope
  const plans = useData<List<Plan>>('/experiments?limit=100&workspace_id=' + wid)
  const q = useData<Plan>('/experiments/' + plan, undefined, !!plan)
  const reg = useData<Registry>('/experiments/registry')
  return (
    <>
      <section className="card">
        <div className="labGrid">
          <label>
            Resume plan
            <select value={plan} onChange={(e) => setPlan(e.target.value)}>
              <option value="">New experiment</option>
              {plans.data?.items.map((x) => (
                <option value={x.id} key={x.id}>
                  {x.name} · v{x.version} · {pretty(x.status)} · {x.id.slice(0, 6)}
                </option>
              ))}
            </select>
          </label>
        </div>
        <Loading query={plans} />
        <Loading query={reg} />
        {!reg.data?.resources.image_id && (
          <p className="muted">An approved image ID and a separate worker are required for execution.</p>
        )}
      </section>
      {plan && <Loading query={q} />}
      {reg.data &&
        (!plan ? (
          <Start scope={scope} registry={reg.data} />
        ) : (
          q.data && (
            <>
              <StudioSteps review />
              <Review key={q.data.fingerprint} plan={q.data} scope={scope} registry={reg.data} />
            </>
          )
        ))}
    </>
  )
}

function Review({ plan: x, scope, registry }: { plan: Plan; scope: Scope; registry: Registry }) {
  const { api, perform, busy, go } = useLab(),
    c = x.config,
    url = '/experiments/' + x.id
  const [reviewed, confirm] = useState(false),
    [note, setNote] = useState(''),
    [dirty, mark] = useState(false),
    [model, setModel] = useState(c.algorithm)
  const [metrics, select] = useState(c.evaluation_metrics)
  const [strategy, choose] = useState(String(c.split_configuration.strategy))
  const [findings, setFindings] = useState<Warning[]>()
  const path = '/datasets/' + c.dataset.id,
    query = '?version_number=' + c.dataset.version
  const columns = useData<Profile>(path + '/profile' + query)
  const fields = Object.keys(columns.data?.columns || {}).filter((k) => k !== c.dataset.target_column)
  const choices = registry.models[c.task_type],
    spec = choices[model]
  const review = { reviewed, note, fingerprint: x.fingerprint }
  function action(suffix: string, body: unknown = review) {
    perform(
      async () => {
        const data = await api('/v1' + url + '/' + suffix, write('POST', body))
        if (suffix === 'execute') {
          scope.setRun(data.id)
          go('Experiment History')
        }
        if (suffix === 'duplicate') scope.setPlan(data.id)
      },
      pretty(suffix) + ' recorded',
    )
  }
  function submit(form: FormData, preview: boolean) {
    const numbers = (name: string) => Number(form.get(name))
    const optional = (name: string) => form.get(name) || null
    const split_configuration = {
      strategy,
      random_seed: numbers('seed'),
      test_size: numbers('test') || 0.2,
      validation_size: numbers('validation') || 0.15,
      folds: numbers('folds') || 5,
      group_column: optional('group'),
      time_column: optional('time'),
    }
    const features = form.getAll('feature')
    const parameters = Object.fromEntries(
      Object.entries(spec.parameters).map(([k, values]) => [
        k,
        typeof values[0] === 'string' ? form.get('p_' + k) : numbers('p_' + k),
      ]),
    )
    const preprocessing = {
      missing_values: form.get('missing_values'),
      scaling: form.get('scaling'),
      encoding: form.get('encoding'),
      balance: form.get('balance'),
      outliers: form.get('outliers'),
      remove_constants: form.has('constant'),
      pca: numbers('pca') || null,
      categorical: form.getAll('categorical').filter((v) => features.includes(v)),
    }
    const settings = {
      features,
      split_configuration,
      preprocessing,
      algorithm: model,
      hyperparameters: parameters,
      evaluation_metrics: metrics,
      verification_tolerance: Object.fromEntries(metrics.map((k) => [k, numbers('t_' + k)])),
      assumptions: String(form.get('assumptions')).split('\n').filter(Boolean),
      methodology_deviations: String(form.get('deviations')).split('\n').filter(Boolean),
      positive_label: optional('positive'),
    }
    if (preview)
      perform(async () => {
        const result = await api(
          '/v1' + path + '/split' + query,
          write('POST', { features, split_configuration }),
        )
        setFindings(result.findings)
      })
    else action('generate-code', settings)
  }
  return (
    <>
      <section className="card">
        <div className="sectionHead">
          <h2>
            {x.name} · v{x.version}
          </h2>
          <Status status={x.status} />
        </div>
        <blockquote id="claim">{c.objective}</blockquote>
        <p id="dataset">
          {c.dataset.name} · v{c.dataset.version} · {c.task_type} · {c.dataset.target_column || 'No target'}
        </p>
        <div id="quality">
          <Quality path={path} query={query} />
        </div>
        <Inspect title="Reported claim and citations" data={c.published_results} />
        <Inspect title="Methodology, evidence and model suggestion" data={c.sources} />
        <Inspect title="Setting origins" data={c.origins} />
        <div className="row">
          <button className="secondary" onClick={() => action('duplicate', {})}>
            Duplicate
          </button>
          <button
            disabled={busy || dirty}
            className="secondary"
            onClick={() => action('generate-plan', null)}
          >
            Regenerate plan
          </button>
        </div>
      </section>
      <form
        className="card"
        onChange={() => {
          mark(true)
          confirm(false)
          setFindings(undefined)
        }}
        onSubmit={(e) => {
          e.preventDefault()
          submit(
            new FormData(e.currentTarget),
            (e.nativeEvent as SubmitEvent).submitter?.id === 'split-check',
          )
        }}
      >
        <h2 id="algorithm">4 · Model and parameters</h2>
        <div className="labGrid">
          <label>
            Algorithm
            <select value={model} onChange={(e) => setModel(e.target.value)}>
              {selectOptions(Object.keys(choices).filter((k) => choices[k].available))}
            </select>
          </label>
          {Object.entries(spec.parameters).map(([k, values]) => (
            <label
              key={model + k}
              title={
                typeof values[0] === 'number'
                  ? 'Allowed range ' + values[1] + ' – ' + values[2] + ' · default ' + values[0]
                  : 'Choose a supported value'
              }
            >
              {pretty(k)}
              {typeof values[0] === 'string' ? (
                <select name={'p_' + k} defaultValue={c.hyperparameters[k] ?? values[0]}>
                  {selectOptions(values.map(String))}
                </select>
              ) : (
                <input
                  required
                  type="number"
                  step="any"
                  min={values[1]}
                  max={values[2]}
                  name={'p_' + k}
                  defaultValue={c.hyperparameters[k] ?? values[0]}
                />
              )}
            </label>
          ))}
        </div>
        <details>
          <summary>Input features and categorical overrides</summary>
          {fields.map((k) => (
            <div key={k} className="row">
              <label>
                <input name="feature" type="checkbox" value={k} defaultChecked={c.features.includes(k)} />
                {k}
              </label>
              <label>
                <input
                  name="categorical"
                  type="checkbox"
                  value={k}
                  defaultChecked={(c.preprocessing.categorical as string[]).includes(k)}
                />
                Categorical
              </label>
            </div>
          ))}
        </details>
        <h2 id="processing">5 · Preprocessing</h2>
        <div className="labGrid">
          {Object.entries({
            missing_values: ['median', 'mean', 'constant', 'most_frequent'],
            scaling: ['none', 'standard', 'robust', 'minmax'],
            encoding: ['one_hot', 'ordinal'],
            balance: ['none', 'over', 'under', 'class_weight'],
            outliers: ['none', 'clip_iqr'],
          }).map(([k, values]) => (
            <label key={k}>
              {pretty(k)}
              <select name={k} defaultValue={String(c.preprocessing[k])}>
                {selectOptions(values)}
              </select>
            </label>
          ))}
          <label>
            PCA components
            <input
              type="number"
              min={1}
              max={100}
              name="pca"
              defaultValue={String(c.preprocessing.pca || '')}
            />
          </label>
        </div>
        <h3 id="split">6 · Dataset split</h3>
        <div className="labGrid">
          <label>
            Validation strategy
            <select value={strategy} onChange={(e) => choose(e.target.value)}>
              {selectOptions(c.task_type === 'clustering' ? ['full'] : strategies)}
            </select>
          </label>
          <label>
            Seed
            <input
              type="number"
              name="seed"
              min={0}
              required
              defaultValue={c.split_configuration.random_seed}
            />
          </label>
          {strategy.endsWith('kfold') ? (
            <label>
              Folds
              <input type="number" min={2} max={10} name="folds" defaultValue={c.split_configuration.folds} />
            </label>
          ) : (
            strategy !== 'full' && <Fraction initial={Number(c.split_configuration.test_size)} />
          )}
          {strategy === 'train_validation_test' && (
            <label>
              Validation fraction
              <input
                type="number"
                step="any"
                name="validation"
                defaultValue={c.split_configuration.validation_size}
              />
            </label>
          )}
          {['group', 'time_series'].includes(strategy) && (
            <label>
              Partition column
              <select
                name={strategy === 'group' ? 'group' : 'time'}
                defaultValue={
                  c.split_configuration[strategy === 'group' ? 'group_column' : 'time_column'] || ''
                }
                required
              >
                <option value="">Choose column</option>
                {selectOptions(fields)}
              </select>
            </label>
          )}
          {c.task_type === 'classification' && (
            <label>
              Binary positive class
              <input
                name="positive"
                defaultValue={c.positive_label || ''}
                placeholder="Default · last sorted label"
              />
            </label>
          )}
        </div>
        <label>
          <input name="constant" type="checkbox" defaultChecked={!!c.preprocessing.remove_constants} />
          Drop training constants
        </label>
        <button id="split-check" className="secondary" disabled={busy}>
          Check split for leakage
        </button>
        {findings &&
          (!findings.length ? <p>No overlap detected by these checks.</p> : <Warnings rows={findings} />)}
        <h3 id="metrics">7 · Metrics and absolute tolerances</h3>
        <small>Use native units. For rates, 0.02 equals two percentage points.</small>
        <div className="labGrid">
          {spec.metrics.map((k) => (
            <div key={k} className="row">
              <label>
                <input
                  type="checkbox"
                  checked={metrics.includes(k)}
                  onChange={(e) =>
                    select(e.target.checked ? [...metrics, k] : metrics.filter((m) => m !== k))
                  }
                />
                {pretty(k)}
              </label>
              {metrics.includes(k) && (
                <input
                  type="number"
                  min={0}
                  aria-label={k + ' tolerance'}
                  required
                  step="any"
                  name={'t_' + k}
                  defaultValue={c.verification_tolerance[k] ?? 0.02}
                />
              )}
            </div>
          ))}
        </div>
        <div className="selection" aria-live="polite">
          {pretty(model)} · {pretty(strategy)} · {metrics.map(pretty).join(', ') || 'Select a metric'} ·{' '}
          {dirty ? 'Unsaved changes' : 'Saved configuration'}
        </div>
        <label>
          Assumptions
          <textarea name="assumptions" defaultValue={c.assumptions.join('\n')} />
        </label>
        <label>
          Methodology deviations
          <textarea name="deviations" defaultValue={c.methodology_deviations.join('\n')} />
        </label>
        <h3 id="plan">8 · Revised plan</h3>
        <button disabled={busy || !fields.length || !metrics.length}>Generate and validate code</button>
      </form>
      <section className="card">
        <h2 id="code">9 · Python and validation</h2>
        {dirty && (
          <p className="error">
            Generate a new version to review your changes. The code below belongs to the saved version.
          </p>
        )}
        <Status status={x.validation.valid ? 'validated' : 'failed'} />
        <p>{x.validation.checks.join(' · ')}</p>
        <p>{x.validation.errors.join(' ')}</p>
        <Suspense fallback={<pre>{x.code}</pre>}>
          <PythonSource code={x.code} />
        </Suspense>
        <small>SHA-256 {x.validation.code_hash}</small>
        <p>
          <a href={'/api/v1' + url + '/code?bundle=true'} download>
            Download code, schema and private inputs
          </a>
        </p>
        <h2 id="approval">10 · Review and approval</h2>
        <Values
          data={{
            CPU: c.resources.cpus,
            memory: c.resources.memory_mb + ' MiB',
            timeout: c.resources.timeout + ' s',
            network: 'Disabled',
          }}
        />
        <p>
          Image <code>{c.resources.image_id || 'Not configured'}</code>
        </p>
        <Warnings rows={c.leakage} />
        <Inspect title="Full frozen configuration" data={c} />
        <Inspect title="Review history" data={x.decisions} />
        <label>
          Review note
          <input value={note} onChange={(e) => setNote(e.target.value)} />
        </label>
        <label>
          <input
            type="checkbox"
            checked={reviewed}
            disabled={dirty}
            onChange={(e) => confirm(e.target.checked)}
          />
          I reviewed the data, assumptions, warnings, code and execution limits for v{x.version}.
        </label>
        <div className="row">
          <button
            disabled={
              busy ||
              dirty ||
              !reviewed ||
              !c.resources.image_id ||
              !x.validation.valid ||
              x.status === 'approved'
            }
            onClick={() => action('approve')}
          >
            Approve version
          </button>
          <button
            className="secondary"
            disabled={busy}
            onClick={() => action('reject', { ...review, request_changes: true })}
          >
            Request changes
          </button>
          <button className="danger" disabled={busy} onClick={() => action('reject')}>
            Reject
          </button>
        </div>
        <h3>Execute in isolated worker</h3>
        <button disabled={busy || dirty || x.status !== 'approved'} onClick={() => action('execute')}>
          Queue approved run
        </button>
      </section>
    </>
  )
}

export function Plot({
  title,
  points,
  scatter = false,
}: {
  title: string
  points: Point[]
  scatter?: boolean
}) {
  const [idx, highlight] = useState(0)
  if (!points.length) return null
  const range = (i: number) => [Math.min(...points.map((p) => p[i])), Math.max(...points.map((p) => p[i]))]
  const [xmin, xmax] = range(0),
    [ymin, ymax] = range(1)
  const x = (v: number) => 15 + ((v - xmin) / (xmax - xmin || 1)) * 290,
    y = (v: number) => 138 - ((v - ymin) / (ymax - ymin || 1)) * 126
  return (
    <figure>
      <figcaption>{title}</figcaption>
      <output>{points[Math.min(idx, points.length - 1)].map((v) => fmt(v)).join(' · ')}</output>
      <svg viewBox="0 0 320 150" role="img" aria-label={title}>
        <path d="M15 8V138H310" fill="none" stroke="currentColor" opacity=".45" />
        {scatter ? (
          points.map(([a, b], i) => (
            <circle key={i} cx={x(a)} cy={y(b)} r={2.5} fill="var(--accent)">
              <title>{a + ', ' + b}</title>
            </circle>
          ))
        ) : (
          <polyline
            points={points.map(([a, b]) => x(a) + ',' + y(b)).join(' ')}
            fill="none"
            stroke="var(--accent)"
            strokeWidth="2"
          />
        )}
        <circle
          cx={x(points[Math.min(idx, points.length - 1)][0])}
          cy={y(points[Math.min(idx, points.length - 1)][1])}
          r={4}
          fill="var(--ok)"
          stroke="var(--panel)"
        />
      </svg>
      <input
        type="range"
        aria-label={'Inspect ' + title}
        min={0}
        max={points.length - 1}
        value={Math.min(idx, points.length - 1)}
        onChange={(e) => highlight(+e.target.value)}
      />
      <small>
        x {fmt(xmin)} to {fmt(xmax)} · y {fmt(ymin)} to {fmt(ymax)}
      </small>
    </figure>
  )
}
function Results({ row: r }: { row: Run }) {
  const [key, pick] = useState('')
  const metric = key || Object.keys(r.metrics)[0]
  const selected = r.metrics[metric]
  const m = r.manifest
  return (
    <>
      <h3>Measured metrics</h3>
      <Values
        data={Object.fromEntries(
          Object.entries(r.metrics).map(([k, v]) => [k, v.value == null ? v.status : fmt(v.value)]),
        )}
      />
      {selected && (
        <>
          <label>
            Inspect measurement
            <select value={metric} onChange={(e) => pick(e.target.value)}>
              {selectOptions(Object.keys(r.metrics))}
            </select>
          </label>
          <div className="selection">
            <strong>
              {pretty(metric)} · {selected.value ?? 'No value'}
            </strong>{' '}
            · {pretty(selected.status)}
          </div>
          <Series
            label="Fold measurements"
            points={(selected.folds || []).flatMap((v, i) =>
              v == null ? [] : [{ name: 'Fold ' + (i + 1), value: v }],
            )}
          />
        </>
      )}
      <Inspect title="Fold measurements and definitions" data={r.metrics} />
      {m.confusion && (
        <>
          <h3>Confusion matrix</h3>
          <small>Rows are observed classes and columns are predictions.</small>
          <div className="tableWrap">
            <table className="labHeat">
              <thead>
                <tr>
                  <th>Actual</th>
                  {m.classes?.map((k) => (
                    <th key={k}>{k}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {m.confusion.map((line, i) => (
                  <tr key={i}>
                    <th>{m.classes?.[i]}</th>
                    {line.map((n, j) => (
                      <td key={j} style={{ background: i === j ? 'var(--soft)' : undefined }}>
                        {n}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Inspect title="Classification report" data={m.classification_report} />
        </>
      )}
      <div className="labGrid">
        {m.roc && <Plot title="ROC · false positive vs true positive rate" points={m.roc} />}
        {m.pr && <Plot title="Recall vs precision" points={m.pr} />}
        {m.scatter && <Plot title="Observed vs predicted" points={m.scatter} scatter />}
        {m.history && (
          <>
            <Plot title="Training loss by epoch" points={m.history.map((h) => [h.epoch, h.train_loss])} />
            <Plot
              title="Validation loss by epoch"
              points={m.history.map((h) => [h.epoch, h.validation_loss])}
            />
          </>
        )}
      </div>
      {m.resources && (
        <>
          <h3>Container usage</h3>
          <Values data={Object.fromEntries(Object.entries(m.resources).map(([k, v]) => [k, fmt(v)]))} />
        </>
      )}
    </>
  )
}
const terminal = ['completed', 'failed', 'cancelled', 'timed_out']
function Monitor({ id, scope }: { id: string; scope: Scope }) {
  const { api, perform, busy, go } = useLab()
  const r = useData<Run>('/runs/' + id, 2000),
    row = r.data
  const config = useData<Plan>(
    '/experiments/' + row?.plan_id + '?version_number=' + row?.version,
    undefined,
    !!row,
  )
  if (!row) return <Loading query={r} />
  const active = !terminal.includes(row.status)
  function verify() {
    perform(async () => {
      const v = await api('/v1/runs/' + id + '/verify', write('POST'))
      scope.setReport(v.id)
      go('Verification Reports')
    })
  }
  return (
    <section className="card">
      <div className="sectionHead">
        <h2>
          {row.name} · v{row.version}
        </h2>
        <Status status={row.status} />
      </div>
      <small>
        {row.id} · {row.duration == null ? 'Waiting for worker' : fmt(row.duration) + ' seconds'} · Seed{' '}
        {row.seed}
      </small>
      <Loading query={r} />
      <Loading query={config} />
      <RunTime row={row} active={active} />
      {row.error && (
        <details open className="error">
          <summary>Execution error</summary>
          <pre>{row.error}</pre>
        </details>
      )}
      <ol className="timeline">
        {row.events.map((e, i) => (
          <li key={i}>
            {pretty(e.status)} · {new Date(e.at).toLocaleTimeString()}
            <p>{e.message}</p>
          </li>
        ))}
      </ol>
      {row.logs && <LogView text={row.logs} />}
      {active && (
        <button
          className="danger"
          disabled={busy || row.status === 'cancelling'}
          onClick={() => perform(() => api('/v1/runs/' + id + '/cancel', write('POST')))}
        >
          Cancel run
        </button>
      )}
      {row.status === 'completed' && (
        <>
          <Results row={row} />
          <h3>Scientific verification</h3>
          <div className="row">
            <Status status={row.verification_status} />
            <button disabled={busy} onClick={verify}>
              {row.verification_id ? 'Open verification' : 'Verify claim'}
            </button>
          </div>
        </>
      )}
      <Inspect title="Saved configuration" data={config.data?.config} />
      <Inspect title="Execution manifest" data={row.manifest} />
      <div className="row">
        {row.artifacts.map((a) => (
          <a download key={a.name} href={'/api/v1/runs/' + id + '/artifacts/' + a.name}>
            {a.name}
          </a>
        ))}
      </div>
      {!active && (
        <div className="row actionBar">
          <button
            className="secondary"
            onClick={() => {
              scope.setPlan(row.plan_id)
              go('Experiment Studio')
            }}
          >
            Open current plan
          </button>
          {config.data?.status === 'approved' && (
            <button
              disabled={busy}
              onClick={() =>
                perform(async () => {
                  const next = await api(
                    '/v1/experiments/' + row.plan_id + '/execute',
                    write('POST', { fingerprint: config.data?.fingerprint }),
                  )
                  scope.setRun(next.id)
                })
              }
            >
              Rerun approved version
            </button>
          )}
        </div>
      )}
    </section>
  )
}
export function History(scope: Scope) {
  const [q, set] = useState(''),
    [status, filter] = useState(''),
    [offset, move] = useState(0),
    [ids, compare] = useState<string[]>([])
  const history = useData<List<Run>>(
    '/runs?workspace_id=' +
      scope.wid +
      '&q=' +
      encodeURIComponent(q) +
      '&status=' +
      status +
      '&limit=12&offset=' +
      offset,
    3000,
  )
  const rows = history.data?.items || [],
    checked = rows.filter((r) => ids.includes(r.id)),
    metrics = Array.from(new Set(checked.flatMap((r) => Object.keys(r.metrics))))
  return (
    <>
      {scope.run && <Monitor key={scope.run} scope={scope} id={scope.run} />}
      <section className="card">
        <h2>Run ledger</h2>
        <div className="labGrid">
          <label>
            Find experiments
            <input
              value={q}
              onChange={(e) => {
                set(e.target.value)
                move(0)
              }}
            />
          </label>
          <label>
            Run state
            <select
              value={status}
              onChange={(e) => {
                filter(e.target.value)
                move(0)
              }}
            >
              <option value="">All states</option>
              {selectOptions([
                'queued',
                'preparing_sandbox',
                'running',
                'evaluating',
                'cancelling',
                ...terminal,
              ])}
            </select>
          </label>
        </div>
        <Loading query={history} />
        {history.data?.total === 0 && <p>No executions match this view.</p>}
        {rows.map((r) => (
          <div key={r.id} className="labLine">
            <div>
              <button className="textButton" onClick={() => scope.setRun(r.id)}>
                {r.name} · v{r.version} · {new Date(r.created_at).toLocaleString()}
              </button>
              <p>
                {r.paper} · {r.dataset} v{r.dataset_version} · {pretty(r.algorithm)} · seed {r.seed}
              </p>
              <small>
                {Object.entries(r.metrics)
                  .map(([k, v]) => k + ' ' + fmt(v.value))
                  .join(' · ')}
              </small>
            </div>
            <div className="row">
              <Status status={r.status} />
              <Status status={r.verification_status} />
              <label>
                <input
                  type="checkbox"
                  checked={ids.includes(r.id)}
                  onChange={(e) => compare(e.target.checked ? [...ids, r.id] : ids.filter((k) => k !== r.id))}
                />
                Compare
              </label>
            </div>
          </div>
        ))}
        <Pager total={history.data?.total || 0} offset={offset} set={move} />
        {checked.length > 1 && (
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>Run</th>
                  {metrics.map((k) => (
                    <th key={k}>{pretty(k)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {checked.map((r) => (
                  <tr key={r.id}>
                    <td>
                      {r.name} · {r.id.slice(0, 8)}
                    </td>
                    {metrics.map((k) => (
                      <td key={k}>{fmt(r.metrics[k]?.value)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
            <small>Check dataset versions, seeds and protocols before interpreting differences.</small>
          </div>
        )}
      </section>
    </>
  )
}
export function Reports(scope: Scope) {
  const [offset, move] = useState(0)
  const list = useData<List<RecordView>>(
      '/verifications?workspace_id=' + scope.wid + '&limit=12&offset=' + offset,
    ),
    id = scope.report || list.data?.items[0]?.id
  const q = useData<RecordView>('/verifications/' + id, undefined, !!id)
  const z = q.data
  const { go, api, perform, busy } = useLab()
  const [advice, showAdvice] = useState<{
    id: string
    issues: RecordView['discrepancies']
    citations: Reference['evidence']
  }>()
  return (
    <>
      <section className="card">
        <Loading query={list} />
        {list.data?.total === 0 ? (
          <p>Verify a completed run in Experiment History to create a report.</p>
        ) : (
          <label>
            Saved report
            <select value={id || ''} onChange={(e) => scope.setReport(e.target.value)}>
              {list.data?.items.map((v) => (
                <option key={v.id} value={v.id}>
                  {pretty(v.status)} · {new Date(v.created_at).toLocaleString()} · {v.run_id.slice(0, 8)}
                </option>
              ))}
            </select>
          </label>
        )}
        <Pager total={list.data?.total || 0} offset={offset} set={move} />
      </section>
      {id && <Loading query={q} />}
      {z && (
        <>
          <section className="card">
            <div className="sectionHead">
              <h2>Verification outcome</h2>
              <Status status={z.status} />
            </div>
            {z.claims.map((claim, i) => (
              <blockquote key={i}>
                <p>{claim.reported.claim_text}</p>
                {claim.evidence.map((e) => (
                  <p key={e.evidence_text}>
                    <small>Source · page {e.page_number}</small>
                    <br />
                    {e.evidence_text}
                  </p>
                ))}
              </blockquote>
            ))}
            {z.comparison.map((c, i) => (
              <article key={i}>
                <h3>
                  {pretty(c.metric || 'Unreported metric')} · {pretty(c.status)}
                </h3>
                <Values
                  data={{
                    published: fmt(c.original_value) + ' ' + (c.original_unit || ''),
                    measured: c.difference
                      ? fmt(c.difference.observed) + ' ' + (c.original_unit || '')
                      : fmt(c.measured),
                    signed_difference: fmt(c.difference?.signed),
                    absolute_difference: fmt(c.difference?.absolute),
                    tolerance: fmt(c.difference?.tolerance),
                  }}
                />
                <p>
                  {c.difference
                    ? 'Differences and tolerance in ' + c.difference.unit
                    : 'No compatible numerical comparison'}{' '}
                  · {pretty(c.comparability.grade)}
                </p>
                {c.difference && (
                  <>
                    <small>Native measurement · {fmt(c.measured)}</small>
                    <Delta difference={c.difference} />
                  </>
                )}
                {c.explanation.map((x) => (
                  <p className="muted" key={x}>
                    {pretty(x)}
                  </p>
                ))}
                <Inspect title="Comparison details and repeated runs" data={c} />
              </article>
            ))}
            <Exports url={'/verifications/' + id + '/export'} />
          </section>
          <section className="card">
            <h2>Discrepancies and limitations</h2>
            <details>
              <summary>Optional model explanation</summary>
              <p className="muted">
                The configured provider receives metric differences, issue labels and paper excerpts. It can
                select existing hypotheses and citations only.
              </p>
              <button
                disabled={busy}
                className="secondary"
                onClick={() =>
                  perform(async () =>
                    showAdvice({
                      id: z.id,
                      ...(await api('/v1/verifications/' + z.id + '/explain', write('POST'))),
                    }),
                  )
                }
              >
                Prioritize explanations
              </button>
              {advice?.id === z.id && (
                <>
                  <h3>Model-selected hypotheses</h3>
                  {advice.issues.map((x, i) => (
                    <p key={i}>
                      {pretty(x.setting)} · {x.recommendation}
                    </p>
                  ))}
                  {advice.citations.map((e) => (
                    <blockquote key={e.evidence_text}>
                      Page {e.page_number} · {e.evidence_text}
                    </blockquote>
                  ))}
                </>
              )}
            </details>
            {z.configuration.methodology_deviations.map((d) => (
              <p key={d}>{d}</p>
            ))}
            {z.discrepancies.map((d, i) => (
              <details key={i}>
                <summary>
                  {pretty(d.setting)} · {d.basis}
                </summary>
                <p>{d.recommendation}</p>
                <pre>{JSON.stringify(d.evidence, null, 2)}</pre>
              </details>
            ))}
            {z.limitations.map((t) => (
              <p className="muted" key={t}>
                {t}
              </p>
            ))}
            <button
              className="secondary"
              onClick={() => {
                scope.setRun(z.run_id)
                go('Experiment History')
              }}
            >
              Inspect measured run
            </button>
          </section>
        </>
      )}
    </>
  )
}

function Fraction({ initial }: { initial: number }) {
  const [value, set] = useState(String(initial))
  return (
    <div className="fraction">
      <label>
        Test fraction
        <input
          type="number"
          name="test"
          step="any"
          required
          min={0.000001}
          max={0.999999}
          value={value}
          onChange={(e) => set(e.target.value)}
        />
      </label>
      <input
        aria-label="Adjust test fraction"
        type="range"
        min={0.01}
        max={0.99}
        step={0.01}
        value={value}
        onChange={(e) => set(e.target.value)}
      />
    </div>
  )
}
function StudioSteps({
  initial = false,
  review = false,
  hasData = true,
}: {
  initial?: boolean
  review?: boolean
  hasData?: boolean
}) {
  const steps = [
    'Claim',
    'Dataset',
    'Quality',
    'Algorithm',
    'Preprocessing',
    'Split',
    'Metrics',
    'Plan',
    'Code',
    'Approval',
  ]
  const ids = [
    'claim',
    'dataset',
    'quality',
    'algorithm',
    'processing',
    'split',
    'metrics',
    'plan',
    'code',
    'approval',
  ]
  const [current, set] = useState(review ? 3 : 0)
  return (
    <div className="steps" role="group" aria-label="Experiment stages">
      {steps.map((s, i) => {
        const target = (!review && i > 2 ? 'draft-' : '') + ids[i]
        return (
          <button
            type="button"
            key={s}
            disabled={!review && (i > 7 || (!initial && i > 3 && i < 7) || (!hasData && i === 2))}
            aria-current={current === i ? 'step' : undefined}
            onClick={() => {
              const node = document.getElementById(target)
              if (!node) return
              set(i)
              node.tabIndex = -1
              node.focus({ preventScroll: true })
              node.scrollIntoView({ block: 'center' })
            }}
          >
            <b>{String(i + 1).padStart(2, '0')}</b>
            {s}
          </button>
        )
      })}
    </div>
  )
}

function RunTime({ row, active }: { row: Run; active: boolean }) {
  const [now, set] = useState(Date.now)
  useEffect(() => {
    if (!active) return
    const id = setInterval(() => set(Date.now()), 1000)
    return () => clearInterval(id)
  }, [active])
  if (!active) return null
  const seconds = Math.max(0, Math.floor((now - Date.parse(row.created_at)) / 1000))
  return (
    <div className="selection row">
      <progress aria-label="Execution pending" /> {seconds} s since submission · refreshing every 2 s
    </div>
  )
}
export function LogView({ text }: { text: string }) {
  const [q, set] = useState(''),
    [filter, pick] = useState('')
  const lines = text
    .split('\n')
    .filter(
      (line) =>
        line.toLowerCase().includes(q.toLowerCase()) && (!filter || line.toUpperCase().includes(filter)),
    )
  return (
    <div className="logView">
      <div className="row">
        <input
          type="search"
          placeholder="Search log lines"
          aria-label="Search log lines"
          value={q}
          onChange={(e) => set(e.target.value)}
        />
        <select aria-label="Log level keyword" value={filter} onChange={(e) => pick(e.target.value)}>
          <option value="">All log lines</option>
          {['ERROR', 'WARN', 'INFO', 'DEBUG'].map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <small>{lines.length} lines</small>
      </div>
      <pre tabIndex={0}>{lines.join('\n') || 'No matching log lines'}</pre>
    </div>
  )
}
function Delta({
  difference: d,
}: {
  difference: NonNullable<RecordView['comparison'][number]['difference']>
}) {
  const [scale, mode] = useState('Values')
  const span = Math.max(d.absolute, d.tolerance, 1e-10) * 1.25
  const pct = (v: number) => 50 + (50 * v) / span + '%'
  return (
    <div className="deltaBox">
      <div className="sectionHead">
        <b>
          {d.within ? 'Within' : 'Outside'} numerical tolerance · {d.unit}
        </b>
        <select aria-label="Comparison units" value={scale} onChange={(e) => mode(e.target.value)}>
          <option>Values</option>
          <option>Deviation</option>
        </select>
      </div>
      <div className="tolerance" aria-hidden>
        <i style={{ left: pct(-d.tolerance), right: pct(-d.tolerance) }} />
        <b />
        <span style={{ left: pct(d.signed) }} />
      </div>
      <div className="row">
        <strong>│ Published {scale === 'Values' ? d.published : 0}</strong>
        <strong>● Observed {scale === 'Values' ? d.observed : d.signed}</strong>
        <small>Shaded band ±{d.tolerance}</small>
      </div>
      <small>Protocol evidence and comparability also determine the verdict.</small>
    </div>
  )
}
