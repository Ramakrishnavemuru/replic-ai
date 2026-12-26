import { useState } from 'react'
import { useData, useLab, Pager, Status, Loading, write, pretty, tags, type List } from './context'

export type Citation = { page_number: number; evidence_text: string; section?: string }
type Claim = {
  claim_id: string
  paper_id: number
  claim_text: string
  claim_type: string
  algorithm: string | null
  dataset: string | null
  metric: string | null
  reported_value: number | null
  unit: string | null
  experimental_settings: Record<string, unknown>
  basis: string
  review_status: string
  verification_status?: string
  testable: boolean
  edited: boolean
  source_references: Citation[]
  missing_information: string[]
}
const kinds = [
  'performance',
  'comparative',
  'methodological',
  'efficiency',
  'statistical',
  'general_conclusion',
]
export function Evidence({ value, onPage }: { value: Citation; onPage: (n: number) => void }) {
  return (
    <blockquote>
      <button className="citation" onClick={() => onPage(value.page_number)}>
        Page {value.page_number}
        {value.section ? ' · ' + value.section : ''}
      </button>
      <p>{value.evidence_text}</p>
    </blockquote>
  )
}
function Card({ c, onPage }: { c: Claim; onPage?: (n: number) => void }) {
  const { api, project, open, perform, busy, go } = useLab()
  const [editing, edit] = useState(false),
    [show, toggle] = useState(false)
  const path = '/claims/' + c.claim_id
  const revisions = useData<List<{ id: number; snapshot: Claim; created_at: string }> & { original: Claim }>(
    path + '/revisions',
    undefined,
    show,
  )
  function review(review_status: string) {
    perform(async () => {
      await api('/v1' + path + '/review', write('POST', { review_status }))
    }, 'Review saved')
  }
  return (
    <article className="card claimReview">
      <div className="row">
        <Status status={c.review_status} />
        <small>
          {pretty(c.claim_type)} · {c.testable ? 'Testable' : 'Not testable'} ·{' '}
          {c.verification_status && c.verification_status !== 'not_verified'
            ? pretty(c.verification_status)
            : 'Not verified'}
        </small>
      </div>
      <h3>{c.claim_text}</h3>
      <small>
        {c.edited ? 'User corrected' : 'Model extraction'} · {c.basis} · Paper #{c.paper_id}
      </small>
      <div className="factGrid">
        {['algorithm', 'dataset', 'metric'].map((k) => (
          <div key={k}>
            <small>{k}</small>
            <div>{String(c[k as keyof Claim] ?? 'Unreported')}</div>
          </div>
        ))}
        <div>
          <small>Result</small>
          <div>
            {c.reported_value ?? 'Unreported'} {c.unit}
          </div>
        </div>
      </div>
      {Object.keys(c.experimental_settings).length > 0 && (
        <p>
          Settings ·{' '}
          {Object.entries(c.experimental_settings)
            .map(([k, v]) => pretty(k) + ' = ' + v)
            .join(', ')}
        </p>
      )}
      {c.missing_information.length > 0 && (
        <p className="muted">Missing information · {c.missing_information.join(', ')}</p>
      )}
      {c.source_references.map((ref, i) => (
        <Evidence key={i} value={ref} onPage={onPage || ((n) => open(c.paper_id, project!.id, n))} />
      ))}
      <div className="row">
        {c.testable && (
          <button
            className="secondary"
            onClick={() => go('Experiment Studio', { papers: [c.paper_id], claim: c.claim_id })}
          >
            Plan experiment
          </button>
        )}
        <button disabled={busy || c.review_status === 'accepted'} onClick={() => review('accepted')}>
          Accept extraction
        </button>
        <button className="secondary" onClick={() => edit(!editing)}>
          {editing ? 'Cancel' : 'Edit claim'}
        </button>
        <button
          disabled={busy || c.review_status === 'rejected'}
          className="danger"
          onClick={() => review('rejected')}
        >
          Reject
        </button>
        <button className="textButton" onClick={() => toggle(!show)}>
          History
        </button>
      </div>
      {editing && (
        <form
          onSubmit={(e) => {
            e.preventDefault()
            const values = Object.fromEntries(new FormData(e.currentTarget))
            perform(async () => {
              const data = {
                ...values,
                reported_value: values.reported_value === '' ? null : Number(values.reported_value),
                testable: values.testable === 'on',
                missing_information: tags(String(values.missing_information)),
                experimental_settings: JSON.parse(String(values.experimental_settings)),
              }
              await api(
                '/v1' + path,
                write(
                  'PATCH',
                  Object.fromEntries(Object.entries(data).map(([k, v]) => [k, v === '' ? null : v])),
                ),
              )
              edit(false)
            }, 'Correction saved for review')
          }}
        >
          <label>
            Claim statement
            <textarea name="claim_text" required defaultValue={c.claim_text} />
          </label>
          <label>
            Type
            <select name="claim_type" defaultValue={c.claim_type}>
              {kinds.map((k) => (
                <option key={k} value={k}>
                  {pretty(k)}
                </option>
              ))}
            </select>
          </label>
          <div className="factGrid">
            {(['algorithm', 'dataset', 'metric', 'reported_value', 'unit'] as const).map((k) => (
              <label key={k}>
                {pretty(k)}
                <input
                  name={k}
                  type={k === 'reported_value' ? 'number' : 'text'}
                  step="any"
                  defaultValue={c[k] ?? ''}
                />
              </label>
            ))}
          </div>
          <label>
            Experimental settings (JSON)
            <textarea name="experimental_settings" defaultValue={JSON.stringify(c.experimental_settings)} />
          </label>
          <label>
            Missing information
            <input name="missing_information" defaultValue={c.missing_information.join(', ')} />
          </label>
          <label className="check">
            <input name="testable" type="checkbox" defaultChecked={c.testable} /> Experimentally testable
          </label>
          <button disabled={busy}>Save correction</button>
        </form>
      )}
      {show && (
        <>
          <Loading query={revisions} />
          {revisions.data && (
            <>
              <h3>Original model extraction</h3>
              <pre>{JSON.stringify(revisions.data.original, null, 2)}</pre>
              {revisions.data.items.map((r) => (
                <details key={r.id}>
                  <summary>
                    {r.snapshot.review_status} · {new Date(r.created_at).toLocaleString()}
                  </summary>
                  <pre>{JSON.stringify(r.snapshot, null, 2)}</pre>
                </details>
              ))}
            </>
          )}
        </>
      )}
    </article>
  )
}
export function Claims({ paper, onPage }: { paper?: number; onPage?: (n: number) => void }) {
  const { project } = useLab()
  const [q, search] = useState(''),
    [review, filter] = useState(''),
    [kind, type] = useState(''),
    [offset, move] = useState(0),
    [testable, setTestable] = useState('')
  const params = new URLSearchParams({
    q,
    limit: '12',
    offset: String(offset),
    workspace_id: String(project!.id),
  })
  for (const [k, v] of Object.entries({ kind, review, testable })) if (v) params.set(k, v)
  const list = useData<List<Claim>>((paper ? '/papers/' + paper : '') + '/claims?' + params, 4000)
  return (
    <div className="viewStack">
      <div className="filters">
        <input
          aria-label="Search claims"
          placeholder="Search claims"
          value={q}
          onChange={(e) => {
            search(e.target.value)
            move(0)
          }}
        />
        <select
          aria-label="Review status"
          value={review}
          onChange={(e) => {
            filter(e.target.value)
            move(0)
          }}
        >
          <option value="">All reviews</option>
          {['pending', 'accepted', 'rejected'].map((t) => (
            <option key={t}>{t}</option>
          ))}
        </select>
        <select
          aria-label="Claim type"
          value={kind}
          onChange={(e) => {
            type(e.target.value)
            move(0)
          }}
        >
          <option value="">All types</option>
          {kinds.map((t) => (
            <option key={t} value={t}>
              {pretty(t)}
            </option>
          ))}
        </select>
        <select
          aria-label="Testability"
          value={testable}
          onChange={(e) => {
            setTestable(e.target.value)
            move(0)
          }}
        >
          <option value="">Any testability</option>
          <option value="true">Testable</option>
          <option value="false">Not testable</option>
        </select>
      </div>
      <Loading query={list} />
      {list.data?.items.map((c) => (
        <Card key={c.claim_id} c={c} onPage={onPage} />
      ))}
      {list.data?.total === 0 && (
        <p className="muted">
          No matching claims. Open Paper Analysis to check the provider or run extraction.
        </p>
      )}
      <Pager total={list.data?.total || 0} offset={offset} set={move} />
    </div>
  )
}
