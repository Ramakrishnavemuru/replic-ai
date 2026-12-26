import { createContext, useContext, useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import type { createApi } from '../api'

export type Project = { id: number; name: string }
export type Paper = {
  id: number
  workspace_id: number
  title: string
  authors: string[]
  filename: string
  abstract: string
  tags: string[]
  year: number | null
  venue: string
  language: string
  doi: string | null
  source_url: string | null
  size: number
  pages: number
  status: string
  error: string | null
  created_at: string
  edited_fields: string[]
  fixture: boolean
  duration_ms: number | null
}
export type List<T> = { total: number; items: T[] }
export type Capabilities = {
  llm: {
    provider: string
    configured: boolean
    reachable: boolean | null
    model: string
    reason: string | null
  }
  provider: string
  ocr: boolean
  max_upload_mb: number
  max_pdf_pages: number
  workers: number
  ocr_workers: number
  max_batch: number
  timeout: number
}
export type Route =
  | 'Research Workspaces'
  | 'Paper Library'
  | 'Paper Analysis'
  | 'Scientific Claims'
  | 'Settings'
  | 'Dashboard'
  | 'Evaluation'
  | 'Operations'
  | 'Workspace overview'
  | 'Research Reports'
  | 'Research Discovery'
  | 'Paper Comparison'
  | 'Research Gaps'
  | 'Research Assistant'
  | 'Knowledge Graph'
  | 'Dataset Library'
  | 'Dataset Intelligence'
  | 'Experiment Studio'
  | 'Experiment History'
  | 'Verification Reports'
  | 'Autonomous Research'
  | 'Agent Activity'
  | 'Approval Center'
  | 'Code Repair Lab'
  | 'Optimization Lab'
  | 'Hypothesis Lab'
  | 'Research Memory'
  | 'Autonomous Reports'
export type Intent = {
  papers?: number[]
  question?: string
  claim?: string
  dataset?: string
  run?: string
  plan?: string
  workflow?: string
  gap?: string
  focus?: string
}
export type LabState = {
  api: ReturnType<typeof createApi>
  project: Project | null
  message?: string
  busy: boolean
  token: string
  perform: (work: () => Promise<void>, notice?: string) => Promise<void>
  choose: (p: Project | null) => void
  open: (id: number, workspace: number, page?: number) => void
  intent?: Intent
  go: (name: Route, intent?: Intent) => void
}
export const Lab = createContext<LabState>(null!)
export const useLab = () => useContext(Lab)
export const pretty = (s: string) => s.replaceAll('_', ' ')
export const tags = (s: string) =>
  Array.from(
    new Set(
      s
        .split(',')
        .map((v) => v.trim())
        .filter(Boolean),
    ),
  )
export const write = (method: string, body?: unknown) => ({ method, body: JSON.stringify(body) })
export const active = (s: string) => !['legacy', 'completed', 'failed', 'partially_completed'].includes(s)
export function useData<T>(path: string, interval?: number, enabled = true) {
  const { api } = useLab()
  return useQuery<T>({
    queryKey: ['lab', path],
    queryFn: ({ signal }) => api('/v1' + path, { signal }),
    enabled,
    refetchInterval: interval ?? false,
    staleTime: 1200,
    retry: (count, error) =>
      count < 1 && (error instanceof TypeError || /Network request failed/.test(error.message)),
  })
}
export function Loading({ query }: { query: { error: Error | null; isPending: boolean } }) {
  if (query.error)
    return (
      <p role="alert" className="error">
        {query.error.message}
      </p>
    )
  if (query.isPending)
    return (
      <div className="skeleton" aria-label="Loading" aria-busy="true">
        <i />
        <i />
        <i />
      </div>
    )
  return null
}
export function Pager({
  total,
  offset,
  set,
  size = 12,
}: {
  total: number
  offset: number
  set: (n: number) => void
  size?: number
}) {
  if (total <= size && !offset) return null
  return (
    <div className="row pager">
      <button className="secondary" disabled={!offset} onClick={() => set(offset - size)}>
        Previous
      </button>
      <small>
        {offset + 1}–{Math.min(total, offset + size)} of {total}
      </small>
      <button className="secondary" disabled={offset + size >= total} onClick={() => set(offset + size)}>
        Next
      </button>
    </div>
  )
}
export function Status({ status }: { status: string }) {
  return <span className={'phaseBadge ' + status}>{pretty(status)}</span>
}

export function useDebounced(value: string, delay = 220) {
  const [stable, set] = useState(value)
  useEffect(() => {
    const timer = setTimeout(() => set(value), delay)
    return () => clearTimeout(timer)
  }, [value, delay])
  return stable
}
export function usePreference<T extends string>(key: string, initial: T) {
  const [value, set] = useState<T>(() => {
    try {
      return (window.localStorage.getItem('rai:' + key) as T) || initial
    } catch {
      return initial
    }
  })
  return [
    value,
    (v: T) => {
      set(v)
      try {
        window.localStorage.setItem('rai:' + key, v)
      } catch {
        /* Preference remains available in memory. */
      }
    },
  ] as const
}
