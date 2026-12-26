import { useEffect, useLayoutEffect, useRef, useState, type ReactNode, type RefObject } from 'react'
import {
  ChevronDown,
  ChevronRight,
  PanelLeftClose,
  PanelLeftOpen,
  Menu,
  Search,
  Bell,
  LogOut,
  Layers3,
  Check,
  ArrowUpRight,
  Activity,
  Command,
  BookOpen,
  X,
  Plus,
  type LucideIcon,
} from 'lucide-react'
import {
  type Project,
  type Route,
  type Paper,
  type List,
  type Intent,
  useLab,
  useData,
  usePreference,
  useDebounced,
} from './context'
import { Brand, ThemeButton } from './Identity'
import { WorkspaceForm } from './Home'
import type { Overview } from './Portfolio'

type Page = Route | 'Research Papers' | 'Experiments' | 'Claim Verification' | 'Agent Workflow'
type Props = {
  theme: string
  toggle: () => void
  pages: Page[]
  groups: Partial<Record<Page, string>>
  icons: Record<Page, LucideIcon>
  page: Page
  projects: Project[]
  logout: () => void
  onSwitch: (p: Project | null) => boolean
  quickCreate: ReactNode
  children: ReactNode
  titleRef: RefObject<HTMLHeadingElement | null>
  navigate: (p: Page, target?: Intent) => void
}

export function Modal({
  name,
  close,
  children,
  side = false,
}: {
  name: string
  close: () => void
  children: ReactNode
  side?: boolean
}) {
  const { message } = useLab()
  const ref = useRef<HTMLDialogElement>(null)
  useLayoutEffect(() => {
    const d = ref.current!
    d.showModal()
    // React mounts the field while the native dialog is still closed.
    d.querySelector<HTMLElement>('[data-initial-focus]')?.focus()
    return () => d.close()
  }, [])
  return (
    <dialog
      ref={ref}
      aria-label={name}
      className={side ? 'sheet' : 'popup'}
      onCancel={(e) => {
        e.preventDefault()
        close()
      }}
      onClick={(e) => {
        if (e.target === ref.current) close()
      }}
    >
      <div className="modalBody">
        <div className="sectionHead">
          <h2>{name}</h2>
          <button aria-label="Close" className="utility" onClick={close}>
            <X />
          </button>
        </div>
        {message && (
          <p className="error" role="alert">
            {message}
          </p>
        )}
        {children}
      </div>
    </dialog>
  )
}
export function trackPaper(id: number, workspace: number) {
  const rows = JSON.parse(sessionStorage.getItem('rai:papers') || '[]') as [number, number][]
  sessionStorage.setItem(
    'rai:papers',
    JSON.stringify([[id, workspace], ...rows.filter(([i]) => i !== id)].slice(0, 6)),
  )
}
type Action = { label: string; hint: string; icon: LucideIcon; run: () => void }
function Palette({ shell, close, create }: { shell: Props; close: () => void; create: () => void }) {
  const { project, open } = useLab()
  const [query, set] = useState(''),
    [active, pick] = useState(0)
  const text = useDebounced(query.trim()),
    q = encodeURIComponent(text),
    w = project?.id
  const scope = '?limit=5&q=' + q + (w ? '&workspace_id=' + w : '')
  const papers = useData<List<Paper>>(
    '/papers?limit=5&q=' + q + (w ? '&project_id=' + w : ''),
    undefined,
    !!text,
  )
  const claims = useData<
    List<{
      claim_id: string
      claim_text: string
      paper_id: number
      source_references: { page_number: number }[]
    }>
  >('/claims' + scope, undefined, !!w && !!text)
  const datasets = useData<List<{ id: string; name: string }>>('/datasets' + scope, undefined, !!w && !!text)
  const runs = useData<List<{ id: string; name: string; status: string }>>(
    '/runs' + scope,
    undefined,
    !!w && !!text,
  )
  const plans = useData<List<{ id: string; name: string; version: number }>>(
    '/experiments?limit=100&workspace_id=' + w,
    undefined,
    !!w && !!text,
  )
  const { icons, navigate, pages, projects } = shell
  const actions: Action[] = []
  const add = (label: string, hint: string, icon: LucideIcon, run: () => void) =>
    actions.push({ label, hint, icon, run })
  if (query.trim() === text && text) {
    papers.data?.items?.forEach((p) => add(p.title, 'Paper', BookOpen, () => open(p.id, p.workspace_id)))
    claims.data?.items?.forEach((c) =>
      add(c.claim_text, 'Claim · source', icons['Scientific Claims'], () =>
        open(c.paper_id, w!, c.source_references?.[0]?.page_number),
      ),
    )
    datasets.data?.items?.forEach((d) =>
      add(d.name, 'Dataset', icons['Dataset Library'], () =>
        navigate('Dataset Intelligence', { dataset: d.id }),
      ),
    )
    plans.data?.items
      ?.filter((p) => p.name.toLowerCase().includes(text.toLowerCase()))
      .slice(0, 5)
      .forEach((p) =>
        add(p.name, 'Plan · v' + p.version, icons['Experiment Studio'], () =>
          navigate('Experiment Studio', { plan: p.id }),
        ),
      )
    runs.data?.items?.forEach((r) =>
      add(r.name, 'Run · ' + r.status, icons.Experiments, () =>
        navigate('Experiment History', { run: r.id }),
      ),
    )
  }
  const match = (s: string) => s.toLowerCase().includes(query.trim().toLowerCase())
  if (match('New workspace create')) add('New workspace', 'Create', Plus, create)
  for (const [label, page] of [
    ['Upload papers', 'Paper Library'],
    ['Start autonomous research', 'Autonomous Research'],
    ['Create experiment', 'Experiment Studio'],
    ['Compare papers', 'Paper Comparison'],
  ] as const) {
    if (w && match(label)) add(label, 'Action', icons[page], () => navigate(page))
  }
  projects
    .filter((p) => match(p.name))
    .slice(0, 6)
    .forEach((p) =>
      add(p.name, 'Workspace', Layers3, () => {
        if (shell.onSwitch(p)) navigate('Workspace overview')
      }),
    )
  const recent = JSON.parse(sessionStorage.getItem('rai:recent') || '[]') as Page[]
  for (const p of [...new Set([...recent, ...pages])])
    if (pages.includes(p) && match(p))
      add(p, recent.includes(p) ? 'Recent' : 'Navigate', icons[p], () => navigate(p))
  const choose = (i: number) => {
    if (actions[i]) {
      close()
      actions[i].run()
    }
  }
  const queries = [papers, claims, datasets, runs, plans]
  const index = Math.min(active, Math.max(actions.length - 1, 0))
  useEffect(() => {
    document.getElementById('match-' + index)?.scrollIntoView({ block: 'nearest' })
  }, [index])
  return (
    <Modal name="Search & commands" close={close}>
      <div className="fieldGlyph">
        <Search />
        <input
          data-initial-focus=""
          maxLength={250}
          aria-label="Search the lab"
          role="combobox"
          aria-expanded
          aria-controls="matches"
          aria-activedescendant={actions.length ? 'match-' + index : undefined}
          placeholder="Find papers, claims, datasets, runs or pages"
          value={query}
          onChange={(e) => {
            set(e.target.value)
            pick(0)
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              if (actions.length) choose(index)
            }
            if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
              e.preventDefault()
              pick((index + (e.key === 'ArrowDown' ? 1 : -1) + actions.length) % Math.max(1, actions.length))
            }
          }}
        />
      </div>
      <p className="caption">
        {project?.name || 'All workspaces · select a workspace for claims, datasets and runs'}
      </p>
      <div role="listbox" aria-label="Search results" className="matches" id="matches">
        {actions.map(({ label, hint, icon: Icon }, i) => (
          <button
            key={i}
            id={'match-' + i}
            role="option"
            aria-selected={i === index}
            tabIndex={-1}
            onClick={() => choose(i)}
          >
            <Icon size={16} />
            <span>{label}</span>
            <small>{hint}</small>
          </button>
        ))}
      </div>
      {queries.some((x) => x.isFetching) || query.trim() !== text ? (
        <p>Searching…</p>
      ) : (
        !actions.length && <p>No matches. Try another term.</p>
      )}
      {queries.some((x) => x.isError) && <p role="alert">Some search sources are unavailable.</p>}
      <small>↑ ↓ Select &nbsp; · &nbsp; Enter to open &nbsp; · &nbsp; Esc to close</small>
    </Modal>
  )
}

export function Shell(props: Props) {
  const { project, busy } = useLab()
  const {
    icons,
    groups,
    page,
    pages,
    logout,
    toggle,
    theme,
    navigate,
    projects,
    onSwitch,
    quickCreate,
    titleRef,
  } = props
  const [rail, size] = usePreference('rail', 'wide' as string),
    compact = rail === 'narrow'
  const [panel, show] = useState<'' | 'account' | 'search' | 'new' | 'notifications'>('')
  const [mobile, expand] = useState(false)
  const [hidden, hide] = usePreference('sections', '' as string)
  const profile = useData<{ email: string }>('/auth/me')
  const stream = useData<Overview>('/overview' + (project ? '?workspace_id=' + project.id : ''), 10000)
  const data = stream.data,
    stats = data?.stats
  const email = profile.data?.email || 'Researcher'
  const blocks = pages
    .filter((p) => groups[p])
    .map((p, i, list) => ({
      title: groups[p]!,
      items: pages.slice(pages.indexOf(p), list[i + 1] ? pages.indexOf(list[i + 1]) : pages.length),
    }))
  const current = blocks.find((x) => x.items.includes(page))
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        if (!busy && !document.querySelector('dialog[open]')) show('search')
      }
      if (e.key === 'Escape') expand(false)
    }
    addEventListener('keydown', key)
    return () => removeEventListener('keydown', key)
  }, [busy])
  useEffect(() => {
    const prior = JSON.parse(sessionStorage.getItem('rai:recent') || '[]') as Page[]
    sessionStorage.setItem(
      'rai:recent',
      JSON.stringify([page, ...prior.filter((x) => x !== page)].slice(0, 5)),
    )
    expand(false)
    show('')
  }, [page, project?.id])
  const close = () => show('')
  return (
    <div className={'labFrame ' + (compact ? 'compact ' : '') + (mobile ? 'mobileMenu' : '')}>
      <a
        className="skipLink"
        href="#workspace"
        onClick={(e) => {
          e.preventDefault()
          titleRef.current?.focus()
        }}
      >
        Skip to workspace
      </a>
      <aside className="labRail">
        <div className="railHead">
          <Brand />
          <button
            className="railToggle"
            aria-label={compact ? 'Expand sidebar' : 'Collapse sidebar'}
            onClick={() => size(compact ? 'wide' : 'narrow')}
          >
            {compact ? <PanelLeftOpen /> : <PanelLeftClose />}
          </button>
        </div>
        <nav aria-label="Workspace">
          {blocks.map(({ title, items }) => {
            const collapsed = hidden.split('|').includes(title) && !compact
            return (
              <details key={title} open={!collapsed}>
                <summary
                  onClick={(e) => {
                    e.preventDefault()
                    const list = hidden.split('|').filter(Boolean)
                    hide((collapsed ? list.filter((k) => k !== title) : [...list, title]).join('|'))
                  }}
                >
                  {title}
                  <ChevronDown size={13} />
                </summary>
                {items.map((item) => {
                  const Icon = icons[item]
                  return (
                    <button
                      className="railLink"
                      key={item}
                      disabled={busy}
                      aria-label={compact ? item : undefined}
                      title={item === 'Evaluation' ? 'Academic evaluation' : item}
                      aria-current={item === page ? 'page' : undefined}
                      onClick={() => {
                        expand(false)
                        navigate(item)
                      }}
                    >
                      <Icon size={17} />
                      <span>{item}</span>
                      {item === 'Approval Center' && !!stats?.approvals && (
                        <b aria-hidden>{stats.approvals}</b>
                      )}
                    </button>
                  )
                })}
              </details>
            )
          })}
        </nav>
        <details className="quick" open={!projects.length && !compact}>
          <summary>
            Quick project
            <Plus size={14} />
          </summary>
          {quickCreate}
        </details>
        <div className="railFoot">
          <button className="profileKey" aria-label="Profile menu" onClick={() => show('account')}>
            <b>{email.slice(0, 2).toUpperCase()}</b>
            <span>
              {email.split('@')[0]}
              <small>Local account</small>
            </span>
          </button>
          <button aria-label="Sign out" title="Sign out" onClick={logout}>
            <LogOut size={17} />
          </button>
        </div>
      </aside>
      <div className="workArea">
        <header className="labBar">
          <button
            className="utility openNav"
            aria-expanded={mobile}
            aria-label="Toggle navigation"
            onClick={() => expand(!mobile)}
          >
            {mobile ? <X /> : <Menu />}
          </button>
          <div className="switcher">
            <Layers3 size={16} />
            <select
              aria-label="Active project"
              value={project?.id || ''}
              disabled={busy}
              onChange={(e) => onSwitch(projects.find((p) => p.id === +e.target.value) || null)}
            >
              <option value="">All workspaces</option>
              {projects.map((x) => (
                <option value={x.id} key={x.id}>
                  {x.name}
                </option>
              ))}
            </select>
            <ChevronDown size={14} />
          </div>
          <div className="crumbTrail">
            <ChevronRight size={13} />
            <span>{page === 'Evaluation' ? 'Academic evaluation' : page}</span>
          </div>
          <button
            disabled={busy}
            className="findLab"
            aria-label="Search the lab and commands"
            onClick={() => show('search')}
          >
            <Search size={16} />
            <span>Search research…</span>
            <kbd>
              <Command size={11} /> K
            </kbd>
          </button>
          <button
            title="View operations"
            aria-label="Service availability"
            className="serviceKey"
            onClick={() => navigate('Operations')}
          >
            <i data-ok={data?.services?.api === 'online' && !stream.error} />
            {stream.error ? 'Offline' : data?.services?.api === 'online' ? 'API online' : 'Checking'}
          </button>
          <button className="utility alerts" aria-label="Notifications" onClick={() => show('notifications')}>
            <Bell />
            {!!stats && (stats.approvals > 0 || stats.failed > 0) && <i />}
          </button>
          <ThemeButton theme={theme} toggle={toggle} />
          <button className="mobileAvatar" aria-label="Account" onClick={() => show('account')}>
            {email.slice(0, 2).toUpperCase()}
          </button>
        </header>
        <main className="workspace" id="workspace" aria-busy={busy} data-section={current?.title}>
          {props.children}
        </main>
      </div>
      {panel === 'search' && <Palette shell={props} close={close} create={() => show('new')} />}
      {panel === 'new' && (
        <Modal name="New workspace" close={close}>
          <WorkspaceForm close={close} />
        </Modal>
      )}
      {panel === 'account' && (
        <Modal name="Account" close={close}>
          <h3>{email}</h3>
          <p>Signed in to this lab</p>
          <div className="row">
            <button
              className="secondary"
              onClick={() => {
                close()
                navigate('Settings')
              }}
            >
              Preferences
            </button>
            <button onClick={logout}>Sign out</button>
          </div>
        </Modal>
      )}
      {panel === 'notifications' && (
        <Modal side name="Notifications" close={close}>
          {!stats ? (
            <p>{stream.error?.message || 'Checking workspace activity…'}</p>
          ) : (
            <>
              {(
                [
                  ['approvals', 'Pending decisions', 'Approval Center'],
                  ['failed', 'Unsuccessful runs', 'Experiment History'],
                  ['active', 'Active workflows', 'Agent Activity'],
                ] as const
              ).map(([k, l, p]) => (
                <button
                  key={k}
                  className="activityLink"
                  onClick={() => {
                    close()
                    navigate(project ? p : 'Research Workspaces')
                  }}
                >
                  <Activity size={16} />
                  {l}
                  <b>{stats[k]}</b>
                  <ArrowUpRight size={15} />
                </button>
              ))}
              {!stats.approvals && !stats.failed && (
                <p>
                  <Check size={15} /> No pending decisions or failed runs.
                </p>
              )}
              <h3>Latest agent events</h3>
              {data.events?.map((e, i) => (
                <p className="eventLine" key={i}>
                  {e.summary}
                  <small>
                    {e.agent} · {new Date(e.at).toLocaleString()}
                  </small>
                </p>
              ))}
              {!data.events?.length && <p className="muted">No agent events recorded.</p>}
            </>
          )}
        </Modal>
      )}
    </div>
  )
}
