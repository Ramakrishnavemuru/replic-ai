import { useState } from 'react'
import {
  Bot,
  BookOpen,
  Braces,
  BrainCircuit,
  Database,
  FlaskConical,
  GitCompare,
  Lightbulb,
  ScanEye,
  SlidersHorizontal,
  Workflow,
} from 'lucide-react'
import { useData, Loading, pretty } from './context'
import type { Flow } from './Autonomous'
export type Log = {
  id: number
  created_at: string
  summary: string
  agent: string
  kind: string
  tool?: string
  duration_ms: number
  artifacts: string[]
  error?: string
  status: string
}
type Agent = { id: string; tools: string[]; stages: string[] }
type Tools = { groups: Agent[]; transport: string; remote: boolean }
const icons = {
  supervisor: BrainCircuit,
  research: BookOpen,
  comparison: GitCompare,
  data: Database,
  methodology: Workflow,
  coding: Braces,
  execution: FlaskConical,
  critic: ScanEye,
  optimization: SlidersHorizontal,
  hypothesis: Lightbulb,
}
const clean = (s: string) =>
  s.replace(/\b(?:bearer\s+|(?:api[_-]?key|password|token|secret)\s*[:=]\s*)[^\s,]+/gi, '[redacted]')
function label(row: Log) {
  return pretty(clean(row.summary || row.tool || ''))
}

export function AgentMap({ flow, events }: { flow: Flow; events: Log[] }) {
  const [focus, pick] = useState('')
  const q = useData<Tools>('/system/mcp-capabilities')
  const agents = Object.keys(icons).flatMap((id) => q.data?.groups?.filter((g) => g.id === id) || [])
  const active = agents.find((a) => a.stages.includes(flow.stage))
  const selected = agents.find((a) => a.id === focus) || active || agents[0]
  const history = events.filter((e) => e.agent === selected?.id)
  const starts = events.filter((e) => e.kind === 'agent_started')
  const edges = new Map<string, { x: number; y: number; toX: number; toY: number; step: number }>()
  const point = (i: number) => [100 + 200 * (i % 5), 65 + 130 * Math.floor(i / 5)]
  starts.forEach((to, i) => {
    if (!i) return
    const a = agents.findIndex((x) => x.id === starts[i - 1].agent),
      b = agents.findIndex((x) => x.id === to.agent)
    if (a < 0 || b < 0 || a === b) return
    const [x, y] = point(a),
      [toX, toY] = point(b)
    edges.set(a + '-' + b, { x, y, toX, toY, step: i })
  })
  if (!agents.length) return <Loading query={q} />
  return (
    <section className="dispatch">
      <div className="sectionHead">
        <h2>
          <Bot size={20} />
          Agent orchestration
        </h2>
        <small>
          {starts.length} recorded starts · {pretty(flow.status)}
        </small>
      </div>
      <div className="atlasScroll">
        <div className="atlas">
          <svg
            aria-label="Transitions between recorded agent starts"
            viewBox="0 0 1000 260"
            preserveAspectRatio="none"
          >
            {[...edges].map(([key, { x, y, toX, toY, step }]) => {
              const mid = y === toY ? (y === 65 ? 172 : 88) : 130
              return (
                <path
                  key={key}
                  d={
                    'M' +
                    ' ' +
                    x +
                    ' ' +
                    y +
                    ' C ' +
                    x +
                    ' ' +
                    mid +
                    ' ' +
                    toX +
                    ' ' +
                    mid +
                    ' ' +
                    toX +
                    ' ' +
                    toY
                  }
                  className={step === starts.length - 1 && flow.status === 'running' ? 'travelling' : ''}
                />
              )
            })}
          </svg>
          {agents.map((agent, i) => {
            const rows = events.filter((e) => e.agent === agent.id),
              last = rows.filter((r) => /^agent_|tool_failed/.test(r.kind)).at(-1)
            const Icon = icons[agent.id as keyof typeof icons]
            const status =
              active === agent && !['draft', 'completed'].includes(flow.status)
                ? flow.status
                : last?.kind.endsWith('failed')
                  ? 'failed'
                  : last?.kind === 'agent_completed'
                    ? 'completed'
                    : last?.kind === 'agent_started'
                      ? 'started'
                      : 'idle'
            return (
              <button
                key={agent.id}
                aria-pressed={selected === agent}
                onClick={() => pick(agent.id)}
                className={'agentNode ' + status}
              >
                <Icon size={17} />
                <b>{agent.id}</b>
                <small>{pretty(status)}</small>
                <span>{String(i + 1).padStart(2, '0')}</span>
              </button>
            )
          })}
        </div>
      </div>
      <div className="agentDetail">
        <div>
          <b>{selected.id} agent</b>
          <small>
            {selected === active
              ? 'Workflow stage · ' + pretty(flow.stage)
              : 'Stages · ' + selected.stages.map(pretty).join(', ')}
          </small>
        </div>
        <div>
          <b>{history.filter((e) => e.kind === 'agent_completed').length} tasks completed</b>
          <small>
            {history.filter((e) => e.kind === 'agent_completed').reduce((s, e) => s + e.duration_ms, 0)} ms
            recorded
          </small>
        </div>
        <div>
          <b>{history.filter((e) => e.kind === 'tool_requested').length} tool requests</b>
          <small>{history.length ? label(history.at(-1)!) : 'No recorded activity'}</small>
        </div>
      </div>
      <details key={selected.id}>
        <summary>Inspect {selected.id} events and permitted tools</summary>
        <p>{selected.tools.map(pretty).join(' · ') || 'No MCP tools assigned'}</p>
        {history
          .slice()
          .reverse()
          .map((e) => (
            <p key={e.id}>
              {pretty(e.kind)} · {label(e)} {e.error && clean(e.error)}{' '}
              {e.artifacts?.map((a) => clean(String(a))).join(' · ')}
            </p>
          ))}
      </details>
    </section>
  )
}

export function ToolStream({ events, flow }: { events: Log[]; flow: Flow }) {
  const [agent, set] = useState(''),
    [tool, choose] = useState(''),
    [kind, filter] = useState(''),
    [after, since] = useState(''),
    [mcp, only] = useState(false)
  const caps = useData<Tools>('/system/mcp-capabilities')
  const list = events.filter(
    (e) =>
      (!mcp || !!e.tool) &&
      (!tool || tool === e.tool) &&
      (!kind || e.kind === kind) &&
      (!agent || agent === e.agent) &&
      (!after || Date.parse(e.created_at) >= Date.parse(after)),
  )
  return (
    <>
      <details>
        <summary>MCP tool catalog · {caps.data?.transport || 'Connection details'}</summary>
        <Loading query={caps} />
        <p>
          Read only. The worker checks ownership and the active stage. Execution requires separate approval.
        </p>
        {caps.data?.groups?.map((a) => (
          <details key={a.id}>
            <summary>
              {a.id} · {a.tools.length} tools
            </summary>
            <p>Stages · {a.stages.map(pretty).join(', ')}</p>
            <div className="row">
              {a.tools.map((t) => (
                <button
                  className="secondary"
                  key={t}
                  onClick={() => {
                    set(a.id)
                    choose(t)
                    filter('')
                    only(true)
                  }}
                >
                  {pretty(t)}
                </button>
              ))}
            </div>
          </details>
        ))}
      </details>
      <div className="row filters">
        <select aria-label="Filter by agent" value={agent} onChange={(e) => set(e.target.value)}>
          <option value="">All agents</option>
          {caps.data?.groups?.map((a) => (
            <option key={a.id}>{a.id}</option>
          ))}
        </select>
        <select aria-label="Filter by MCP tool" value={tool} onChange={(e) => choose(e.target.value)}>
          <option value="">All tools</option>
          {[...new Set(caps.data?.groups?.flatMap((a) => a.tools))].map((t) => (
            <option value={t} key={t}>
              {pretty(t)}
            </option>
          ))}
        </select>
        <select aria-label="Filter by event status" value={kind} onChange={(e) => filter(e.target.value)}>
          <option value="">All events</option>
          {[...new Set(events.map((e) => e.kind))].map((k) => (
            <option value={k} key={k}>
              {pretty(k)}
            </option>
          ))}
        </select>
        <input
          type="datetime-local"
          aria-label="Events since"
          value={after}
          onChange={(e) => since(e.target.value)}
        />
        <label>
          <input type="checkbox" checked={mcp} onChange={(e) => only(e.target.checked)} /> MCP only
        </label>
      </div>
      <div className="eventLog" tabIndex={0}>
        {list.reverse().map((e) => (
          <div key={e.id}>
            <small>{new Date(e.created_at).toLocaleTimeString()}</small>
            <strong>{e.agent}</strong>
            <div>
              {pretty(e.kind)} · {label(e)} {e.duration_ms > 0 && <small>{e.duration_ms} ms</small>}
              {e.error && <span className="error">{clean(e.error)}</span>}
              {e.tool && (
                <details>
                  <summary>Operation details</summary>
                  <small>
                    Input scope · {flow.id} · {e.tool}
                  </small>
                  <p>
                    {e.artifacts?.length
                      ? e.artifacts.map((a) => clean(String(a))).join(', ')
                      : 'No output artifacts in this event'}
                  </p>
                </details>
              )}
            </div>
          </div>
        ))}
      </div>
      {events.length > 0 && !list.length && <p>No matching events.</p>}
      {events.length >= 600 && <small>Showing the latest 600 events.</small>}
    </>
  )
}
