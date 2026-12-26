import { useQuery } from '@tanstack/react-query'
import { usePreference } from './context'
import { useMemo, useEffect, useRef, useState } from 'react'
import cytoscape from 'cytoscape'
import { useData, useLab, write, Loading, pretty, type List, type Paper } from './context'
import { Source, type Evidence } from './Research'

type Node = { id: string; name: string; type: string }
type Edge = {
  id: string
  source: string
  target: string
  kind: string
  method: string
  mention: string
  basis: string
  chunk_id: string
  review: string
}
type NetworkData = {
  nodes: Node[]
  edges: Edge[]
  types: string[]
  evidence: Record<string, Evidence>
  total_nodes: number
  total_edges: number
}
const colors: Record<string, string> = {
  Paper: '#215790',
  'Scientific Claim': '#8659bc',
  Dataset: '#0b8170',
  Algorithm: '#cc6c18',
  'Evaluation Metric': '#0c899f',
  'Reported Result': '#c33f6d',
  'Research Limitation': '#99503f',
  'Research Gap': '#67771d',
}
export default function Network() {
  const { api, project, perform, busy } = useLab(),
    w = project!.id
  const [q, set] = useState(''),
    [term, search] = useState(''),
    [paper, filter] = useState(''),
    [kind, choose] = useState(''),
    [focus, expand] = useState(''),
    [node, pick] = useState(''),
    [edge, link] = useState('')
  const papers = useData<List<Paper>>('/workspaces/' + w + '/papers?limit=100')
  const params = new URLSearchParams({ ...(paper ? { paper_id: paper } : {}), workspace_id: String(w) })
  const results = useData<NetworkData>(
    focus
      ? '/graph/entities/' + focus + '/relationships?' + params
      : '/workspaces/' +
          w +
          '/graph?' +
          params +
          '&q=' +
          encodeURIComponent(term) +
          '&kind=' +
          encodeURIComponent(kind),
  )
  const [relationship, chooseEdge] = useState('')
  const [layout, rearrange] = usePreference<string>('graph', 'auto')
  const canvas = useRef<HTMLElement>(null),
    mini = useRef<HTMLCanvasElement>(null)
  const health = useQuery<{ ready: boolean }>({
    queryKey: ['lab', 'graph-health'],
    queryFn: ({ signal }) => api('/graph/health', { signal }),
    retry: false,
  })
  const d = useMemo(() => {
    const data = results.data
    if (!relationship || !data?.edges) return data
    const edges = data.edges.filter((e) => e.kind === relationship)
    const members = new Set(edges.flatMap((e) => [e.source, e.target]))
    return { ...data, edges, nodes: data.nodes.filter((n) => members.has(n.id)) }
  }, [results.data, relationship])
  const ref = useRef<HTMLDivElement>(null),
    cy = useRef<cytoscape.Core | null>(null)
  function reset() {
    chooseEdge('')
    expand('')
    pick('')
    link('')
  }
  useEffect(() => {
    if (!ref.current || !d?.nodes?.length) return
    const graph = cytoscape({
      container: ref.current,
      elements: [
        ...d.nodes.map((n) => ({
          data: {
            ...n,
            shape:
              n.type === 'Paper'
                ? 'roundrectangle'
                : n.type === 'Dataset'
                  ? 'hexagon'
                  : n.type === 'Scientific Claim'
                    ? 'diamond'
                    : n.type === 'Algorithm'
                      ? 'pentagon'
                      : 'ellipse',
            color: colors[n.type] || '#7b8da0',
            label: n.name.slice(0, 26),
            size: n.type === 'Paper' ? 42 : n.type === 'Source Evidence' ? 15 : 28,
          },
        })),
        ...d.edges.map((e) => ({ data: e })),
      ],
      style: [
        {
          selector: 'node',
          style: {
            label: 'data(label)',
            shape: 'data(shape)' as cytoscape.Css.NodeShape,
            width: 'data(size)',
            height: 'data(size)',
            'background-color': 'data(color)',
            'font-size': 10,
            'text-margin-y': 4,
            'text-valign': 'bottom',
            'text-wrap': 'wrap',
            'text-max-width': '90px',
            color: getComputedStyle(ref.current).color,
          },
        },
        {
          selector: 'edge',
          style: {
            width: 1.2,
            'curve-style': 'bezier',
            'target-arrow-shape': 'triangle',
            'line-color': '#a9b7c7',
            'target-arrow-color': '#a9b7c7',
          },
        },
        {
          selector: '.dim',
          style: { opacity: 0.17 },
        },
        { selector: 'node:selected', style: { 'border-color': '#e69939', 'border-width': 4 } },
        {
          selector: 'edge:selected',
          style: { 'border-color': '#e69939', 'border-width': 4, 'line-color': '#e69939', width: 5 },
        },
      ],
      layout:
        layout !== 'auto'
          ? ({ name: layout, animate: false, padding: 48 } as cytoscape.LayoutOptions)
          : d.nodes.length <= 15
            ? { name: 'circle', padding: 45, avoidOverlap: true, spacingFactor: 1.1 }
            : {
                name: 'cose',
                animate: false,
                padding: 38,
                idealEdgeLength: () => 114,
                nodeRepulsion: () => 12000,
              },
      wheelSensitivity: 0.25,
      minZoom: 0.12,
      maxZoom: 3,
    })
    cy.current = graph
    const map = mini.current
    let raf = 0
    const redraw = () => {
      cancelAnimationFrame(raf)
      raf = requestAnimationFrame(() => {
        const ctx = map?.getContext('2d')
        if (!ctx || !map || graph.destroyed()) return
        const bounds = graph.elements().boundingBox({ includeLabels: false })
        const scale = Math.min(122 / Math.max(1, bounds.w), 72 / Math.max(1, bounds.h))
        const x = (v: number) => (v - bounds.x1 - bounds.w / 2) * scale + 68
        const y = (v: number) => (v - bounds.y1 - bounds.h / 2) * scale + 43
        ctx.setTransform(2, 0, 0, 2, 0, 0)
        ctx.clearRect(0, 0, 136, 86)
        graph.nodes().forEach((n) => {
          ctx.fillStyle = n.data('color')
          ctx.fillRect(x(n.position('x')) - 1.8, y(n.position('y')) - 1.8, 3.6, 3.6)
        })
        const v = graph.extent()
        ctx.strokeStyle = getComputedStyle(map).color
        ctx.strokeRect(x(v.x1), y(v.y1), v.w * scale, v.h * scale)
      })
    }
    graph.on('pan zoom resize position', redraw)
    redraw()
    const theme = new MutationObserver(() => {
      if (ref.current) {
        graph.style().selector('node').style('color', getComputedStyle(ref.current).color).update()
        redraw()
      }
    })
    theme.observe(document.documentElement, { attributeFilter: ['data-theme'] })
    graph.on('tap', 'node', (e) => {
      pick(e.target.id())
      link('')
    })
    graph.on('tap', 'edge', (e) => {
      link(e.target.id())
      pick('')
    })
    return () => {
      theme.disconnect()
      cancelAnimationFrame(raf)
      graph.destroy()
      cy.current = null
    }
  }, [d, layout])
  useEffect(() => {
    const g = cy.current
    if (!g) return
    const selected = g.getElementById(node || edge)
    g.elements().removeClass('dim').unselect()
    if (selected.length) {
      const related = node ? selected.closedNeighborhood() : selected.union(selected.connectedNodes())
      g.elements().difference(related).addClass('dim')
      selected.select()
    }
  }, [d, layout, node, edge])
  const zoom = (factor: number) => {
    const g = cy.current
    if (g) g.zoom({ level: g.zoom() * factor, renderedPosition: { x: g.width() / 2, y: g.height() / 2 } })
  }

  const lookup = (id: string) => d?.nodes?.find((n) => n.id === id)
  const selected = lookup(node)
  const edges =
    d?.edges?.filter((e) => (edge ? edge === e.id : node ? [e.source, e.target].includes(node) : true)) || []
  return (
    <section ref={canvas} className="card research graphSurface">
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault()
          search(q.trim())
          reset()
        }}
      >
        <input
          aria-label="Search scientific entities"
          placeholder="Find an entity or paper"
          maxLength={200}
          value={q}
          onChange={(e) => set(e.target.value)}
        />
        <button>Find entity</button>
        <label>
          Scientific entity type
          <select
            value={kind}
            onChange={(e) => {
              choose(e.target.value)
              reset()
            }}
          >
            <option value="">All types</option>
            {d?.types?.map((t) => (
              <option key={t}>{t}</option>
            ))}
          </select>
        </label>
        <label>
          Paper filter
          <select
            value={paper}
            onChange={(e) => {
              filter(e.target.value)
              reset()
            }}
          >
            <option value="">All papers</option>
            {papers.data?.items?.map((p) => (
              <option value={p.id} key={p.id}>
                {p.title}
              </option>
            ))}
          </select>
        </label>
        <button
          type="button"
          className="secondary"
          disabled={busy}
          onClick={() =>
            perform(
              () =>
                api(
                  '/v1/graph/rebuild',
                  write('POST', { workspace_id: w, paper_ids: paper ? [Number(paper)] : [] }),
                ),
              'Index rebuild queued. Refresh after the jobs finish.',
            )
          }
        >
          Rebuild
        </button>
      </form>
      <Loading query={results} />
      <div className="row mapTools">
        <select
          aria-label="Relationship type"
          value={relationship}
          onChange={(e) => {
            chooseEdge(e.target.value)
            pick('')
            link('')
          }}
        >
          <option value="">All relationships</option>
          {[...new Set(results.data?.edges?.map((e) => e.kind))].map((t) => (
            <option key={t} value={t}>
              {pretty(t)}
            </option>
          ))}
        </select>
        <select aria-label="Graph layout" value={layout} onChange={(e) => rearrange(e.target.value)}>
          {Object.entries({
            auto: 'Adaptive',
            circle: 'Circle',
            cose: 'Force-directed',
            breadthfirst: 'Hierarchy',
            grid: 'Grid',
          }).map(([k, v]) => (
            <option key={k} value={k}>
              {v}
            </option>
          ))}
        </select>
        <button className="secondary" onClick={() => zoom(0.8)} aria-label="Zoom graph out">
          −
        </button>
        <button className="secondary" aria-label="Zoom graph in" onClick={() => zoom(1.25)}>
          +
        </button>
        {document.fullscreenEnabled && (
          <button
            className="secondary"
            onClick={() =>
              document.fullscreenElement ? document.exitFullscreen() : canvas.current?.requestFullscreen()
            }
          >
            Fullscreen
          </button>
        )}
        <small>
          Workspace index ·{' '}
          {health.isPending ? 'Checking Neo4j' : health.data?.ready ? 'Neo4j available' : 'Neo4j unavailable'}
        </small>
      </div>
      <div className="graphGrid">
        <div>
          <div className="row legend">
            {d?.types?.map((t) => (
              <span key={t}>
                <i style={{ background: colors[t] || '#7b8da0' }} />
                {t}
              </span>
            ))}
          </div>
          <div className="mapLayer">
            <div className="networkCanvas" ref={ref} role="img" aria-label="Scientific network" />
            {!!d?.nodes?.length && (
              <button
                className="miniMap"
                aria-label="Reset viewport to all visible nodes"
                title="Fit all visible nodes"
                onClick={() => cy.current?.fit(undefined, 35)}
              >
                <canvas ref={mini} width="272" height="172" />
              </button>
            )}
          </div>
          <div className="row">
            <button className="textButton" onClick={() => cy.current?.fit(undefined, 35)}>
              Fit graph
            </button>
            <small>
              {d?.nodes?.length || 0} of {d?.total_nodes || 0} entities · {d?.edges?.length || 0} visible
              relationships
            </small>
            {focus && (
              <button className="secondary" onClick={reset}>
                Back to collection
              </button>
            )}
          </div>
        </div>
        <aside>
          <select
            aria-label="Inspect entity"
            value={node}
            onChange={(e) => {
              link('')
              pick(e.target.value)
            }}
          >
            <option value="">All visible entities</option>
            {d?.nodes?.map((n) => (
              <option key={n.id} value={n.id}>
                {n.name}
              </option>
            ))}
          </select>
          {selected && (
            <small>
              {selected.type} · {edges.length} links
            </small>
          )}
          <h2>{selected?.name || 'Relationships'}</h2>
          {selected && (
            <button
              onClick={() => {
                chooseEdge('')
                expand(selected.id)
                link('')
              }}
            >
              Expand node
            </button>
          )}
          {!d?.nodes?.length ? (
            <p className="muted">No matching entities. Check the index and filters.</p>
          ) : (
            <p className="muted">Select a node or connection to inspect the source.</p>
          )}
          {edges.map((e) => (
            <div className="rpBlock" key={e.id}>
              <button
                className="textButton"
                onClick={() => {
                  link(e.id)
                  pick('')
                }}
              >
                {lookup(e.source)?.name} → {pretty(e.kind).toLowerCase()} → {lookup(e.target)?.name}
              </button>
              <br />
              <small>
                {e.basis} · {e.method} · {e.review}
              </small>
              <br />
              {node && (
                <button className="textButton" onClick={() => pick(e.source === node ? e.target : e.source)}>
                  Follow link ↗
                </button>
              )}
              <Source item={d!.evidence[e.chunk_id]} />
            </div>
          ))}
        </aside>
      </div>
    </section>
  )
}
