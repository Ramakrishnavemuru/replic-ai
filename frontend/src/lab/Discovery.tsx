import { useState } from 'react'
import { useData, useLab, pretty, write, Loading, type List, type Paper } from './context'
type Item = {
  id: string
  title: string
  year: number | null
  doi: string | null
  authors: string[]
  provider: string
  source_url: string | null
  open_access: boolean | null
  pdf_url: string | null
  citation_count: number | null
  abstract: string | null
  saved: boolean
  reasons?: string[]
}
type Results = { items: Item[]; warnings: string[]; has_more: boolean }

export function Discovery() {
  const { project, api, perform, busy, go } = useLab(),
    w = project!.id
  const { intent } = useLab()
  const [q, set] = useState(intent?.question || ''),
    [field, by] = useState('keyword'),
    [provider, source] = useState('all'),
    [year, filter] = useState(''),
    [oa, only] = useState(false),
    [page, select] = useState(1),
    [paper, choose] = useState(String(intent?.papers?.[0] || ''))
  const [mode, show] = useState(''),
    [data, results] = useState<Results>({ items: [], warnings: [], has_more: false }),
    [related, recommend] = useState<Item[]>([])
  const saved = useData<List<Item>>('/discovery/saved?workspace_id=' + w + '&limit=100')
  const papers = useData<List<Paper>>('/workspaces/' + w + '/papers?limit=100')
  const providers = useData<{ scholarly_providers: string }>('/research/settings')
  const terms = useData<string[]>('/papers/' + paper + '/search-terms', undefined, !!paper)
  const base = '/v1/discovery/papers/'
  function search(n: number) {
    const params = new URLSearchParams({
      workspace_id: String(w),
      q,
      field,
      provider,
      open_access: String(oa),
      page: String(n),
      ...(year ? { year } : {}),
    })
    perform(async () => {
      const response = await api('/v1/discovery/search?' + params)
      results(response)
      show('results')
      select(n)
    })
  }
  function save(item: Item, action: string) {
    perform(async () => {
      const value: Item = await api(base + item.id + '/save?action=' + action, write('POST'))
      const update = (items: Item[]) =>
        items
          .filter((x) => action !== 'exclude' || x.id !== item.id)
          .map((x) => (x.id === item.id ? { ...x, saved: value.saved } : x))
      results({ ...data, items: update(data.items) })
      recommend(update(related))
    })
  }
  function relatedTo(path: string) {
    perform(async () => {
      recommend(await api('/v1' + path + '/related'))
      show('related')
    })
  }
  const items = mode === 'saved' ? saved.data?.items || [] : mode === 'related' ? related : data.items
  return (
    <div className="research splitResearch">
      <aside className="card">
        <h2>Search filters</h2>
        <label>
          Provider
          <select value={provider} onChange={(e) => source(e.target.value)}>
            <option value="all">All providers</option>
            {providers.data?.scholarly_providers?.split(',').map((p) => (
              <option key={p} value={p.trim()}>
                {p.trim()}
              </option>
            ))}
          </select>
        </label>
        <label>
          Search by
          <select value={field} onChange={(e) => by(e.target.value)}>
            {['keyword', 'title', 'author', 'doi', 'topic', 'entity'].map((f) => (
              <option value={f} key={f}>
                {f === 'title' ? 'Exact title' : f}
              </option>
            ))}
          </select>
        </label>
        <label>
          Publication year
          <input
            placeholder="Any year"
            type="number"
            min={1000}
            max={2200}
            value={year}
            onChange={(e) => filter(e.target.value)}
          />
        </label>
        <label className="check">
          <input type="checkbox" checked={oa} onChange={() => only(!oa)} />
          Open access only
        </label>
        <button className="secondary wide" onClick={() => show('saved')}>
          Saved papers ({saved.data?.total || 0})
        </button>
        <label>
          Related to a library paper
          <select value={paper} onChange={(e) => choose(e.target.value)}>
            <option value="">Select a paper</option>
            {papers.data?.items?.map((x) => (
              <option key={x.id} value={x.id}>
                {x.title}
              </option>
            ))}
          </select>
        </label>
        <button
          className="secondary wide"
          disabled={!paper || busy}
          onClick={() => relatedTo('/papers/' + paper)}
        >
          Find related metadata
        </button>
        <small>Recommendations use metadata already discovered in this workspace.</small>
        {!!paper && (
          <>
            <h3>Search terms from this paper</h3>
            <small>Choose a term, review the query and press Search research to send it.</small>
            <div>
              {terms.data?.map((t) => (
                <button
                  key={t}
                  className="citation"
                  onClick={() => {
                    set(t)
                    by('entity')
                  }}
                >
                  {t}
                </button>
              ))}
            </div>
          </>
        )}
      </aside>
      <div className="viewStack rpMain">
        <section className="card">
          <p className="eyebrow">SCHOLARLY METADATA</p>
          <form
            className="row"
            onSubmit={(e) => {
              e.preventDefault()
              search(1)
            }}
          >
            <input
              placeholder="Enter a research topic, title or DOI"
              aria-label="Research search"
              maxLength={300}
              value={q}
              onChange={(e) => set(e.target.value)}
            />
            <button disabled={busy || q.trim().length < 2}>Search research</button>
          </form>
          <p className="muted">
            Search terms go to the selected providers. Saved metadata stays separate from your library until
            you import an authorized copy.
          </p>
          <button className="textButton" onClick={() => go('Paper Library')}>
            Upload a local PDF
          </button>
        </section>
        {mode && (
          <div className="sectionHead">
            <h2>
              {pretty(mode)} · {items.length}
            </h2>
            {mode !== 'results' && (
              <button className="textButton" onClick={() => show('results')}>
                Back to search results
              </button>
            )}
          </div>
        )}
        {mode === 'results' &&
          data.warnings.map((w) => (
            <p className="error" key={w}>
              {w}
            </p>
          ))}
        {mode === 'saved' && <Loading query={saved} />}
        {mode && !items.length && (
          <p className="muted">No matching metadata. Search another term or broaden the filters.</p>
        )}
        {items.map((item) => (
          <article className="card opportunity" key={item.id}>
            <div className="eyebrow">
              {item.provider} · {item.year || 'Year unknown'} ·{' '}
              {item.open_access === null ? 'Access unknown' : item.open_access ? 'Open access' : 'Restricted'}
              {item.citation_count !== null && ' · ' + item.citation_count + ' citations'}
            </div>
            <h2>{item.title}</h2>
            <small>{item.authors.join(', ')}</small>
            {item.reasons && <p>{item.reasons.join(' • ')}</p>}
            {item.abstract && (
              <details>
                <summary>Abstract preview</summary>
                <p>{item.abstract}</p>
              </details>
            )}
            <div className="row export">
              {item.doi && (
                <a target="_blank" rel="noreferrer" href={'https://doi.org/' + item.doi}>
                  {item.doi}
                </a>
              )}
              {item.source_url?.startsWith('https://') && (
                <a target="_blank" rel="noreferrer" href={item.source_url}>
                  Source ↗
                </a>
              )}
            </div>
            <div className="row">
              <button disabled={busy} onClick={() => save(item, item.saved ? 'remove' : 'save')}>
                {item.saved ? 'Remove saved paper' : 'Save paper'}
              </button>
              {item.pdf_url && item.open_access && (
                <button
                  disabled={busy}
                  className="secondary"
                  onClick={() => {
                    if (
                      confirm(
                        'Import this open PDF into the selected workspace? Confirm that you have permission to use it.',
                      )
                    )
                      perform(
                        () => api(base + item.id + '/import', write('POST')),
                        'Import queued in Paper Library',
                      )
                  }}
                >
                  Import open PDF
                </button>
              )}
              <button className="secondary" onClick={() => relatedTo('/discovery/papers/' + item.id)}>
                Related papers
              </button>
              <button className="textButton" onClick={() => save(item, 'exclude')}>
                Exclude
              </button>
            </div>
          </article>
        ))}
        {mode === 'results' && (
          <div className="row">
            <button className="secondary" disabled={page === 1 || busy} onClick={() => search(page - 1)}>
              Previous
            </button>
            <small>Page {page}</small>
            <button disabled={!data.has_more || busy || page >= 100} onClick={() => search(page + 1)}>
              Next results
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
