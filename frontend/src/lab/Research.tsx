import { lazy, Suspense, useState, useRef, useEffect } from 'react'
import { useDebounced } from './context'
const ScientificText = lazy(() => import('./ScientificText'))
function AnswerText({ text }: { text: string }) {
  return (
    <Suspense fallback={<p>{text}</p>}>
      <ScientificText text={text} />
    </Suspense>
  )
}
import { BookOpen, ArrowUpRight, RotateCw, FileText, Download } from 'lucide-react'
import { useData, useLab, type List, type Paper, Loading, Pager, pretty, Status, write } from './context'
import './research.css'

export type Evidence = {
  chunk_id: string
  paper_id: number
  paper_title: string
  page_number: number
  section: string
  content_type: string
  evidence_text: string
  figure_id?: number
  columns?: string[]
  row?: string[]
  relationships?: { kind: string; mention: string }[]
}
export type Study = { id: string; title: string; paper_ids: number[]; categories: string[] }
type Job = {
  status: string
  count: number
  paper_id: number
  title: string
  details?: { warnings: string[] }
  vector_ready: boolean
  graph_ready: boolean
}
type Stats = {
  indexed: number
  chunks: number
  conversations: number
  entities: number
  relationships: number
  comparisons: number
  gaps: number
  conflicts: number
  discovered: number
  recent: string[]
  jobs: Job[]
}

export function Source({ item, label }: { item: Evidence; label?: string }) {
  const { open, project } = useLab()
  const [shown, set] = useState(false)
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    if (!shown || !dialog.current) return
    const el = dialog.current
    if (el.showModal) el.showModal()
    else el.open = true
    return () => el.close?.()
  }, [shown])
  if (!item) return null
  const root = '/api/v1/papers/' + item.paper_id
  return (
    <>
      <button type="button" className="citation" onClick={() => set(true)}>
        <BookOpen size={13} /> {label || item.paper_title + ' · p. ' + item.page_number}
      </button>
      {shown && (
        <dialog
          ref={dialog}
          onCancel={() => set(false)}
          className="sourceDialog"
          aria-label="Source evidence"
          onKeyDown={(e) => {
            if (e.key === 'Escape') set(false)
          }}
        >
          <div className="sectionHead">
            <div>
              <p className="eyebrow">SOURCE EVIDENCE · PAGE {item.page_number}</p>
              <h2>{item.paper_title}</h2>
            </div>
            <button autoFocus className="secondary" onClick={() => set(false)}>
              Close source
            </button>
          </div>
          <div className="sourceGrid">
            <div>
              <Status status={item.content_type} /> <small>{item.section}</small>
              <blockquote>
                <p>{item.evidence_text}</p>
              </blockquote>
              {item.columns && (
                <div className="tableWrap">
                  <table>
                    <thead>
                      <tr>
                        {item.columns.map((c, i) => (
                          <th key={i}>{c}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        {item.row?.map((v, i) => (
                          <td key={i}>{v}</td>
                        ))}
                      </tr>
                    </tbody>
                  </table>
                </div>
              )}
              {item.figure_id && (
                <>
                  <img src={root + '/figures/' + item.figure_id + '/image'} alt="Cited figure" />
                  <small>Check values against the original figure.</small>
                </>
              )}
              {item.relationships?.map((edge, i) => (
                <p key={i}>
                  {pretty(edge.kind)} · {edge.mention}
                </p>
              ))}
              <button
                className="secondary"
                onClick={() => open(item.paper_id, project!.id, item.page_number)}
              >
                Open in Paper Analysis <ArrowUpRight size={14} />
              </button>
            </div>
            <img src={root + '/preview/' + item.page_number} alt={'Cited PDF page ' + item.page_number} />
          </div>
        </dialog>
      )}
    </>
  )
}

export function toggle<T>(ids: T[], value: T) {
  return ids.includes(value) ? ids.filter((x) => x !== value) : [...ids, value]
}
export function Picker({
  ids,
  set,
  max = 10,
}: {
  ids: number[]
  set: (value: number[]) => void
  max?: number
}) {
  const { project, go } = useLab()
  const [offset, page] = useState(0)
  const [word, filter] = useState('')
  const needle = useDebounced(word)
  const list = useData<List<Paper>>(
    '/workspaces/' +
      project!.id +
      '/papers?limit=12&offset=' +
      offset +
      (needle ? '&q=' + encodeURIComponent(needle) : ''),
  )
  return (
    <div className="rpPicker">
      <div className="sectionHead">
        <h3>Source papers</h3>
        <small>{ids.length} selected</small>
      </div>
      <input
        aria-label="Search source papers"
        type="search"
        value={word}
        placeholder="Filter papers"
        onChange={(e) => {
          filter(e.target.value)
          page(0)
        }}
      />
      <Loading query={list} />
      {list.data?.items?.map((p) => (
        <label className="check" key={p.id}>
          <input
            type="checkbox"
            checked={ids.includes(p.id)}
            disabled={ids.length >= max && !ids.includes(p.id)}
            onChange={() => set(toggle(ids, p.id))}
          />
          {p.title}
        </label>
      ))}
      {!list.data?.total && (
        <button className="textButton" onClick={() => go('Paper Library')}>
          Add papers to the library
        </button>
      )}
      <Pager total={list.data?.total || 0} offset={offset} set={page} />
    </div>
  )
}

export function Exports({ url }: { url: string }) {
  return (
    <div className="row export">
      <Download size={15} />
      {['csv', 'json', 'markdown', 'pdf'].map((f) => (
        <a key={f} download href={'/api/v1' + url + (url.includes('?') ? '&' : '?') + 'format=' + f}>
          {f.toUpperCase()}
        </a>
      ))}
    </div>
  )
}

export function download(data: unknown) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }))
  a.download = 'research-answer.json'
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

function Retry({ id }: { id: number }) {
  const { api, perform, busy } = useLab()
  return (
    <button
      className="secondary"
      disabled={busy}
      onClick={() => perform(() => api('/v1/papers/' + id + '/reindex', write('POST')), 'Index job queued')}
    >
      <RotateCw size={13} /> Reindex
    </button>
  )
}

export function ResearchSummary() {
  const { project } = useLab()
  const query = useData<Stats>('/workspaces/' + project?.id + '/index-stats', 15000, !!project)
  const d = query.data
  if (!project || !d?.jobs) return null
  return (
    <section className="card research">
      <p className="eyebrow">RESEARCH INTELLIGENCE · {project.name}</p>
      <div className="statStrip">
        {Object.entries({
          Indexed: d.indexed,
          Chunks: d.chunks,
          Conversations: d.conversations,
          Entities: d.entities,
          Relationships: d.relationships,
          Comparisons: d.comparisons,
          Gaps: d.gaps,
          Conflicts: d.conflicts,
          Discovered: d.discovered,
        }).map(([k, v]) => (
          <div key={k}>
            <strong>{v}</strong>
            <small>{k}</small>
          </div>
        ))}
      </div>
      {d.jobs
        .filter((j) => ['failed', 'outdated', 'partially_indexed'].includes(j.status))
        .map((j) => (
          <div className="rpLine" key={j.paper_id}>
            <div>
              {j.title} <Status status={j.status} />
              <br />
              <small>{j.details?.warnings?.join(' ')}</small>
            </div>
            <Retry id={j.paper_id} />
          </div>
        ))}
      {d.recent?.length > 0 && <p className="muted">Recently discovered · {d.recent.join(' • ')}</p>}
    </section>
  )
}

export function ResearchSettings() {
  const q = useData<Record<string, unknown>>('/research/settings')
  return (
    <details className="card research">
      <summary>Research services and retrieval limits</summary>
      <p className="muted">
        Server configuration is read-only here. Reindex papers after changing the embedding model.
      </p>
      <Loading query={q} />
      <div className="configGrid">
        {Object.entries(q.data || {}).map(([k, v]) => (
          <div key={k}>
            <small>{pretty(k)}</small>
            <p>{typeof v === 'object' ? JSON.stringify(v) : String(v || (v === false ? 'Disabled' : '—'))}</p>
          </div>
        ))}
      </div>
    </details>
  )
}

export function PaperResearch({ id }: { id: number }) {
  const { project, go } = useLab()
  const status = useData<Job>('/papers/' + id + '/index-status', 3500)
  const j = status.data
  const ready = ['completed', 'partially_indexed'].includes(j?.status || '')
  const graph = useData<{ nodes: { name: string; type: string }[] }>(
    '/papers/' + id + '/graph',
    undefined,
    ready,
  )
  const list = useData<List<Study>>('/comparisons?workspace_id=' + project?.id + '&paper_id=' + id)
  const related = useData<{ title: string; reasons: string[] }[]>(
    '/papers/' + id + '/related',
    undefined,
    ready,
  )
  return (
    <section className="research">
      <div className="rpLine">
        <div>
          <Status status={j?.status || 'not_indexed'} /> <small>{j?.count || 0} chunks</small>
        </div>
        <Retry id={id} />
      </div>
      <Loading query={status} />
      <small>{j?.details?.warnings?.join(' ')}</small>
      <details>
        <summary>Entities, limitations and related work</summary>
        {['Algorithm', 'Dataset', 'Evaluation Metric', 'Research Limitation'].map((k) => (
          <p key={k}>
            <b>{k}</b> ·{' '}
            {graph.data?.nodes
              .filter((n) => n.type === k)
              .map((n) => n.name)
              .join(', ') || 'None found'}
          </p>
        ))}
        <button className="textButton" onClick={() => go('Paper Comparison', { papers: [id] })}>
          Comparisons · {list.data?.total || 0}
        </button>
        {list.data?.items?.map((s) => (
          <p key={s.id}>{s.title}</p>
        ))}
        <h3>Related metadata</h3>
        {related.data?.map((p) => (
          <p key={p.title}>
            {p.title}
            <br />
            <small>{p.reasons.join(' · ')}</small>
          </p>
        ))}
        <button className="textButton" onClick={() => go('Research Discovery', { papers: [id] })}>
          Explore related papers
        </button>
      </details>
    </section>
  )
}

type Answer = {
  answer: string
  statements: { text: string; chunk_id: string }[]
  citations: Evidence[]
  evidence: Evidence[]
  retrieval_mode: string
  evidence_status: string
  warnings: string[]
  unresolved_questions: string[]
  trace: { methods: string[]; retrieval_ms: number; reranker: string }
}
type Message = { question: string; response: Answer; id: number }
export function Reply({ message }: { message: Message }) {
  const a = message.response
  return (
    <article className="reply">
      <div className="sectionHead">
        <h3>{message.question}</h3>
        <Status status={a.evidence_status + '_evidence'} />
      </div>
      {a.statements.length ? (
        a.statements.map((st, i) => (
          <div key={i} className="quote">
            <AnswerText text={st.text} />
            <Source item={a.citations.find((e) => e.chunk_id === st.chunk_id)!} />
          </div>
        ))
      ) : (
        <AnswerText text={a.answer} />
      )}
      {a.unresolved_questions.length > 0 && <small>Unresolved · {a.unresolved_questions.join(' · ')}</small>}
      {a.warnings.map((w) => (
        <p key={w} className="muted">
          {w}
        </p>
      ))}
      <small>
        {a.trace.methods.join(' + ') || 'No retrieval'} · Reranker {pretty(a.trace.reranker)} ·{' '}
        {Math.round(a.trace.retrieval_ms)} ms
      </small>
      <div className="rpLine">
        <details>
          <summary>All evidence ({a.evidence.length})</summary>
          {a.evidence.map((e) => (
            <div key={e.chunk_id}>
              <Source item={e} />
              <small>{pretty(e.content_type)}</small>
              <p>{e.evidence_text}</p>
            </div>
          ))}
        </details>
        <button className="textButton" onClick={() => download(message)}>
          Export answer
        </button>
      </div>
    </article>
  )
}
export function Assistant() {
  const { intent, go } = useLab()
  const { api, project, perform, busy } = useLab()
  const w = project!.id
  const [ids, set] = useState<number[]>(intent?.papers || []),
    [query, ask] = useState(intent?.question || ''),
    [mode, choose] = useState('automatic'),
    [thread, select] = useState(0),
    [tables, tab] = useState(true),
    [claims, claim] = useState(true),
    [rerank, rank] = useState(false)
  const [offset, page] = useState(0)
  const [pending, setPending] = useState<Evidence[]>([])
  const [quotes, setQuotes] = useState<{ text: string; chunk_id: string }[]>([])
  const root = '/research/conversations'
  const conversations = useData<List<{ id: number; title: string }>>(root + '?workspace_id=' + w)
  const history = useData<List<Message>>(
    root + '/' + thread + '?limit=12&offset=' + offset,
    undefined,
    !!thread,
  )
  function switchTo(id: number) {
    select(id)
    page(0)
  }
  function submit() {
    perform(async () => {
      const id =
        thread || (await api('/v1' + root, write('POST', { workspace_id: w, title: query.slice(0, 180) }))).id
      switchTo(id)
      try {
        await api(
          '/v1' + root + '/' + id + '/messages?stream=true',
          write('POST', {
            query,
            mode,
            paper_ids: ids,
            include_tables: tables,
            include_claims: claims,
            rerank,
          }),
          (event, data) => {
            if (event === 'evidence') setPending(data as Evidence[])
            if (event === 'statement')
              setQuotes((old) => [...old, data as { text: string; chunk_id: string }])
          },
        )
        ask('')
        if (thread) await history.refetch({ cancelRefetch: false })
      } finally {
        setPending([])
        setQuotes([])
      }
    })
  }
  return (
    <div className="research splitResearch">
      <aside className="card">
        <button className="secondary wide" onClick={() => switchTo(0)}>
          + New conversation
        </button>
        <h3>History</h3>
        <Loading query={conversations} />
        {!conversations.data?.total && <small>Your questions will appear here.</small>}
        {conversations.data?.items?.map((t) => (
          <button
            key={t.id}
            className={'thread ' + (t.id === thread ? 'chosen' : '')}
            onClick={() => switchTo(t.id)}
          >
            <FileText size={14} /> {t.title}
          </button>
        ))}
        {thread > 0 && (
          <button
            className="textButton"
            onClick={() => {
              if (confirm('Delete this conversation and its citations?'))
                perform(async () => {
                  await api('/v1' + root + '/' + thread, write('DELETE'))
                  switchTo(0)
                })
            }}
          >
            Delete conversation
          </button>
        )}
        <Picker ids={ids} set={set} max={50} />
        <small>{ids.length ? 'Only selected papers' : 'All indexed papers in ' + project!.name}</small>
      </aside>
      <section className="card">
        <p className="eyebrow">RESEARCH NOTEBOOK · {project!.name}</p>
        <h2>Ask the collection</h2>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            submit()
          }}
        >
          <label>
            Research question
            <textarea
              rows={3}
              value={query}
              maxLength={1500}
              onChange={(e) => ask(e.target.value)}
              placeholder="Which datasets and metrics did the papers report?"
            />
          </label>
          <div className="row">
            <label>
              Search strategy
              <select value={mode} onChange={(e) => choose(e.target.value)}>
                {Object.entries({
                  automatic: 'Automatic',
                  hybrid: 'Hybrid RAG',
                  keyword: 'BM25',
                  vector: 'Vector RAG',
                  graph: 'GraphRAG',
                  corrective: 'Corrective RAG',
                }).map(([v, l]) => (
                  <option key={v} value={v}>
                    {l}
                  </option>
                ))}
              </select>
            </label>
            <label className="check">
              <input type="checkbox" checked={tables} onChange={() => tab(!tables)} />
              Tables
            </label>
            <label className="check">
              <input type="checkbox" checked={claims} onChange={() => claim(!claims)} />
              Claims
            </label>
            <label className="check">
              <input type="checkbox" checked={rerank} onChange={() => rank(!rerank)} />
              Rerank
            </label>
            <button className="push" disabled={busy || query.trim().length < 2}>
              Ask collection
            </button>
          </div>
        </form>
        <div className="row followup">
          <button onClick={() => go('Paper Comparison', { papers: ids.slice(0, 10) })}>
            Compare methods
          </button>
          <button
            onClick={() =>
              ask('Which findings conflict across these papers, and where do the methods differ?')
            }
          >
            Investigate conflicts
          </button>
          <button onClick={() => go('Research Gaps', { papers: ids.slice(0, 10) })}>Explore gaps</button>
          <button onClick={() => go('Research Discovery', { papers: ids })}>Find related work</button>
          <button onClick={() => go('Experiment Studio', { papers: ids })}>Plan experiment</button>
        </div>
        <p className="muted">
          Answers quote retrieved sources. Inspect the original page before drawing conclusions.
        </p>
        {thread > 0 && (
          <>
            {pending.length > 0 && (
              <div aria-live="polite">
                <p>Checking citations across {pending.length} passages…</p>
                {pending.map((e) => (
                  <Source key={e.chunk_id} item={e} />
                ))}
                {quotes.map((x, i) => (
                  <p key={i}>{x.text}</p>
                ))}
              </div>
            )}
            <Loading query={history} />
            {history.data?.items?.map((m) => (
              <Reply key={m.id} message={m} />
            ))}
            <Pager total={history.data?.total || 0} offset={offset} set={page} />
          </>
        )}
      </section>
    </div>
  )
}
