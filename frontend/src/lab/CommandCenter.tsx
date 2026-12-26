import { pretty } from './context'
import { useState } from 'react'
import {
  ArrowUpRight,
  BookOpenCheck,
  Bot,
  ChartNoAxesCombined,
  ChevronRight,
  CircleCheck,
  Database,
  FileText,
  FlaskConical,
  FolderPlus,
  GitCompare,
  Lightbulb,
  Network,
  ScrollText,
  Upload,
  Layers3,
  ClipboardCheck,
} from 'lucide-react'
import { useLab, useData, Loading, Status, type Paper, type List, type Route } from './context'
import { WorkspaceForm } from './Home'
import type { Overview } from './Portfolio'
import { Distribution, Series, Segments } from './Visuals'
import { Modal } from './Shell'

function Wave() {
  return (
    <svg viewBox="0 0 600 220" preserveAspectRatio="none" aria-hidden>
      {Array.from({ length: 55 }, (_, i) => {
        const v = i / 55
        return (
          <path
            key={i}
            d={`M0 ${154 + v * 110} C160 ${144 + v * 220} 155 ${-100 + v * 440} 315 ${88 + v * 72} S480 ${200 - v * 296} 650 ${34 + v * 122}`}
            stroke={'hsl(' + (169 + v * 63) + ' 92% 65%)'}
            opacity={0.73 - v * 0.48}
            strokeWidth=".95"
            fill="none"
          />
        )
      })}
    </svg>
  )
}

function countLabel(value: number | undefined, noun: string, plural = noun + 's') {
  return String(value ?? '—') + ' ' + (value === 1 ? noun : plural)
}
export function Journey({ s, papers }: { s: Overview['stats']; papers: number }) {
  const { project, go } = useLab()
  const stages = [
    ['Papers', 'Paper Library', FileText, papers],
    ['Evidence', 'Scientific Claims', BookOpenCheck, s.indexed],
    ['Datasets', 'Dataset Intelligence', Database, s.analyzed],
    ['Experiments', 'Experiment History', FlaskConical, s.runs],
    [
      'Verification',
      'Verification Reports',
      CircleCheck,
      s.reproduced + s.partially_reproduced + s.inconclusive + s.contradicted,
    ],
    ['Optimization', 'Optimization Lab', ChartNoAxesCombined, s.studies],
    ['Discovery', 'Hypothesis Lab', Lightbulb, s.hypotheses],
  ] as const
  return (
    <div className="journey">
      {stages.map(([label, to, Icon, value], i) => (
        <button
          key={label}
          title={'Open ' + to}
          data-present={value > 0}
          onClick={() => go(project ? to : 'Research Workspaces')}
        >
          <span>
            <Icon size={19} />
          </span>
          {label}
          <small>
            {value}{' '}
            {
              [
                'added',
                'indexed',
                'analyzed',
                value === 1 ? 'run' : 'runs',
                value === 1 ? 'verdict' : 'verdicts',
                value === 1 ? 'study' : 'studies',
                'proposed',
              ][i]
            }
          </small>
        </button>
      ))}
    </div>
  )
}
export function ContextTabs() {
  const { go } = useLab()
  return (
    <div className="segments destinations">
      {(
        [
          ['Papers', 'Paper Library'],
          ['Evidence', 'Scientific Claims'],
          ['Datasets', 'Dataset Library'],
          ['Experiments', 'Experiment History'],
          ['Graph', 'Knowledge Graph'],
          ['Gaps', 'Research Gaps'],
          ['Hypotheses', 'Hypothesis Lab'],
          ['Reports', 'Research Reports'],
        ] as const
      ).map(([title, path]) => (
        <button key={path} onClick={() => go(path)}>
          {title}
          <ArrowUpRight size={13} />
        </button>
      ))}
    </div>
  )
}

type Item = { at: string; title: string; key: string; kind: string; status: string; workspace_id: number }
type Stats = {
  papers: number
  workspaces: number
  claims: number
  testable: number
  recent: Paper[]
  needs_information: number
}
export function CommandCenter() {
  const { project, go, open, choose, api, perform } = useLab()
  const [create, set] = useState(false),
    [chart, select] = useState('Papers'),
    [feed, tab] = useState('Added')
  const wid = project?.id,
    suffix = wid ? '?workspace_id=' + wid : ''
  const info = useData<Stats>('/dashboard', 8000)
  const state = useData<Overview>('/overview' + suffix, 10000)
  const docs = useData<List<Paper>>('/papers?limit=6&project_id=' + wid, 7000, !!wid)
  const claims = useData<List<unknown>>('/claims' + suffix + '&limit=1', 8000, !!wid)
  const testable = useData<List<unknown>>('/claims' + suffix + '&limit=1&testable=true', 8000, !!wid)
  const projects =
    useData<List<{ id: number; name: string; paper_count: number; topic: string }>>('/workspaces?limit=5')
  const history = useData<List<Item>>('/portfolio?limit=80' + (wid ? '&workspace_id=' + wid : ''), 15000)
  const d = info.data,
    s = state.data?.stats
  const recent = wid ? docs.data?.items : d?.recent
  const n = wid ? docs.data?.total : d?.papers
  const activity = history.data?.items || []
  const visited = (JSON.parse(sessionStorage.getItem('rai:papers') || '[]') as [number, number][]).filter(
    ([, id]) => !wid || id === wid,
  )
  if (!d?.recent || !s)
    return (
      <>
        <Loading query={info} />
        <Loading query={state} />
      </>
    )
  const visit = (to: Route) => go(project ? to : 'Research Workspaces')
  const metrics = [
    ['Research papers', n, FileText, 'Paper Library'],
    ['Scientific claims', wid ? claims.data?.total : d.claims, ScrollText, 'Scientific Claims'],
    ['Datasets', s.datasets, Database, 'Dataset Library'],
    ['Completed runs', s.completed, FlaskConical, 'Experiment History'],
    ['Reproduced', s.reproduced, BookOpenCheck, 'Verification Reports'],
    ['Active workflows', s.active, Network, 'Agent Activity'],
  ] as const
  const graph: Record<string, Record<string, number>> = {
    Papers: s.ingestion,
    Runs: {
      Completed: s.completed,
      Running: s.running,
      Queued: s.queued,
      Failed: s.failed,
      Other: s.runs - s.completed - s.running - s.queued - s.failed,
    },
    Verdicts: {
      Reproduced: s.reproduced,
      Partial: s.partially_reproduced,
      Inconclusive: s.inconclusive,
      Contradicted: s.contradicted,
    },
    Workflows: s.workflows,
  }
  const series = activity.filter(
    (x) =>
      x.kind ===
      ({ Papers: 'paper', Runs: 'experiment', Workflows: 'workflow' } as Record<string, string>)[chart],
  )
  const dates = new Map<string, number>()
  for (const row of series.reverse()) {
    const date = new Date(row.at).toLocaleDateString()
    dates.set(date, (dates.get(date) || 0) + 1)
  }
  const jump = (x: Item) =>
    perform(async () => {
      if (!wid) choose(await api('/v1/workspaces/' + x.workspace_id))
      go(
        x.kind === 'hypothesis' ? 'Hypothesis Lab' : 'Experiment History',
        x.kind === 'hypothesis' ? { focus: x.key } : { run: x.key },
      )
    })
  return (
    <>
      <section className="banner">
        <Wave />
        <div>
          <p className="kicker">
            <Layers3 size={13} /> {wid ? 'Active workspace' : 'Research laboratory'}
          </p>
          <h2>{project?.name || (d.workspaces ? 'Continue your research' : 'Start your first study')}</h2>
          <p>
            {!wid
              ? 'Select a workspace or create one to connect papers, datasets and experiments.'
              : [
                  countLabel(testable.data?.total, 'testable claim'),
                  countLabel(s.gaps, 'research gap'),
                  countLabel(s.hypotheses, 'hypothesis', 'hypotheses'),
                ].join(' · ')}
          </p>
          <div className="row">
            {wid && (
              <button onClick={() => go('Paper Library')}>
                <Upload size={15} /> Upload papers
              </button>
            )}
            <button onClick={() => set(true)}>
              <FolderPlus size={15} /> New workspace
            </button>
            {wid && (
              <button onClick={() => go('Autonomous Research')}>
                <Bot size={16} /> Start research
              </button>
            )}
          </div>
        </div>
      </section>
      {create && (
        <Modal name="New workspace" close={() => set(false)}>
          <WorkspaceForm close={() => set(false)} />
        </Modal>
      )}
      <div className="labStats pulseStats">
        {metrics.map(([name, value, Icon, path]) => (
          <div key={name}>
            <button
              aria-label={
                name === 'Research papers'
                  ? 'Papers in library · ' + value
                  : 'Count · ' + name + ' · ' + value
              }
              onClick={() => visit(path)}
            >
              <Icon size={17} />
              {name}
              <strong>{value ?? '—'}</strong>
            </button>
          </div>
        ))}
      </div>
      <section className="card pathCard">
        <div className="sectionHead">
          <h2>Research workflow</h2>
          <div className="row">
            <button className="textButton" onClick={() => visit('Paper Comparison')}>
              <GitCompare size={15} /> Compare papers
            </button>
            <button className="secondary" onClick={() => visit('Experiment Studio')}>
              <FlaskConical size={15} /> Create experiment
            </button>
          </div>
        </div>
        <Journey s={s} papers={n ?? 0} />
      </section>
      <div className="deskGrid">
        <section className="card">
          <div className="sectionHead">
            <h2>Recent research</h2>
            <button className="textButton" onClick={() => visit('Workspace overview')}>
              Timeline <ArrowUpRight size={14} />
            </button>
          </div>
          <Segments
            label="Recent research"
            selected={feed}
            onChange={tab}
            options={['Added', 'Opened', 'Runs', 'Hypotheses', 'Workspaces']}
          />
          {feed === 'Added' &&
            (recent?.length ? (
              recent.map((p) => (
                <button key={p.id} className="activityLink" onClick={() => open(p.id, p.workspace_id)}>
                  <FileText size={16} />
                  <span>
                    {p.title}
                    <small>
                      {countLabel(p.pages, 'page')} · {new Date(p.created_at).toLocaleDateString()}
                    </small>
                  </span>
                  <Status status={p.status} />
                  <ChevronRight size={15} />
                </button>
              ))
            ) : (
              <p className="muted">Upload a PDF to inspect its claims and sources.</p>
            ))}
          {feed === 'Opened' &&
            (visited.length ? (
              visited.map(([id, w]) => <Recent key={id} id={id} wid={w} />)
            ) : (
              <p className="muted">Papers you open this session appear here.</p>
            ))}
          {feed === 'Workspaces' &&
            projects.data?.items?.map((p) => (
              <button
                key={p.id}
                className="activityLink"
                onClick={() => {
                  choose(p)
                  go('Workspace overview')
                }}
              >
                <Layers3 size={16} />
                {p.name}
                <b>{countLabel(p.paper_count, 'paper')}</b>
              </button>
            ))}
          {['Runs', 'Hypotheses'].includes(feed) && (
            <>
              {activity
                .filter((x) => x.kind === (feed === 'Runs' ? 'experiment' : 'hypothesis'))
                .slice(0, 6)
                .map((x) => (
                  <button key={x.key} className="activityLink" onClick={() => jump(x)}>
                    {x.title}
                    <Status status={x.status} />
                  </button>
                ))}
              <small>
                {!activity.some((x) => x.kind === (feed === 'Runs' ? 'experiment' : 'hypothesis'))
                  ? 'No ' + feed.toLowerCase() + ' in'
                  : 'From'}{' '}
                the latest {countLabel(activity.length, 'research record')}.
              </small>
            </>
          )}
          {!project && (
            <p className="muted">
              {countLabel(d.workspaces, 'workspace')} · {countLabel(d.testable, 'testable claim')} ·{' '}
              {countLabel(d.needs_information, 'paper needs', 'papers need')}
              more detail
            </p>
          )}
          <button className="activityLink waiting" onClick={() => visit('Approval Center')}>
            <ClipboardCheck size={17} />
            {countLabel(s.approvals, 'pending approval')}
            <b>Review →</b>
          </button>
        </section>
        <section className="card">
          <h2>Activity breakdown</h2>
          <Segments
            label="Activity breakdown"
            options={Object.keys(graph)}
            selected={chart}
            onChange={select}
          />
          <Distribution key={chart} entries={Object.entries(graph[chart] || {})} label={chart} />
          {!!dates.size && (
            <Series
              label={chart + ' added · latest ' + activity.length + ' records'}
              points={[...dates].map(([name, value]) => ({ name, value }))}
            />
          )}
        </section>
      </div>
      {!!state.data?.runs?.length && (
        <section className="card">
          <h2>Latest measurements</h2>
          {state.data.runs.map((r) => (
            <button
              className="activityLink"
              key={r.id}
              onClick={() =>
                perform(async () => {
                  if (!wid) choose(await api('/v1/workspaces/' + r.workspace_id))
                  go('Experiment History', { run: r.id })
                })
              }
            >
              <FlaskConical size={16} />
              <span>
                {r.title}
                <small>{new Date(r.at).toLocaleString()}</small>
              </span>
              <b>
                {Object.entries(r.metrics)
                  .map(([k, v]) => pretty(k) + ' ' + (v == null ? '—' : Number(v.toPrecision(6))))
                  .join(' · ') || pretty(r.status)}
              </b>
            </button>
          ))}
        </section>
      )}
      <Loading query={history} />
    </>
  )
}
function Recent({ id, wid }: { id: number; wid: number }) {
  const { open } = useLab()
  const paper = useData<Paper>('/papers/' + id)
  return paper.data?.title ? (
    <button className="activityLink" onClick={() => open(id, wid)}>
      <FileText size={16} />
      {paper.data.title}
    </button>
  ) : (
    <Loading query={paper} />
  )
}
