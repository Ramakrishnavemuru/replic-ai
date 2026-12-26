import { useState, useRef, useEffect } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { ChevronLeft, ChevronRight, Download, ZoomIn, ZoomOut } from 'lucide-react'
import {
  Loading,
  Status,
  useData,
  useLab,
  active,
  pretty,
  tags,
  write,
  Pager,
  type List,
  type Paper,
} from './context'
import { Evidence, Claims, type Citation } from './Claims'

type Page = {
  page_number: number
  text: string
  elements: {
    id: number
    section: string | null
    method: string
    confidence: number | null
    warnings: string[]
    text: string
  }[]
}
type Summary = {
  status: string
  model: string
  facts: Array<{ field: string; value: string; basis: string; reference: Citation }>
  missing_fields: string[]
}
type Readiness = {
  classification: string
  available: number
  total: number
  checklist: { label: string; available: boolean; reference: Citation | null }[]
}
type Artifact = {
  id: number
  page_number: number
  caption: string | null
  warnings: string[]
  columns: (string | null)[]
  rows: (string | null)[][]
}
import { PaperResearch } from './Research'
const tabs = ['Overview', 'Page text', 'Claims', 'Readiness', 'Tables', 'Figures', 'Processing']
function MetadataForm({ p, close }: { p: Paper; close: () => void }) {
  const { perform, api, busy } = useLab()
  const [data, set] = useState({
    ...p,
    authors: p.authors.join('; '),
    year: String(p.year || ''),
    tags: p.tags.join(', '),
    doi: p.doi || '',
    source_url: p.source_url || '',
  })
  const fields = [
    'title',
    'authors',
    'doi',
    'year',
    'venue',
    'language',
    'tags',
    'source_url',
    'abstract',
  ] as const
  return (
    <form
      className="card"
      onSubmit={(e) => {
        e.preventDefault()
        const changes = {
          ...Object.fromEntries(fields.map((key) => [key, data[key]])),
          authors: data.authors
            .split(';')
            .map((a) => a.trim())
            .filter(Boolean),
          tags: tags(data.tags),
          doi: data.doi.trim() || null,
          source_url: data.source_url.trim() || null,
          year: data.year ? Number(data.year) : null,
        }
        const updates = Object.fromEntries(
          Object.entries(changes).filter(
            ([key, v]) => JSON.stringify(v) !== JSON.stringify(p[key as keyof Paper]),
          ),
        )
        perform(async () => {
          await api('/v1/papers/' + p.id, write('PATCH', updates))
          close()
        }, 'Metadata saved')
      }}
    >
      <h2>Edit paper metadata</h2>
      {fields.map((k) => (
        <label key={k}>
          {k === 'authors'
            ? 'Authors (semicolon separated)'
            : k === 'tags'
              ? 'Tags (comma separated)'
              : k === 'doi'
                ? 'DOI'
                : pretty(k)}
          {k === 'abstract' ? (
            <textarea value={data[k]} rows={5} onChange={(e) => set({ ...data, [k]: e.target.value })} />
          ) : (
            <input
              required={k === 'title'}
              value={data[k]}
              onChange={(e) => set({ ...data, [k]: e.target.value })}
            />
          )}
        </label>
      ))}
      <div className="row">
        <button disabled={busy}>Save metadata</button>
        <button className="secondary" type="button" onClick={close}>
          Cancel
        </button>
        <button
          type="button"
          className="secondary"
          disabled={busy || !data.doi}
          onClick={() =>
            perform(async () => {
              const item = await api('/v1/doi?doi=' + encodeURIComponent(data.doi))
              set({
                ...data,
                ...Object.fromEntries(Object.entries(item).filter(([, v]) => v)),
                authors: item.authors.join('; ') || data.authors,
                year: String(item.year || data.year),
              })
            }, 'Crossref metadata loaded. Review before saving.')
          }
        >
          Look up DOI
        </button>
      </div>
    </form>
  )
}

function PaperTable({ value, root }: { value: Artifact; root: string }) {
  const [q, search] = useState('')
  const [column, sort] = useState(-1)
  const [direction, reverse] = useState(1)
  const rows = value.rows.filter((row) => row.join(' ').toLowerCase().includes(q.toLowerCase()))
  if (column !== -1)
    rows.sort(
      (a, b) =>
        direction *
        String(a[column] ?? '').localeCompare(String(b[column] ?? ''), undefined, { numeric: true }),
    )
  return (
    <>
      <div className="row">
        <input
          aria-label="Filter rows"
          placeholder="Filter rows"
          value={q}
          onChange={(e) => search(e.target.value)}
        />
        <a href={root + '/tables/' + value.id + '/csv'}>CSV</a>
      </div>
      <div className="tableWrap">
        <table>
          <thead>
            <tr>
              {value.columns.map((name, i) => (
                <th key={i}>
                  <button
                    className="textButton"
                    onClick={() => {
                      sort(i)
                      reverse(column === i ? -direction : 1)
                    }}
                  >
                    {name ?? '—'} {i === column ? (direction === 1 ? '↑' : '↓') : '↕'}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>
                {row.map((cell, k) => (
                  <td key={k}>{cell ?? '—'}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {value.warnings.map((w) => (
        <small key={w}>{w}</small>
      ))}
    </>
  )
}
function Artifacts({ kind, path, jump }: { kind: string; path: string; jump: (n: number) => void }) {
  const [offset, set] = useState(0)
  const results = useData<List<Artifact>>(path + '/' + kind + '?limit=12&offset=' + offset)
  const root = '/api/v1' + path
  return (
    <>
      <Loading query={results} />
      {results.data?.items.map((v) => (
        <section className="artifact" key={v.id}>
          <button className="citation" onClick={() => jump(v.page_number)}>
            Page {v.page_number}
          </button>
          <p>{v.caption || 'No reliable caption'}</p>
          {kind === 'figures' ? (
            <img
              loading="lazy"
              alt={v.caption || 'Embedded image'}
              src={root + '/figures/' + v.id + '/image'}
            />
          ) : (
            <PaperTable value={v} root={root} />
          )}
        </section>
      ))}
      {results.data?.total === 0 && <p>No detectable {kind}.</p>}
      <Pager total={results.data?.total || 0} offset={offset} set={set} />
    </>
  )
}
export function Analysis({ id, initial = 1 }: { id: number; initial?: number }) {
  const { api, perform, busy, go } = useLab()
  const path = '/papers/' + id
  const [tab, set] = useState('Overview'),
    [edit, toggle] = useState(false),
    [page, turn] = useState(initial),
    [failedPreview, previewFailed] = useState(0),
    [zoom, scale] = useState(100)
  const [outline, showOutline] = useState(true),
    [inspect, showInspector] = useState(true),
    [split, adjust] = useState(45)
  const viewer = useRef<HTMLDivElement>(null)
  const client = useQueryClient()
  const status = useData<{
    status: string
    events: { id: number; status: string; message: string; created_at: string }[]
  }>(path + '/status', 1600)
  const state = status.data?.status
  const paper = useData<Paper>(path, state && active(state) ? 1500 : undefined)
  const summary = useData<Summary>(path + '/analysis')
  const ready = useData<Readiness>(path + '/readiness')
  const text = useData<List<Page>>(path + '/pages?limit=1&offset=' + (page - 1))
  useEffect(() => {
    if (state && !active(state))
      client.invalidateQueries({
        predicate: (q) => String(q.queryKey[1]).startsWith(path) && q.queryKey[1] !== path + '/status',
      })
  }, [state, path, client])
  const p = paper.data
  if (!p) return <Loading query={paper} />
  const pending = active(state || p.status)
  function jump(n: number) {
    turn(n)
    viewer.current?.scrollIntoView?.({ block: 'nearest' })
  }
  const ai = summary.data
  const content = text.data?.items[0]
  return (
    <>
      <div className="card">
        <div className="sectionHead">
          <div>
            <div className="row">
              <Status status={state || p.status} />
              {p.fixture && <small>Synthetic fixture</small>}
              <button className="textButton" onClick={() => go('Paper Library')}>
                Back to library
              </button>
            </div>
            <h2 className="paperTitle">{p.title}</h2>
            <small>
              {[p.authors.join(', '), p.venue, p.year, p.doi, p.language, p.tags.join(' · ')]
                .filter(Boolean)
                .join(' · ') || p.filename}
            </small>
          </div>
          <div className="row">
            <a className="iconLink" aria-label="Download original PDF" href={'/api/v1' + path + '/download'}>
              <Download size={16} />
            </a>
            <button disabled={pending} className="secondary" onClick={() => toggle(!edit)}>
              Edit metadata
            </button>
          </div>
        </div>
        {p.edited_fields.length > 0 && (
          <p className="muted">User-edited fields · {p.edited_fields.join(', ')}</p>
        )}
        {p.error && <p className="error">{p.error}</p>}
        {['failed', 'partially_completed', 'legacy'].includes(p.status) && (
          <button
            disabled={busy || pending}
            onClick={() =>
              perform(async () => {
                await api('/v1' + path + '/retry', write('POST'))
              }, 'Queued for processing')
            }
          >
            {p.status === 'legacy' ? 'Analyze existing paper' : 'Retry processing'}
          </button>
        )}
      </div>
      {edit && <MetadataForm p={p} close={() => toggle(false)} />}
      <div className="row readTools">
        <button aria-pressed={outline} onClick={() => showOutline(!outline)}>
          Outline
        </button>
        <button aria-pressed={inspect} onClick={() => showInspector(!inspect)}>
          Inspector
        </button>
        {inspect && (
          <input
            type="range"
            aria-label="Inspector width"
            min="32"
            max="58"
            value={split}
            onChange={(e) => adjust(+e.target.value)}
          />
        )}
        <button
          className="textButton"
          onClick={() =>
            go('Research Assistant', {
              papers: [id],
              question: 'What evidence supports the findings on page ' + page + ' of ' + p.title + '?',
            })
          }
        >
          Ask about page {page}
        </button>
        <button className="textButton" onClick={() => go('Paper Comparison', { papers: [id] })}>
          Compare with…
        </button>
      </div>
      <div
        className="analysisGrid"
        style={{
          gridTemplateColumns:
            (outline ? 'minmax(135px, .36fr) ' : '') +
            (inspect ? (100 - split) / 50 + 'fr ' + split / 50 + 'fr' : 'minmax(0,1fr)'),
        }}
      >
        {outline && <Outline path={path} page={page} jump={jump} />}
        <div ref={viewer} className="reader card">
          <div className="row">
            <button
              className="secondary"
              aria-label="Previous page"
              disabled={page <= 1}
              onClick={() => turn(page - 1)}
            >
              <ChevronLeft size={15} />
            </button>
            <span>
              Page {page} of {p.pages}
            </span>
            <button
              className="secondary"
              aria-label="Next page"
              disabled={page === p.pages}
              onClick={() => turn(page + 1)}
            >
              <ChevronRight size={15} />
            </button>
            <button
              className="secondary"
              aria-label="Zoom out"
              disabled={zoom === 75}
              onClick={() => scale(zoom - 25)}
            >
              <ZoomOut size={15} />
            </button>
            <button
              className="secondary"
              aria-label="Zoom in"
              disabled={zoom >= 250}
              onClick={() => scale(zoom + 25)}
            >
              <ZoomIn size={15} />
            </button>
            {document.fullscreenEnabled && (
              <button
                className="secondary"
                onClick={() =>
                  document.fullscreenElement ? document.exitFullscreen() : viewer.current?.requestFullscreen()
                }
              >
                Fullscreen
              </button>
            )}
          </div>
          {failedPreview === page && (
            <p role="alert" className="error">
              Preview unavailable. Check your connection or download the original PDF.
            </p>
          )}
          <div className="pageImage">
            <img
              key={page}
              onError={() => previewFailed(page)}
              onLoad={() => previewFailed(0)}
              alt={'Original PDF page ' + page}
              style={{ width: zoom + '%' }}
              src={'/api/v1' + path + '/preview/' + page}
            />
          </div>
        </div>
        <section hidden={!inspect} className="card findings">
          <nav aria-label="Analysis tabs">
            {tabs.map((t) => (
              <button key={t} aria-pressed={tab === t} onClick={() => set(t)}>
                {t}
              </button>
            ))}
          </nav>
          <Loading query={status} />
          {tab === 'Overview' && (
            <>
              <PaperResearch id={p.id} />
              <h3>Abstract</h3>
              <p>{p.abstract || 'No abstract identified.'}</p>
              <div className="sectionHead">
                <h3>Model-generated analysis</h3>
                <button
                  disabled={busy || pending}
                  onClick={() =>
                    perform(async () => {
                      await api('/v1' + path + '/claims/extract', write('POST'))
                    }, 'Claim extraction queued')
                  }
                >
                  Extract claims
                </button>
              </div>
              <Loading query={summary} />
              {ai && (
                <>
                  <p className="muted">
                    {pretty(ai.status)} {ai.model}{' '}
                    {ai.status === 'configuration_required' &&
                      '· Configure an LLM on the server to generate claims.'}
                  </p>
                  {ai.facts.map((f, i) => (
                    <div key={i}>
                      <h3>
                        {pretty(f.field)} <small>{f.basis}</small>
                      </h3>
                      <p>{f.value}</p>
                      <Evidence value={f.reference} onPage={jump} />
                    </div>
                  ))}
                  <details>
                    <summary>Information not identified</summary>
                    <p>{ai.missing_fields.map(pretty).join(', ')}</p>
                  </details>
                </>
              )}
            </>
          )}
          {tab === 'Page text' && (
            <>
              <h3>Page {page}</h3>
              <Loading query={text} />
              {content?.elements.length ? (
                content.elements.map((el) => (
                  <section className="element" key={el.id}>
                    <small>
                      {el.section || 'Unclassified'} · {el.method}{' '}
                      {el.confidence != null && el.confidence + '% confidence'}
                    </small>
                    <p>{el.text}</p>
                    {el.warnings.map((w) => (
                      <small key={w}>{w} </small>
                    ))}
                  </section>
                ))
              ) : (
                <p>{content?.text || 'No extracted text on this page.'}</p>
              )}
            </>
          )}
          {tab === 'Claims' && <Claims paper={id} onPage={jump} />}
          {tab === 'Readiness' && (
            <>
              <Loading query={ready} />
              {ready.data && (
                <>
                  <h3>{ready.data.classification}</h3>
                  <p>
                    {ready.data.available} of {ready.data.total} details found. This measures reporting
                    completeness only.
                  </p>
                  {ready.data.checklist.map((item) => (
                    <div className="readiness" key={item.label}>
                      <div className="lineItem">
                        {item.label}
                        <Status status={item.available ? 'found' : 'missing'} />
                      </div>
                      {item.reference && <Evidence value={item.reference} onPage={jump} />}
                    </div>
                  ))}
                </>
              )}
            </>
          )}
          {['Tables', 'Figures'].includes(tab) && (
            <Artifacts key={tab} kind={tab.toLowerCase()} path={path} jump={jump} />
          )}
          {tab === 'Processing' && (
            <>
              <h3>Processing history</h3>
              <small>{p.duration_ms == null ? 'Duration pending' : p.duration_ms + ' ms'}</small>
              {status.data?.events.map((v) => (
                <div key={v.id} className="lineItem">
                  <span>
                    {pretty(v.status)} {v.message}
                  </span>
                  <small>{new Date(v.created_at).toLocaleString()}</small>
                </div>
              ))}
            </>
          )}
        </section>
      </div>
    </>
  )
}

function Outline({ path, page, jump }: { path: string; page: number; jump: (v: number) => void }) {
  const { api } = useLab()
  const [term, find] = useState('')
  const pages = useQuery({
    queryKey: ['lab', path + '/outline'],
    queryFn: async ({ signal }) => {
      const rows: { n: number; sections: string; text: string }[] = []
      for (;;) {
        const data: List<Page> = await api('/v1' + path + '/pages?limit=25&offset=' + rows.length, { signal })
        if (!data.items?.length) break
        for (const pg of data.items)
          rows.push({
            n: pg.page_number,
            sections: [...new Set(pg.elements.map((e) => e.section).filter(Boolean))].join(' · '),
            text: pg.text || '',
          })
        if (data.items.length < 25 || !Number.isSafeInteger(data.total) || rows.length >= data.total) break
      }
      return rows
    },
  })
  const matches = pages.data?.filter((x) =>
    (x.text + ' ' + x.sections).toLowerCase().includes(term.trim().toLowerCase()),
  )
  return (
    <aside className="card outline">
      <h3>Document</h3>
      <input
        type="search"
        value={term}
        onChange={(e) => find(e.target.value)}
        placeholder="Find in PDF"
        aria-label="Search extracted document text"
      />
      <Loading query={pages} />
      <small aria-live="polite">{matches?.length ?? '…'} pages · extracted text</small>
      <div>
        {matches?.map((x) => {
          const at = x.text.toLowerCase().indexOf(term.trim().toLowerCase())
          return (
            <button key={x.n} aria-current={page === x.n ? 'page' : undefined} onClick={() => jump(x.n)}>
              <img loading="lazy" alt="" src={'/api/v1' + path + '/preview/' + x.n} />
              <strong>p. {x.n}</strong>
              <small>
                {term.trim() && at >= 0 ? (
                  <>
                    {x.text.slice(Math.max(0, at - 24), at)}
                    <mark>{x.text.slice(at, at + term.trim().length)}</mark>
                    {x.text.slice(at + term.trim().length, at + term.trim().length + 38)}
                  </>
                ) : (
                  x.sections
                )}
              </small>
            </button>
          )
        })}
      </div>
    </aside>
  )
}
