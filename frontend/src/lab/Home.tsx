import { useState } from 'react'
import { Layers3, Check, LoaderCircle, Plus } from 'lucide-react'
import {
  useLab,
  useDebounced,
  useData,
  Loading,
  Pager,
  tags,
  write,
  type Project,
  type List,
  type Capabilities,
} from './context'

type Details = Project & {
  topic: string
  description: string
  tags: string[]
  paper_count: number
  updated_at: string
  created_at: string
}
export { CommandCenter as Overview } from './CommandCenter'
export function WorkspaceForm({ item, close }: { item?: Details; close: () => void }) {
  const { api, perform, choose, busy } = useLab()
  return (
    <form
      className="card"
      onSubmit={(e) => {
        e.preventDefault()
        const form = new FormData(e.currentTarget)
        const data = { ...Object.fromEntries(form), tags: tags(String(form.get('tags'))) }
        perform(
          async () => {
            const result = await api(
              item ? '/v1/workspaces/' + item.id : '/v1/workspaces',
              write(item ? 'PATCH' : 'POST', data),
            )
            choose(result)
            close()
          },
          item ? 'Workspace saved' : 'Workspace created',
        )
      }}
    >
      <h2>{item ? 'Edit workspace' : 'Create a workspace'}</h2>
      <label>
        Workspace name
        <input name="name" required maxLength={200} defaultValue={item?.name} />
      </label>
      <label>
        Research topic
        <input name="topic" maxLength={300} defaultValue={item?.topic} />
      </label>
      <label>
        Description
        <textarea name="description" defaultValue={item?.description} maxLength={5000} />
      </label>
      <label>
        Tags, separated by commas
        <input name="tags" defaultValue={item?.tags.join(', ')} />
      </label>
      <div className="row">
        <button disabled={busy}>{item ? 'Save workspace' : 'Create workspace'}</button>
        <button type="button" className="secondary" onClick={close}>
          Cancel
        </button>
      </div>
    </form>
  )
}
export function Workspaces() {
  const { choose, go, api, perform, project, busy } = useLab()
  const [editing, edit] = useState<Details | null | undefined>(undefined),
    [q, set] = useState(''),
    [offset, move] = useState(0)
  const match = useDebounced(q)
  const list = useData<List<Details>>(
    '/workspaces?limit=12&offset=' + offset + '&q=' + encodeURIComponent(match),
  )
  return (
    <>
      <div className="row">
        <input
          placeholder="Search workspaces, topics or tags"
          aria-label="Search workspaces"
          value={q}
          onChange={(e) => {
            set(e.target.value)
            move(0)
          }}
        />
        <button onClick={() => edit(null)}>
          <Plus size={16} /> New workspace
        </button>
      </div>
      {editing !== undefined && (
        <WorkspaceForm key={editing?.id || 0} item={editing || undefined} close={() => edit(undefined)} />
      )}
      <Loading query={list} />
      {list.data?.total === 0 && editing === undefined && (
        <div className="card empty">
          <h2>{q ? 'No matches' : 'No workspaces yet'}</h2>
          <p className="muted">Use New workspace to group related papers.</p>
        </div>
      )}
      <div className="workspaceGrid">
        {list.data?.items.map((p) => (
          <section key={p.id} className="card">
            <div className="sectionHead">
              <h2>
                <Layers3 size={18} /> {p.name}
              </h2>
              <span className="phaseBadge">{p.paper_count} papers</span>
            </div>
            <p>{p.topic}</p>
            <p className="muted">{p.description}</p>
            <div>
              {p.tags.map((t) => (
                <span className="chip" key={t}>
                  {t}
                </span>
              ))}
            </div>
            <small>Updated {new Date(p.updated_at).toLocaleString()}</small>
            <div className="row">
              <button
                onClick={() => {
                  choose(p)
                  go('Paper Library')
                }}
              >
                Open workspace
              </button>
              <button
                className="secondary"
                onClick={() => {
                  choose(p)
                  go('Workspace overview')
                }}
              >
                View timeline
              </button>
              <button
                className="secondary"
                onClick={() => {
                  edit(p)
                  window.scrollTo(0, 0)
                }}
              >
                Edit
              </button>
              <button
                className="danger"
                disabled={busy}
                onClick={() => {
                  if (
                    confirm('Delete ' + p.name + ' with all papers, experiments, conversations and reports?')
                  )
                    perform(async () => {
                      await api('/v1/workspaces/' + p.id, write('DELETE'))
                      if (project?.id === p.id) choose(null)
                      edit(undefined)
                    }, 'Workspace deleted')
                }}
              >
                Delete
              </button>
            </div>
          </section>
        ))}
      </div>
      <Pager total={list.data?.total || 0} offset={offset} set={move} />
    </>
  )
}
export function CapabilitiesPanel() {
  const { api, perform } = useLab()
  const query = useData<Capabilities>('/system/capabilities?probe=true')
  const c = query.data
  if (!c?.llm) return <Loading query={query} />
  return (
    <section className="card">
      <h2>Paper intelligence</h2>
      <label>
        Automatic claim extraction
        <select
          value={c.provider}
          onChange={(e) => {
            const provider = e.target.value
            perform(async () => {
              await api('/v1/auth/preferences', write('PATCH', { provider }))
            }, 'Provider preference saved')
          }}
        >
          <option value="server">Server default ({c.llm.provider})</option>
          {c.llm.configured && (
            <option value={c.llm.provider}>
              {c.llm.provider} · {c.llm.model}
            </option>
          )}
          <option value="none">Disabled</option>
        </select>
      </label>
      <p>
        {c.llm.configured ? c.llm.model : 'Configuration required'} ·{' '}
        {c.llm.reachable ? (
          <>
            <Check size={15} /> Connected
          </>
        ) : (
          c.llm.reason || 'Connection unknown'
        )}
      </p>
      <p className="muted">
        Configured providers receive paper text for analysis. This preference applies to your new jobs. Server
        credentials and model settings stay on the server.
      </p>
      <div className="lineItem">
        Tesseract OCR <b>{c.ocr ? 'Available' : 'Unavailable'}</b>
      </div>
      <div className="lineItem">
        PDF limits{' '}
        <b>
          {c.max_upload_mb} MB · {c.max_pdf_pages} pages · {c.max_batch} per batch
        </b>
      </div>
      <div className="lineItem">
        <span>
          <LoaderCircle size={14} /> Workers
        </span>
        <b>
          {c.workers} documents · {c.ocr_workers} OCR · {c.timeout}s timeout
        </b>
      </div>
    </section>
  )
}
