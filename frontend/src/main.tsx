import React, { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'
import './lab/lab.css'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import {
  Activity,
  BookOpen,
  BarChart3,
  Boxes,
  Bot,
  Brain,
  ClipboardCheck,
  ChartNoAxesCombined,
  CircleCheck,
  Compass,
  Database,
  FileCheck,
  FileText,
  GitCompare,
  History,
  Lightbulb,
  ListTodo,
  MessagesSquare,
  Network as NetworkIcon,
  ScrollText,
  SlidersHorizontal,
  SquareTerminal,
  Wrench,
  LayoutDashboard,
  Folders,
  LibraryBig,
  ScanText,
  ListChecks,
  Settings2,
  FlaskConical,
  RefreshCw,
} from 'lucide-react'
import { Lab, type LabState, type Intent } from './lab/context'
import '@fontsource-variable/inter/wght.css'
import '@fontsource/jetbrains-mono/latin-400.css'
import './lab/system.css'
import { Access } from './lab/Identity'
import { Shell, trackPaper } from './lab/Shell'
import { Workspaces, Overview, CapabilitiesPanel } from './lab/Home'
import { Library } from './lab/Library'
import { Analysis } from './lab/Analysis'
import { Assistant, ResearchSettings } from './lab/Research'
import { Comparisons, Gaps } from './lab/Studies'
import { Discovery } from './lab/Discovery'
const Laboratory = lazy(() => import('./lab/Laboratory'))
const Autonomous = lazy(() => import('./lab/Autonomous'))
const agentPages = [
  'Autonomous Research',
  'Agent Activity',
  'Approval Center',
  'Code Repair Lab',
  'Optimization Lab',
  'Hypothesis Lab',
  'Research Memory',
  'Autonomous Reports',
] as const
const labPages = [
  'Dataset Library',
  'Dataset Intelligence',
  'Experiment Studio',
  'Experiment History',
  'Verification Reports',
] as const
const Network = lazy(() => import('./lab/Network'))
import { Claims } from './lab/Claims'
const Portfolio = lazy(() => import('./lab/Portfolio'))
const iconFor = {
  Dashboard: LayoutDashboard,
  'Research Workspaces': Folders,
  'Workspace overview': Boxes,
  'Paper Library': LibraryBig,
  'Paper Analysis': ScanText,
  'Dataset Library': Database,
  'Research Assistant': MessagesSquare,
  'Research Discovery': Compass,
  'Scientific Claims': ListChecks,
  'Knowledge Graph': NetworkIcon,
  'Paper Comparison': GitCompare,
  'Research Gaps': Lightbulb,
  'Dataset Intelligence': ChartNoAxesCombined,
  'Experiment Studio': FlaskConical,
  'Experiment History': History,
  'Verification Reports': FileCheck,
  'Autonomous Research': Bot,
  'Agent Activity': Activity,
  'Approval Center': ClipboardCheck,
  'Code Repair Lab': Wrench,
  'Optimization Lab': SlidersHorizontal,
  'Hypothesis Lab': Lightbulb,
  'Research Reports': ScrollText,
  'Research Memory': Brain,
  'Autonomous Reports': FileText,
  Evaluation: BarChart3,
  Operations: Activity,
  Settings: Settings2,
  'Research Papers': BookOpen,
  'Claim Verification': CircleCheck,
  Experiments: SquareTerminal,
  'Agent Workflow': ListTodo,
}
const groups: Partial<Record<Page, string>> = {
  Dashboard: 'Workspace',
  'Research Assistant': 'Research intelligence',
  'Dataset Intelligence': 'Experimentation',
  'Autonomous Research': 'Autonomous intelligence',
  'Research Reports': 'System',
  'Research Papers': 'Legacy tools',
}

const client = new QueryClient({ defaultOptions: { queries: { refetchOnWindowFocus: false } } })

import { ResearchAssistant } from './ResearchAssistant'
import { createApi, validatePdf } from './api'
const KnowledgeGraph = lazy(() => import('./KnowledgeGraph').then((m) => ({ default: m.KnowledgeGraph })))

type Project = { id: number; name: string }
type Claim = {
  id: number
  paper_id: number
  paper_title: string
  text: string
  reported_value: number
  page_number: number
  dataset: string | null
  model: string | null
  metric: string
  extraction_method: string
}
type Paper = {
  id: number
  title: string
  filename: string
  pages: number
  fixture: boolean
  claims?: Claim[]
}
type Experiment = {
  id: number
  status: string
  code: string
  code_sha256: string
  plan: Record<string, unknown>
}
type Run = {
  id: number
  experiment_id?: number
  status: string
  logs?: string
  metrics: Record<string, unknown> | null
  verification: Record<string, unknown> | null
}
type Workflow = { stage: string; next: string[]; events: Array<{ agent: string; detail: string }> }
type Activity = {
  claims: Claim[]
  experiments: Array<{ id: number; status: string; created_at: string; latest_run_id: number | null }>
  runs: Run[]
  reports: Array<{
    id: number
    experiment_id: number
    run_id: number | null
    download_url: string
    created_at: string
  }>
}
type Dashboard = {
  projects: number
  papers: number
  claims: number
  experiments: number
  completed_runs: number
}
const pages = Object.keys(iconFor) as (keyof typeof iconFor)[]
const resolvePage = () => {
  try {
    return pages.find((p) => p === decodeURIComponent(location.hash.slice(1))) || 'Dashboard'
  } catch {
    return 'Dashboard'
  }
}
type Page = (typeof pages)[number]
const descriptions: Record<Page, string> = {
  Dashboard: '',
  'Workspace overview': 'Trace each claim from its source to recorded outcomes.',
  Evaluation: 'Explore the recorded benchmarks, sample sizes and limits of each study.',
  Operations: 'Service signals and job activity across your workspaces.',
  'Research Workspaces': 'Organize related papers by topic and track recent activity.',
  'Paper Library': 'Manage source documents in this workspace.',
  'Paper Analysis': 'Inspect extracted information alongside the original pages.',
  'Scientific Claims':
    'Review source passages and correct model extractions. Acceptance records your review only.',
  'Research Papers': 'Source documents, extracted claims, and page-level evidence.',
  'Research Assistant': 'Ask questions with traceable research evidence.',
  'Claim Verification': 'Review source claims before planning a reproduction.',
  Experiments: 'Inspect code, approve a version, and measure an isolated run.',
  'Agent Workflow': 'Inspect the checkpointed, deterministic Iris workflow.',
  'Knowledge Graph': 'Explore reported relationships and inspect the underlying evidence.',
  'Paper Comparison': 'Compare methods, experimental conditions and reported results.',
  'Research Gaps': 'Review possible research directions within the selected collection.',
  'Research Discovery': 'Search public sources for related work.',
  'Dataset Library': 'Register source data, inspect its provenance and keep each version.',
  'Dataset Intelligence': 'Explore quality, distributions and leakage before training.',
  'Experiment Studio': 'Turn a paper claim into an experiment you can review and reproduce.',
  'Experiment History': 'Monitor executions, inspect measurements and compare runs.',
  'Verification Reports': 'Review numerical agreement alongside experimental conditions.',
  'Autonomous Research': 'Plan an investigation and review its approval requirements.',
  'Agent Activity': 'Trace the supervisor, specialist work and evidence for each decision.',
  'Approval Center': 'Inspect frozen operations before a worker can run them.',
  'Code Repair Lab': 'Inspect failed runs and validate bounded corrections.',
  'Optimization Lab': 'Compare validation trials and review final evaluation separately.',
  'Hypothesis Lab': 'Register and evaluate controlled, evidence-backed comparisons.',
  'Research Memory': 'Review stored sources, tasks and procedures in this workspace.',
  'Autonomous Reports': 'Review findings, unresolved questions and the execution record.',
  'Research Reports': 'Download saved evidence and verification reports.',
  Settings: 'Workspace appearance and backend service diagnostics.',
}
const blankActivity: Activity = { claims: [], experiments: [], runs: [], reports: [] }
const date = (value: string) => new Date(value).toLocaleString()

class ErrorBoundary extends React.Component<{ children: React.ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    return this.state.failed ? (
      <section className="card error" role="alert">
        <h2>This view could not be displayed</h2>
        <p>Your saved work remains on the server. Reload to reconnect.</p>
        <button onClick={() => location.reload()}>Reload workspace</button>
      </section>
    ) : (
      this.props.children
    )
  }
}

function App() {
  const [selected, selectAnalysis] = useState<{ id: number; page: number } | null>(null)
  const [token, setToken] = useState(() => sessionStorage.getItem('replicai-token') || '')
  const expire = useCallback(() => {
    sessionStorage.removeItem('replicai-token')
    client.clear()
    sessionStorage.removeItem('rai:papers')
    sessionStorage.removeItem('rai:recent')
    setProject(null)
    setProjects([])
    selectAnalysis(null)
    setToken('')
  }, [])
  const api = useMemo(() => createApi(token, expire), [token, expire])
  const [intent, setIntent] = useState<Intent>({})
  const [projects, setProjects] = useState<Project[]>([]),
    [projectName, setProjectName] = useState('')
  const [project, setProject] = useState<Project | null>(null),
    [papers, setPapers] = useState<Paper[]>([])
  const [paper, setPaper] = useState<Paper | null>(null),
    [activity, setActivity] = useState<Activity>(blankActivity)
  const [legacyGraphVisible, showLegacyGraph] = useState(!!token && token !== 'cookie')
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [page, setPage] = useState<Page>(() => resolvePage())
  const [theme, setTheme] = useState(() => window.localStorage.getItem('replicai-theme') || 'light')
  const [query, setQuery] = useState(''),
    [searched, setSearched] = useState(false)
  const [evidence, setEvidence] = useState<
    Array<{ paper_id: number; page: number; quote: string; score: number }>
  >([])
  const [experiment, setExperiment] = useState<Experiment | null>(null),
    [code, setCode] = useState('')
  const [run, setRun] = useState<Run | null>(null),
    [workflow, setWorkflow] = useState<Workflow | null>(null)
  const [message, setMessage] = useState(''),
    [notice, setNotice] = useState(''),
    [busy, setBusy] = useState(false)
  const [services, setServices] = useState<Record<string, unknown> | null>(null)
  const titleRef = useRef<HTMLHeadingElement>(null)
  const operation = useRef(false)
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('replicai-theme', theme)
  }, [theme])
  useEffect(() => {
    const sync = () => {
      if (resolvePage() !== page) {
        setIntent({})
        setPage(resolvePage())
      }
    }
    addEventListener('hashchange', sync)
    return () => removeEventListener('hashchange', sync)
  }, [page])
  useEffect(() => {
    titleRef.current?.focus({ preventScroll: true })
    window.scrollTo(0, 0)
  }, [page])
  useEffect(() => {
    if (!notice) return
    const timer = setTimeout(() => setNotice(''), 6500)
    return () => clearTimeout(timer)
  }, [notice])
  function navigate(next: Page, nextIntent: Intent = {}) {
    setIntent(nextIntent)
    setMessage('')
    setNotice('')
    setPage(next)
    location.hash = encodeURIComponent(next)
  }
  async function action(work: () => Promise<void>) {
    if (operation.current) return
    operation.current = true
    setBusy(true)
    setMessage('')
    setNotice('')
    try {
      await work()
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Unexpected error')
    } finally {
      operation.current = false
      setBusy(false)
    }
  }
  const loadProjects = async () => setProjects(await api('/projects'))
  async function refresh(id?: number) {
    const [stats, list] = await Promise.all([api('/dashboard'), api('/projects')])
    setDashboard(stats)
    setProjects(list)
    if (id) {
      const [library, saved] = await Promise.all([
        api(`/projects/${id}/papers`),
        api(`/projects/${id}/activity`),
      ])
      setPapers(library)
      setActivity(saved)
    }
  }
  useEffect(() => {
    if (!token) return
    let active = true
    Promise.all([api('/projects'), api('/dashboard')])
      .then(([list, stats]) => {
        if (active) {
          setProjects(list)
          setDashboard(stats)
        }
      })
      .catch((e) => {
        if (active) setMessage(String(e))
      })
    return () => {
      active = false
    }
  }, [api, token])
  useEffect(() => {
    if (!project) return
    let active = true
    Promise.all([api(`/projects/${project.id}/papers`), api(`/projects/${project.id}/activity`)])
      .then(([library, saved]) => {
        if (active) {
          setPapers(library)
          setActivity(saved)
        }
      })
      .catch((e) => {
        if (active) setMessage(String(e))
      })
    return () => {
      active = false
    }
  }, [project?.id, api])
  useEffect(() => {
    if (!run || !['running', 'pending'].includes(run.status)) return
    let active = true
    const timer = setInterval(
      () =>
        api(`/runs/${run.id}`)
          .then(async (value) => {
            if (!active) return
            setRun(value)
            if (!['running', 'pending'].includes(value.status)) {
              setExperiment((current) => (current ? { ...current, status: value.status } : null))
              if (project) await refresh(project.id)
            }
          })
          .catch((e) => {
            if (active) setMessage(String(e))
          }),
      1500,
    )
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [run?.id, run?.status, api])
  useEffect(() => {
    if (!experiment) return
    let active = true
    api(`/experiments/${experiment.id}/workflow`)
      .then((value) => {
        if (active) setWorkflow(value)
      })
      .catch((e) => {
        if (active) setMessage(String(e))
      })
    return () => {
      active = false
    }
  }, [experiment?.id, run?.status, api])
  function selectProject(item: Project | null) {
    setIntent({})
    selectAnalysis(null)
    setProject(item)
    setPapers([])
    setActivity(blankActivity)
    setEvidence([])
    setSearched(false)
    setPaper(null)
    setExperiment(null)
    setRun(null)
    setWorkflow(null)
    setCode('')
    setMessage('')
    setNotice('')
  }
  async function authenticate(kind: 'register' | 'login', email: string, password: string) {
    if (kind === 'login' && (!email.includes('@') || !password)) {
      setMessage('Enter your email and password to sign in.')
      return
    }
    if (kind === 'register' && (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()) || password.length < 12)) {
      setMessage('Enter a valid email and a password of at least 12 characters to create an account.')
      return
    }
    await action(async () => {
      if (kind === 'register')
        await api('/v1/auth/register', { method: 'POST', body: JSON.stringify({ email, password }) })
      await api('/v1/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
      selectProject(null)
      setProjects([])
      setDashboard(null)

      sessionStorage.setItem('replicai-token', 'cookie')
      setToken('cookie')
      navigate('Dashboard')
    })
  }
  async function openExperiment(id: number) {
    const saved = await api(`/experiments/${id}`)
    const latest = activity.experiments.find((e) => e.id === id)?.latest_run_id
    const result = latest ? await api(`/runs/${latest}`) : null
    setExperiment(saved)
    setCode(saved.code)
    setRun(result)
    navigate('Experiments')
  }
  async function download(path: string, filename: string) {
    const response = await fetch(`/api${path}`, {
      headers: token === 'cookie' ? {} : { Authorization: `Bearer ${token}` },
      signal: AbortSignal.timeout(60_000),
    })
    if (!response.ok)
      throw new Error(
        `Download failed (${response.status}). The file may be unavailable or your session expired.`,
      )
    const href = URL.createObjectURL(await response.blob())
    const anchor = document.createElement('a')
    anchor.href = href
    anchor.download = filename
    anchor.click()
    setTimeout(() => URL.revokeObjectURL(href), 1000)
  }
  async function plan(claim: Claim) {
    const created = await api(`/claims/${claim.id}/experiments`, { method: 'POST' })
    setExperiment(created)
    setCode(created.code)
    setRun(null)
    setWorkflow(null)
    await refresh(project!.id)
    navigate('Experiments')
  }
  const activeRun = run && ['running', 'pending'].includes(run.status)
  const executed = !!run
  const projectRequired = ![
    'Dashboard',
    'Settings',
    'Research Workspaces',
    'Operations',
    'Evaluation',
  ].includes(page)
  const logout = () =>
    action(async () => {
      await api('/v1/auth/logout', { method: 'POST' })
      selectProject(null)
      setDashboard(null)
      setProjects([])
      expire()
    })
  const lab: LabState = {
    message,
    api,
    token,
    busy,
    project,
    intent,
    choose: selectProject,
    go: navigate,
    open: (id, workspace, sourcePage = 1) => {
      trackPaper(id, workspace)
      if (workspace !== project?.id) selectProject(projects.find((p) => p.id === workspace) || null)
      selectAnalysis({ id, page: sourcePage })
      navigate('Paper Analysis')
    },
    perform: (work, notice) =>
      action(async () => {
        await work()
        await Promise.all([loadProjects(), client.invalidateQueries({ queryKey: ['lab'] })])
        if (notice) setNotice(notice)
      }),
  }
  const toggleTheme = () => setTheme(theme === 'dark' ? 'light' : 'dark')
  if (!token)
    return (
      <Access
        theme={theme}
        toggle={toggleTheme}
        busy={busy}
        message={message}
        clear={() => setMessage('')}
        submit={authenticate}
      />
    )
  return (
    <Lab.Provider value={lab}>
      <Shell
        theme={theme}
        toggle={toggleTheme}
        titleRef={titleRef}
        pages={pages}
        icons={iconFor}
        groups={groups}
        page={page}
        navigate={navigate}
        projects={projects}
        logout={logout}
        onSwitch={(item) => {
          if (
            experiment &&
            code !== experiment.code &&
            !confirm('Discard unsaved code changes and switch projects?')
          )
            return false
          selectProject(item)
          return true
        }}
        quickCreate={
          <form
            className="projectForm"
            onSubmit={(e) => {
              e.preventDefault()
              action(async () => {
                const created = await api('/projects', {
                  method: 'POST',
                  body: JSON.stringify({ name: projectName.trim() }),
                })
                setProjectName('')
                await loadProjects()
                selectProject(created)
                await refresh(created.id)
                await client.invalidateQueries()
              })
            }}
          >
            <label>
              New project
              <input
                placeholder="Project name"
                maxLength={200}
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
              />
            </label>
            <button className="secondary" disabled={busy || !projectName.trim()}>
              Create project
            </button>
          </form>
        }
      >
        <div className="pageHead" data-page={page}>
          <div>
            <h1 ref={titleRef} tabIndex={-1}>
              {page}
            </h1>
            <p className="muted">{descriptions[page]}</p>
          </div>
          <button
            className="secondary"
            disabled={busy}
            onClick={() =>
              action(async () => {
                await refresh(project?.id)
                await client.invalidateQueries()
              })
            }
          >
            <RefreshCw size={14} /> Refresh
          </button>
        </div>
        {busy && (
          <div className="progress" role="status">
            <span />
            Processing request…
          </div>
        )}
        {message && (
          <p role="alert" className="error">
            {message}
          </p>
        )}
        {notice && (
          <p role="status" className="notice">
            {notice}{' '}
            <button aria-label="Dismiss notification" className="textButton" onClick={() => setNotice('')}>
              ×
            </button>
          </p>
        )}
        {page === 'Research Workspaces' && <Workspaces />}
        {(page === 'Evaluation' || page === 'Operations') && (
          <Suspense fallback={<p>Loading…</p>}>
            <Portfolio mode={page === 'Evaluation' ? 'evaluation' : 'operations'} />
          </Suspense>
        )}
        {page === 'Settings' && (
          <>
            <section className="card look">
              <h2>Appearance</h2>
              <p className="muted">Saved in this browser. Use ⌘ K or Ctrl K to search the lab.</p>
              <div className="row">
                {['light', 'dark'].map((t) => (
                  <button key={t} className={t} aria-pressed={t === theme} onClick={() => setTheme(t)}>
                    <i />
                    <span>{t} theme</span>
                  </button>
                ))}
              </div>
            </section>
            <CapabilitiesPanel />
            <ResearchSettings />
          </>
        )}
        {page === 'Dashboard' && (
          <>
            <Overview />
            <details className="history">
              <summary>All-workspace statistics and measurements</summary>
              <Suspense fallback={<p>Loading activity…</p>}>
                <Portfolio mode="dashboard" />
              </Suspense>
            </details>
            <details className="history">
              <summary>
                Quick project totals across workspaces · {dashboard?.experiments ?? '—'}{' '}
                {dashboard?.experiments === 1 ? 'experiment' : 'experiments'} ·{' '}
                {dashboard?.completed_runs ?? '—'} completed{' '}
                {dashboard?.completed_runs === 1 ? 'run' : 'runs'}
              </summary>
              {project && (
                <section className="card">
                  <h2>Quick project history for {project.name}</h2>
                  {activity.runs.length ? (
                    <div className="tableWrap">
                      <table>
                        <thead>
                          <tr>
                            <th>Run</th>
                            <th>Experiment</th>
                            <th>Status</th>
                            <th>Measured metrics</th>
                          </tr>
                        </thead>
                        <tbody>
                          {activity.runs.map((r) => (
                            <tr key={r.id}>
                              <td>#{r.id}</td>
                              <td>
                                <button
                                  className="textButton"
                                  disabled={busy}
                                  onClick={() => action(() => openExperiment(r.experiment_id!))}
                                >
                                  Experiment #{r.experiment_id}
                                </button>
                              </td>
                              <td>{r.status}</td>
                              <td>{r.metrics ? JSON.stringify(r.metrics) : 'No measured result'}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : (
                    <p className="muted">No experiment has executed in this project.</p>
                  )}
                </section>
              )}
            </details>
          </>
        )}
        {projectRequired && !project && (
          <section className="card empty">
            <p className="eyebrow">PROJECT REQUIRED</p>
            <h2>Select a research project</h2>
            <p className="muted">Choose a workspace to continue.</p>
            <button onClick={() => navigate('Research Workspaces')}>Manage workspaces</button>
          </section>
        )}
        {project && (
          <>
            {(page === 'Workspace overview' || page === 'Research Reports') && (
              <Suspense fallback={<p>Loading research records…</p>}>
                <Portfolio
                  key={project.id + page}
                  mode={page === 'Research Reports' ? 'reports' : 'workspace'}
                />
              </Suspense>
            )}
            {page === 'Paper Library' && <Library key={project.id} />}
            {page === 'Paper Analysis' &&
              (selected ? (
                <Analysis key={selected.id + '-' + selected.page} id={selected.id} initial={selected.page} />
              ) : (
                <Library key={project.id} selectOnly />
              ))}
            {page === 'Scientific Claims' && <Claims key={project.id} />}
            <div hidden={page !== 'Research Papers'} className="viewStack">
              <section className="card">
                <div className="sectionHead">
                  <div>
                    <h2>Source library</h2>
                    <p className="muted">
                      Legacy experiment upload · up to 20 MB. Use Paper Library for OCR and full analysis.
                    </p>
                  </div>
                  <button
                    className="danger"
                    disabled={busy}
                    onClick={() =>
                      action(async () => {
                        if (
                          !confirm(`Delete ${project.name}, including its papers, experiments, and reports?`)
                        )
                          return
                        await api(`/projects/${project.id}`, { method: 'DELETE' })
                        selectProject(null)
                        await refresh()
                      })
                    }
                  >
                    Delete project
                  </button>
                </div>
                <div className="uploadZone">
                  <label>
                    Upload research PDF
                    <input
                      type="file"
                      accept=".pdf,application/pdf"
                      disabled={busy}
                      onChange={(e) => {
                        const file = e.currentTarget.files?.[0]
                        e.currentTarget.value = ''
                        if (!file) return
                        action(async () => {
                          validatePdf(file)
                          const data = new FormData()
                          data.append('file', file)
                          const result = await api(`/projects/${project.id}/papers`, {
                            method: 'POST',
                            body: data,
                          })
                          await refresh(project.id)
                          setNotice(
                            `Paper saved. Graph: ${result.graph_status}. Vector index: ${result.vector_status}.`,
                          )
                        })
                      }}
                    />
                  </label>
                  <span className="muted">or</span>
                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={() =>
                      action(async () => {
                        const result = await api(`/projects/${project.id}/sample`, { method: 'POST' })
                        await refresh(project.id)
                        setNotice(
                          `Synthetic fixture saved. Graph: ${result.graph_status}. Vector index: ${result.vector_status}.`,
                        )
                      })
                    }
                  >
                    Add synthetic sample
                  </button>
                </div>
                {papers.length ? (
                  papers.map((item) => (
                    <button
                      disabled={busy}
                      className={`paperButton ${paper?.id === item.id ? 'activePaper' : ''}`}
                      key={item.id}
                      onClick={() =>
                        action(async () => {
                          setPaper(await api(`/papers/${item.id}`))
                        })
                      }
                    >
                      <strong>{item.title}</strong>
                      <small>
                        {item.pages} page(s) · {item.filename}
                        {item.fixture ? ' · SYNTHETIC FIXTURE' : ''}
                      </small>
                      <span>Inspect paper →</span>
                    </button>
                  ))
                ) : (
                  <div className="empty">
                    <h3>Your library is empty</h3>
                    <p className="muted">
                      Upload a paper or use the labeled synthetic Iris fixture to explore the supported
                      workflow.
                    </p>
                  </div>
                )}
              </section>
              {paper && (
                <section className="card">
                  <div className="sectionHead">
                    <div>
                      <p className="eyebrow">PAPER {paper.id}</p>
                      <h2>{paper.title}</h2>
                    </div>
                    <button
                      className="secondary"
                      disabled={busy}
                      onClick={() => action(() => download(`/papers/${paper.id}/file`, paper.filename))}
                    >
                      Download PDF
                    </button>
                  </div>
                  <p className="muted">
                    {paper.claims?.length || 0} candidate claims · Review against the original source.
                  </p>
                  {paper.claims?.map((claim) => (
                    <article className="claim" key={claim.id}>
                      <p>{claim.text}</p>
                      <small>
                        Page {claim.page_number} · {claim.extraction_method}
                      </small>
                    </article>
                  ))}
                  <button onClick={() => navigate('Claim Verification')}>Review project claims</button>
                </section>
              )}
              <section className="card">
                <h2>Search source evidence</h2>
                <form
                  className="row"
                  onSubmit={(e) => {
                    e.preventDefault()
                    action(async () => {
                      const result = await api(
                        `/projects/${project.id}/search?q=${encodeURIComponent(query.trim())}`,
                      )
                      setEvidence(result.evidence)
                      setSearched(true)
                    })
                  }}
                >
                  <input
                    aria-label="Search papers"
                    required
                    minLength={2}
                    maxLength={300}
                    placeholder="Search ingested pages"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                  />
                  <button disabled={busy || query.trim().length < 2}>Search</button>
                </form>
                {evidence.map((hit, i) => (
                  <blockquote key={i}>
                    <p>{hit.quote}</p>
                    <small>
                      Paper #{hit.paper_id} · page {hit.page} · BM25 {hit.score.toFixed(3)}
                    </small>
                  </blockquote>
                ))}
                <p className="muted">
                  {searched && !evidence.length
                    ? 'No matching evidence. Try a different phrase.'
                    : 'Exact page citations from keyword retrieval; no AI answer is generated here.'}
                </p>
              </section>
            </div>
            {page === 'Paper Comparison' && <Comparisons key={project.id} />}
            {page === 'Research Gaps' && <Gaps key={project.id} />}
            {agentPages.some((label) => label === page) && (
              <Suspense fallback={<p>Loading research workflows…</p>}>
                <Autonomous key={project.id} page={page} />
              </Suspense>
            )}
            {labPages.some((label) => page === label) && (
              <Suspense fallback={<p>Loading laboratory…</p>}>
                <Laboratory key={project.id} page={page} />
              </Suspense>
            )}
            {page === 'Research Discovery' && <Discovery key={project.id} />}
            {page === 'Research Assistant' && <Assistant key={project.id} />}
            <div hidden={page !== 'Research Assistant'}>
              <details open={token !== 'cookie'}>
                <summary>Legacy assistant, extraction and evaluation tools</summary>
                <ResearchAssistant
                  key={`assistant:${project.id}:${token}`}
                  projectId={project.id}
                  token={token}
                  papers={papers}
                  api={api}
                />
              </details>
            </div>
            {page === 'Claim Verification' && (
              <section className="card">
                <h2>
                  Candidate claims <small>({activity.claims.length})</small>
                </h2>
                <p className="muted">
                  Extracted candidates require source review. Experiment planning supports only the included
                  synthetic Iris fixture.
                </p>
                {activity.claims.length ? (
                  activity.claims.map((claim) => (
                    <article className="claim" key={claim.id}>
                      <small>
                        {claim.paper_title} · page {claim.page_number}
                      </small>
                      <h3>{claim.text}</h3>
                      <dl className="facts">
                        <div>
                          <dt>Reported {claim.metric}</dt>
                          <dd>{(claim.reported_value * 100).toFixed(2)}%</dd>
                        </div>
                        <div>
                          <dt>Dataset</dt>
                          <dd>{claim.dataset || 'Unknown'}</dd>
                        </div>
                        <div>
                          <dt>Model</dt>
                          <dd>{claim.model || 'Unknown'}</dd>
                        </div>
                      </dl>
                      <p className="muted">{claim.extraction_method}</p>
                      <button
                        disabled={busy || !papers.find((p) => p.id === claim.paper_id)?.fixture}
                        onClick={() => action(() => plan(claim))}
                      >
                        Plan experiment
                      </button>
                      {!papers.find((p) => p.id === claim.paper_id)?.fixture && (
                        <small> General paper reproduction is unavailable.</small>
                      )}
                    </article>
                  ))
                ) : (
                  <p className="muted">Upload a paper to inspect detected metric claims.</p>
                )}
              </section>
            )}
            {page === 'Experiments' && (
              <>
                <section className="card">
                  <h2>Saved experiments</h2>
                  {activity.experiments.length ? (
                    <div className="tableWrap">
                      <table>
                        <thead>
                          <tr>
                            <th>Experiment</th>
                            <th>Status</th>
                            <th>Created</th>
                            <th>Action</th>
                          </tr>
                        </thead>
                        <tbody>
                          {activity.experiments.map((e) => (
                            <tr key={e.id}>
                              <td>#{e.id}</td>
                              <td>
                                <span className="status">{e.status}</span>
                              </td>
                              <td>{date(e.created_at)}</td>
                              <td>
                                <button
                                  className="secondary"
                                  disabled={busy || (!!experiment && code !== experiment.code)}
                                  onClick={() => action(() => openExperiment(e.id))}
                                >
                                  Open experiment #{e.id}
                                </button>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : (
                    <p className="muted">No plans yet. Select a supported claim in Claim Verification.</p>
                  )}
                </section>
                {experiment && (
                  <section className="card">
                    <p className="eyebrow">
                      EXPERIMENT {experiment.id} / {experiment.status}
                    </p>
                    <h2>Review, approve, execute</h2>
                    <details>
                      <summary>Experiment plan and claim snapshot</summary>
                      <pre>{JSON.stringify(experiment.plan, null, 2)}</pre>
                    </details>
                    <label>
                      Python source
                      <textarea
                        disabled={!!activeRun || executed}
                        rows={18}
                        spellCheck={false}
                        value={code}
                        onChange={(e) => setCode(e.target.value)}
                      />
                    </label>
                    <small>
                      Code SHA-256: <code>{experiment.code_sha256}</code>
                    </small>
                    {code !== experiment.code && <p role="status">Unsaved changes. Save before approval.</p>}
                    <div className="row actionBar">
                      <button
                        className="secondary"
                        disabled={busy || !!activeRun || executed || code === experiment.code || !code.trim()}
                        onClick={() =>
                          action(async () => {
                            const updated = await api(`/experiments/${experiment.id}/code`, {
                              method: 'PUT',
                              body: JSON.stringify({ code }),
                            })
                            setExperiment({
                              ...experiment,
                              code,
                              code_sha256: updated.code_sha256,
                              status: 'draft',
                            })
                            await refresh(project.id)
                            setNotice('Code saved. Previous approvals were invalidated.')
                          })
                        }
                      >
                        Save code
                      </button>
                      <button
                        disabled={
                          busy || executed || code !== experiment.code || experiment.status === 'approved'
                        }
                        onClick={() =>
                          action(async () => {
                            await api(`/experiments/${experiment.id}/approve`, { method: 'POST' })
                            setExperiment({ ...experiment, status: 'approved' })
                            await refresh(project.id)
                            setNotice('This exact code version is approved for one run.')
                          })
                        }
                      >
                        Approve this code
                      </button>
                      <button
                        disabled={
                          busy || executed || code !== experiment.code || experiment.status !== 'approved'
                        }
                        onClick={() =>
                          action(async () => {
                            const result = await api(`/experiments/${experiment.id}/runs`, {
                              method: 'POST',
                            })
                            setRun({
                              id: result.run_id,
                              status: result.status,
                              logs: '',
                              metrics: null,
                              verification: null,
                            })
                            setExperiment({ ...experiment, status: 'running' })
                            await refresh(project.id)
                          })
                        }
                      >
                        Run in Podman
                      </button>
                      <button
                        className="secondary"
                        disabled={busy || !!activeRun || code !== experiment.code}
                        onClick={() =>
                          action(async () => {
                            const report = await api(`/experiments/${experiment.id}/reports`, {
                              method: 'POST',
                            })
                            await refresh(project.id)
                            await download(report.download_url, `verification-${report.id}.pdf`)
                          })
                        }
                      >
                        Generate report
                      </button>
                    </div>
                    <p className="muted">
                      Requires rootless Podman and the prebuilt sandbox image. Each checkpoint executes once.
                      Reports generated before execution explicitly state that no measured result exists.
                    </p>
                    {run && (
                      <div>
                        <h3>
                          Run #{run.id} · {run.status}
                        </h3>
                        <pre>{run.logs || 'Waiting for execution logs…'}</pre>
                        {run.metrics && (
                          <>
                            <h3>Measured metrics</h3>
                            <pre>{JSON.stringify(run.metrics, null, 2)}</pre>
                          </>
                        )}
                        {run.verification && (
                          <>
                            <h3>Verification conclusion</h3>
                            <pre>{JSON.stringify(run.verification, null, 2)}</pre>
                          </>
                        )}
                      </div>
                    )}
                  </section>
                )}
              </>
            )}
            {page === 'Agent Workflow' && (
              <section className="card">
                <p className="eyebrow">CHECKPOINTED LANGGRAPH</p>
                <h2>Deterministic agent handoffs</h2>
                <p className="muted">
                  The existing workflow follows a fixed sequence. Autonomous routing and MCP tools are not
                  implemented.
                </p>
                {workflow && experiment ? (
                  <>
                    <p>
                      Experiment #{experiment.id} · Stage: <strong>{workflow.stage}</strong> · Next:{' '}
                      {workflow.next.join(', ') || 'complete'}
                    </p>
                    <ol className="timeline">
                      {workflow.events.map((event, i) => (
                        <li key={i}>
                          <strong>{event.agent}</strong>
                          <p>{event.detail}</p>
                        </li>
                      ))}
                    </ol>
                  </>
                ) : (
                  <p className="muted">Open a saved experiment to inspect its actual workflow events.</p>
                )}
              </section>
            )}
            {page === 'Knowledge Graph' && (
              <Suspense fallback={<p role="status">Loading graph explorer…</p>}>
                <Network key={project.id} />
                <details open={token !== 'cookie'} onToggle={(e) => showLegacyGraph(e.currentTarget.open)}>
                  <summary>Legacy Neo4j explorer</summary>
                  {legacyGraphVisible && <KnowledgeGraph projectId={project.id} token={token} api={api} />}
                </details>
              </Suspense>
            )}
            {page === 'Research Reports' && (
              <section className="card">
                <h2>Verification archive</h2>
                <p className="muted">
                  Reports preserve the claim snapshot. A report without a run contains no reproduced
                  measurements.
                </p>
                {activity.reports.length ? (
                  <div className="tableWrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Report</th>
                          <th>Experiment</th>
                          <th>Execution</th>
                          <th>Created</th>
                          <th>Export</th>
                        </tr>
                      </thead>
                      <tbody>
                        {activity.reports.map((r) => (
                          <tr key={r.id}>
                            <td>#{r.id}</td>
                            <td>#{r.experiment_id}</td>
                            <td>{r.run_id ? `Run #${r.run_id}` : 'Not executed'}</td>
                            <td>{date(r.created_at)}</td>
                            <td>
                              <button
                                className="secondary"
                                disabled={busy}
                                onClick={() =>
                                  action(() => download(r.download_url, `verification-${r.id}.pdf`))
                                }
                              >
                                Download report #{r.id}
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="muted">No saved reports. Open an experiment and choose Generate report.</p>
                )}
              </section>
            )}
          </>
        )}
        {page === 'Settings' && (
          <section className="card">
            <h2>Environment</h2>
            <h3>Service diagnostics</h3>
            <p className="muted">
              Configuration and secrets are managed on the backend. Probe services to inspect current
              availability.
            </p>
            <button
              disabled={busy}
              onClick={() =>
                action(async () => {
                  const checks = await Promise.allSettled([
                    api('/v1/system/legacy-execution'),
                    api('/ai/status?probe=true'),
                    api('/graph/health'),
                  ])
                  setServices(
                    Object.fromEntries(
                      checks.map((result, i) => [
                        ['execution', 'research', 'graph'][i],
                        result.status === 'fulfilled' ? result.value : { unavailable: String(result.reason) },
                      ]),
                    ),
                  )
                })
              }
            >
              Check services
            </button>
            {services && <pre>{JSON.stringify(services, null, 2)}</pre>}
          </section>
        )}
        <footer className="workspaceFooter">
          ReplicAI Lab <span>Evidence before conclusions.</span>
        </footer>
      </Shell>
    </Lab.Provider>
  )
}

createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <QueryClientProvider client={client}>
        <App />
      </QueryClientProvider>
    </ErrorBoundary>
  </React.StrictMode>,
)
