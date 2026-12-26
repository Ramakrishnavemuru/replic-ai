import { Modal } from './Shell'
import { Segments } from './Visuals'
import { useDebounced, usePreference } from './context'
import { useState } from 'react'
import { FileUp, Link2, Download, ArrowUpRight } from 'lucide-react'
import {
  useLab,
  useData,
  Loading,
  Status,
  Pager,
  active,
  write,
  pretty,
  type Capabilities,
  type Paper,
  type List,
} from './context'

type Batch = { items: Paper[]; errors: Array<{ filename: string; detail: string }> }
export function sendFiles(path: string, files: File[], token: string, progress: (n: number) => void) {
  return new Promise<Batch>((resolve, reject) => {
    const xhr = new XMLHttpRequest(),
      form = new FormData()
    for (const file of files) form.append('files', file)
    xhr.open('POST', '/api/v1' + path)
    if (token !== 'cookie') xhr.setRequestHeader('Authorization', 'Bearer ' + token)
    xhr.responseType = 'json'
    xhr.timeout = 240000
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) progress(Math.round((e.loaded * 100) / e.total))
    }
    xhr.onload = () => {
      if (xhr.status === 202 && xhr.response?.items) resolve(xhr.response)
      else reject(new Error(xhr.response?.detail || 'Upload failed. Check the file and server size limits.'))
    }
    xhr.onerror = xhr.ontimeout = () =>
      reject(new Error('Upload interrupted. Check the library before retrying.'))
    xhr.send(form)
  })
}
export function Library({ selectOnly = false }: { selectOnly?: boolean }) {
  const { project, token, api, perform, open, busy, go } = useLab()
  const [q, set] = useState(''),
    [tag, filter] = useState(''),
    [sort, order] = useState('newest'),
    [status, show] = useState(''),
    [offset, move] = useState(0)
  const [url, link] = useState(''),
    [progress, update] = useState<number | null>(null),
    [errors, report] = useState<string[]>([]),
    [drag, hover] = useState(false)
  const [mode, modeSet] = usePreference<string>('library', 'List')
  const [ids, pick] = useState<number[]>([]),
    [previous, remember] = useState<number[]>([])
  const [peek, inspect] = useState<Paper>()
  const search = useDebounced(q),
    tagName = useDebounced(tag)
  const caps = useData<Capabilities>('/system/capabilities')
  const path = '/workspaces/' + project!.id + '/papers'
  const query = useData<List<Paper>>(
    path +
      '?' +
      new URLSearchParams({ q: search, tag: tagName, sort, status, limit: '12', offset: String(offset) }),
    2500,
  )
  function accept(list: FileList | null) {
    if (!list?.length || busy) return
    const files = Array.from(list)
    perform(async () => {
      const c = caps.data ?? (await caps.refetch()).data
      if (!c) throw new Error('Cannot read upload limits. Refresh to retry.')
      if (files.length > c.max_batch) throw new Error('Choose at most ' + c.max_batch + ' files.')
      if (
        files.some(
          (file) =>
            !file.size || file.size > c.max_upload_mb * 1e6 || !file.name.toLowerCase().endsWith('.pdf'),
        )
      )
        throw new Error('Choose nonempty PDF files up to ' + c.max_upload_mb + ' MB each.')
      update(0)
      report([])
      try {
        const batch = await sendFiles(path + '/upload', files, token, update)
        report(batch.errors.map((e) => e.filename + ' — ' + e.detail))
        if (!batch.items.length) throw new Error('No files were added.')
        set('')
        filter('')
        show('')
        move(0)
        order('newest')
      } finally {
        update(null)
      }
    }, 'Upload received. Processing continues in the background.')
  }
  const detail = useData<ProjectInfo>('/workspaces/' + project!.id)
  return (
    <>
      {!selectOnly && (
        <section className="card ingest">
          <div className="sectionHead">
            <div>
              <h2>{project!.name}</h2>
              <small>
                {[detail.data?.topic, detail.data?.description, detail.data?.tags?.join(' · ')]
                  .filter(Boolean)
                  .join(' · ')}
              </small>
            </div>
            <Status status={(detail.data?.paper_count ?? '…') + ' papers'} />
          </div>
          <Loading query={caps} />
          <label
            className={'dropzone ' + (drag ? 'over' : '')}
            onDragOver={(e) => {
              e.preventDefault()
              hover(true)
            }}
            onDragLeave={() => hover(false)}
            onDrop={(e) => {
              e.preventDefault()
              hover(false)
              accept(e.dataTransfer.files)
            }}
          >
            <FileUp size={26} />
            <strong>Drop PDFs here or browse files</strong>
            <small>
              {caps.data &&
                caps.data.max_upload_mb +
                  ' MB per PDF · ' +
                  caps.data.max_pdf_pages +
                  ' pages · up to ' +
                  caps.data.max_batch +
                  ' files'}
            </small>
            <input
              aria-label="Choose PDF files"
              type="file"
              multiple
              accept=".pdf,application/pdf"
              disabled={busy || !caps.data}
              onChange={(e) => {
                accept(e.target.files)
                e.target.value = ''
              }}
            />
          </label>
          {progress !== null && (
            <div>
              <progress value={progress} max={100} /> {progress}%{' '}
              {progress === 100 ? 'Validating PDFs…' : 'Uploading…'}
            </div>
          )}
          {errors.map((text, i) => (
            <p key={i} className="error" role="alert">
              {text}
            </p>
          ))}
          <form
            className="row"
            onSubmit={(e) => {
              e.preventDefault()
              perform(async () => {
                await api('/v1' + path + '/import', write('POST', { url }))
                link('')
                set('')
                filter('')
                show('')
                move(0)
              }, 'Paper imported')
            }}
          >
            <Link2 size={18} />
            <input
              aria-label="Paper URL or DOI"
              placeholder="Public PDF, arXiv link or DOI"
              required
              value={url}
              onChange={(e) => link(e.target.value)}
            />
            <button disabled={busy}>Import paper</button>
          </form>
        </section>
      )}
      <section className="card">
        <div className="sectionHead">
          <h2>
            {selectOnly ? 'Choose a paper' : 'Papers'} <small>{query.data?.total}</small>
          </h2>
          <Segments
            label="Paper view"
            options={['List', 'Grid', 'Table']}
            selected={mode}
            onChange={modeSet}
          />
        </div>
        {ids.length > 0 && (
          <div className="row selection">
            <b>{ids.length} of 10 selected</b>
            <button disabled={ids.length < 2} onClick={() => go('Paper Comparison', { papers: ids })}>
              Compare selection
            </button>
            <button className="secondary" onClick={() => go('Research Assistant', { papers: ids })}>
              Ask about selection
            </button>
            <button
              className="textButton"
              onClick={() => {
                remember(ids)
                pick([])
              }}
            >
              Clear
            </button>
          </div>
        )}
        {!ids.length && previous.length > 0 && (
          <button
            className="textButton"
            onClick={() => {
              pick(previous)
              remember([])
            }}
          >
            Undo clear selection
          </button>
        )}
        {peek && (
          <Modal side name="Paper preview" close={() => inspect(undefined)}>
            <QuickLook paper={peek} />
          </Modal>
        )}
        <div className="filters">
          <input
            aria-label="Find papers"
            placeholder="Title, author, DOI or tag"
            value={q}
            onChange={(e) => {
              set(e.target.value)
              move(0)
            }}
          />
          <input
            aria-label="Filter by tag"
            placeholder="Exact tag"
            value={tag}
            onChange={(e) => {
              filter(e.target.value)
              move(0)
            }}
          />
          <select
            aria-label="Processing status"
            value={status}
            onChange={(e) => {
              show(e.target.value)
              move(0)
            }}
          >
            <option value="">All statuses</option>
            {[
              'queued',
              'parsing',
              'ocr_processing',
              'extracting_metadata',
              'extracting_claims',
              'completed',
              'partially_completed',
              'failed',
              'legacy',
            ].map((v) => (
              <option key={v} value={v}>
                {pretty(v)}
              </option>
            ))}
          </select>
          <select
            aria-label="Sort papers"
            value={sort}
            onChange={(e) => {
              order(e.target.value)
              move(0)
            }}
          >
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
            <option value="title">Title A–Z</option>
            <option value="year">Publication year</option>
          </select>
        </div>
        <Loading query={query} />
        <div
          className={'shelf ' + mode}
          role={mode === 'Table' ? 'table' : 'list'}
          aria-label="Paper collection"
        >
          {mode === 'Table' && (
            <div role="row" className="paperHeader">
              {['Select', 'Title', 'Authors', 'Year', 'Pages', 'Status', 'Actions'].map((x) => (
                <b role="columnheader" key={x}>
                  {x}
                </b>
              ))}
            </div>
          )}
          {query.data?.items.map((p) => {
            const check = (
              <input
                type="checkbox"
                aria-label={'Select ' + p.title}
                checked={ids.includes(p.id)}
                disabled={ids.length >= 10 && !ids.includes(p.id)}
                onChange={(e) => pick(e.target.checked ? [...ids, p.id] : ids.filter((n) => n !== p.id))}
              />
            )
            const title = (
              <button className="textButton" onClick={() => open(p.id, p.workspace_id)}>
                {p.title} <ArrowUpRight size={14} />
              </button>
            )
            const badge = (
              <>
                <Status status={p.status} />
                {p.fixture && <span className="chip">Synthetic fixture</span>}
              </>
            )
            const actions = (
              <div className="row">
                <button className="textButton" onClick={() => inspect(p)}>
                  Quick look
                </button>
                <button className="secondary" onClick={() => open(p.id, p.workspace_id)}>
                  Preview
                </button>
                <a
                  className="iconLink"
                  aria-label={'Download ' + p.title}
                  href={'/api/v1/papers/' + p.id + '/download'}
                >
                  <Download size={16} />
                </a>
                {['failed', 'partially_completed', 'legacy'].includes(p.status) && (
                  <button
                    disabled={busy}
                    onClick={() =>
                      perform(async () => {
                        await api('/v1/papers/' + p.id + '/retry', write('POST'))
                      }, 'Queued for processing')
                    }
                  >
                    {p.status === 'legacy' ? 'Analyze' : 'Retry'}
                  </button>
                )}
                <button
                  className="danger"
                  disabled={busy || active(p.status)}
                  onClick={() => {
                    if (
                      confirm(
                        'Delete this paper and its claims, related experiments and project chat history?',
                      )
                    )
                      perform(async () => {
                        await api('/v1/papers/' + p.id, write('DELETE'))
                        pick((prev) => prev.filter((n) => n !== p.id))
                        remember((prev) => prev.filter((n) => n !== p.id))
                      }, 'Paper deleted')
                  }}
                >
                  Delete
                </button>
              </div>
            )

            if (mode === 'Table')
              return (
                <div key={p.id} role="row" className="paperCells">
                  {[
                    check,
                    <>
                      {title}
                      <small>{p.error}</small>
                    </>,
                    p.authors.join(', ') || '—',
                    p.year || '—',
                    p.pages,
                    badge,
                    actions,
                  ].map((v, i) => (
                    <div role="cell" key={i}>
                      {v}
                    </div>
                  ))}
                </div>
              )
            return (
              <article key={p.id} role="listitem" className="paperRow">
                {mode === 'Grid' && !!p.pages && (
                  <button className="cover" aria-label={'Inspect ' + p.title} onClick={() => inspect(p)}>
                    <img loading="lazy" alt="" src={'/api/v1/papers/' + p.id + '/preview/1'} />
                  </button>
                )}
                <div className="paperInfo">
                  <div className="row">
                    {check}
                    {badge}
                  </div>
                  <h3>{title}</h3>
                  <small>
                    {[p.authors.join(', '), p.year, p.doi, p.pages + ' pages', p.tags.join(' · ')]
                      .filter(Boolean)
                      .join(' · ')}
                  </small>
                  {p.error && <p className="muted">{p.error}</p>}
                </div>
                {actions}
              </article>
            )
          })}
        </div>
        {query.data?.total === 0 && (
          <p className="muted">No papers to show. Upload a PDF or change your filters.</p>
        )}
        <Pager total={query.data?.total || 0} offset={offset} set={move} />
      </section>
    </>
  )
}
type ProjectInfo = { topic: string; description: string; tags: string[]; paper_count: number }

function QuickLook({ paper: p }: { paper: Paper }) {
  const { go, open } = useLab()
  const path = '/papers/' + p.id
  const job = useData<{ status: string; count: number }>(path + '/index-status')
  const claims = useData<List<{ dataset: string | null; algorithm: string | null }>>(
    path + '/claims?workspace_id=' + p.workspace_id + '&limit=100',
  )
  const related = useData<{ title: string; reasons: string[] }[]>(path + '/related')
  return (
    <div className="viewStack">
      <h2>{p.title}</h2>
      <small>{[p.authors.join(', '), p.year, p.venue, ...p.tags].filter(Boolean).join(' · ')}</small>
      <div className="row">
        <button onClick={() => open(p.id, p.workspace_id)}>Read paper</button>
        <button className="secondary" onClick={() => go('Paper Comparison', { papers: [p.id] })}>
          Compare with…
        </button>
        <button className="secondary" onClick={() => go('Research Assistant', { papers: [p.id] })}>
          Ask a question
        </button>
      </div>
      <Loading query={job} />
      <Loading query={claims} />
      {job.data && (
        <div className="selection row">
          <Status status={job.data.status} /> {job.data.count} chunks · {claims.data?.total ?? '…'} claims
        </div>
      )}
      {(['dataset', 'algorithm'] as const).map((k) => (
        <div key={k}>
          <small>Referenced {k}s · first 100 claims</small>
          <div>
            {[...new Set(claims.data?.items.map((c) => c[k]).filter(Boolean))].join(', ') ||
              'No references found'}
          </div>
        </div>
      ))}
      {p.abstract && (
        <details>
          <summary>Abstract</summary>
          <p>{p.abstract}</p>
        </details>
      )}
      <button
        className="textButton"
        onClick={() => go('Research Discovery', { papers: [p.id], question: p.title })}
      >
        Explore related papers ↗
      </button>
      {related.data?.map((r) => (
        <button
          className="secondary"
          key={r.title}
          title={r.reasons.join(' · ')}
          onClick={() => go('Research Discovery', { question: r.title })}
        >
          {r.title}
        </button>
      ))}
      {!!p.pages && <img className="quickPage" alt="First page" src={'/api/v1' + path + '/preview/1'} />}
    </div>
  )
}
