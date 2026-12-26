import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { QueryClientProvider, QueryClient } from '@tanstack/react-query'
import { Lab, type LabState } from '../src/lab/context'
import { Workspaces, Overview } from '../src/lab/Home'
import { Library, sendFiles } from '../src/lab/Library'
import { Analysis } from '../src/lab/Analysis'
import Portfolio from '../src/lab/Portfolio'
import Autonomous from '../src/lab/Autonomous'
import { Claims } from '../src/lab/Claims'
import { createApi } from '../src/api'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})
function mount(view: React.ReactNode, responses: Record<string, unknown>) {
  const api = vi.fn(async (path: string) => {
    const res = responses[path.split('?')[0]]
    if (res instanceof Error) throw res
    return res ?? {}
  })
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const lab: LabState = {
    api,
    token: 'cookie',
    busy: false,
    project: { id: 4, name: 'Example workspace' },
    choose: vi.fn(),
    go: vi.fn(),
    open: vi.fn(),
    perform: async (f) => {
      await f()
    },
  }
  render(
    <QueryClientProvider client={client}>
      <Lab.Provider value={lab}>{view}</Lab.Provider>
    </QueryClientProvider>,
  )
  return { api, lab, client }
}
it('sends no browser token and translates API errors', async () => {
  const fetch = vi.fn(async (url: string, opts: RequestInit) => {
    expect(url).toContain('me')
    expect(opts.headers).toBeTruthy()
    return new Response(JSON.stringify({ detail: 'Please sign in' }), { status: 401 })
  })
  vi.stubGlobal('fetch', fetch)
  const signout = vi.fn()
  await expect(createApi('cookie', signout)('/v1/auth/me')).rejects.toThrow('Please sign in')
  expect(new Headers(fetch.mock.calls[0][1].headers).has('authorization')).toBe(false)
  expect(signout).toHaveBeenCalled()
})
it('submits workspace details and chooses the created project', async () => {
  const { api, lab } = mount(<Workspaces />, { '/v1/workspaces': { total: 0, items: [] } })
  fireEvent.click(screen.getByText('New workspace'))
  fireEvent.change(screen.getByLabelText('Workspace name'), { target: { value: 'Simulation' } })
  fireEvent.change(screen.getByLabelText(/Tags/), { target: { value: 'models, models, papers' } })
  fireEvent.click(screen.getByText('Create workspace'))
  await waitFor(() => expect(lab.choose).toHaveBeenCalled())
  expect(api).toHaveBeenCalledWith(
    '/v1/workspaces',
    expect.objectContaining({ method: 'POST', body: expect.stringContaining('"tags":["models","papers"]') }),
  )
})
it('reports multi-PDF upload progress and preserves individual errors', async () => {
  const progress = vi.fn()
  const file = new File(['%PDF-'], 'test.pdf')
  class Xhr {
    upload = { onprogress: vi.fn() }
    open = vi.fn()
    status = 202
    response = { items: [{ id: 1 }], errors: [{ filename: 'test.pdf', detail: 'Duplicate' }] }
    onload = () => {}
    send(data: FormData) {
      expect(data.getAll('files')).toHaveLength(2)
      this.upload.onprogress({ lengthComputable: true, total: 50, loaded: 20 })
      this.onload()
    }
  }
  vi.stubGlobal('XMLHttpRequest', Xhr)
  expect((await sendFiles('/upload', [file, file], 'cookie', progress)).errors[0].detail).toBe('Duplicate')
  expect(progress).toHaveBeenCalledWith(40)
})
it('renders processing transitions and opens the paper', async () => {
  const paper = {
    id: 2,
    workspace_id: 4,
    title: 'Methods study',
    authors: [],
    tags: [],
    pages: 3,
    status: 'queued',
  }
  const entries = {
    '/v1/workspaces/4/papers': { total: 1, items: [paper] },
    '/v1/system/capabilities': { max_upload_mb: 50, max_batch: 5, max_pdf_pages: 200 },
  }
  const { lab, client } = mount(<Library />, entries)
  expect(await screen.findByText('Methods study')).toBeTruthy()
  expect((screen.getByLabelText('Choose PDF files') as HTMLInputElement).multiple).toBe(true)
  entries['/v1/workspaces/4/papers'] = { total: 1, items: [{ ...paper, status: 'completed' }] }
  await client.invalidateQueries()
  await waitFor(() => expect(document.querySelector('.paperRow .completed')).toBeTruthy())
  fireEvent.click(screen.getByText('Preview'))
  expect(lab.open).toHaveBeenCalledWith(2, 4)
})
it('displays page content and navigates from a summary citation', async () => {
  mount(<Analysis id={3} />, {
    '/v1/papers/3': {
      title: 'Example',
      authors: [],
      tags: [],
      edited_fields: [],
      pages: 2,
      status: 'completed',
    },
    '/v1/papers/3/status': { status: 'completed' },
    '/v1/papers/3/analysis': {
      status: 'completed',
      facts: [
        {
          field: 'summary',
          basis: 'inferred',
          value: 'Example finding',
          reference: { page_number: 2, evidence_text: 'Supporting passage' },
        },
      ],
      missing_fields: [],
    },
    '/v1/papers/3/pages': { total: 1, items: [{ page_number: 2, elements: [], text: 'Page text content' }] },
  })
  expect(await screen.findByText('Example finding')).toBeTruthy()
  fireEvent.click(screen.getByText('Page 2'))
  expect(screen.getByAltText('Original PDF page 2').getAttribute('src')).toBe('/api/v1/papers/3/preview/2')
  fireEvent.click(screen.getByText('Page text'))
  expect(await screen.findByText('p. 2')).toBeTruthy()
  expect(await screen.findByText('Page text content')).toBeTruthy()
})
it('rejects an extraction without changing verification', async () => {
  const { api } = mount(<Claims />, {
    '/v1/claims': {
      total: 1,
      items: [
        {
          claim_id: 'id',
          claim_type: 'performance',
          claim_text: 'Synthetic result',
          review_status: 'pending',
          testable: true,
          experimental_settings: {},
          source_references: [],
          missing_information: [],
        },
      ],
    },
  })
  fireEvent.click(await screen.findByText('Reject'))
  expect(api).toHaveBeenCalledWith('/v1/claims/id/review', {
    method: 'POST',
    body: '{"review_status":"rejected"}',
  })
  expect(screen.getByText(/Not verified/)).toBeTruthy()
})
it('shows service failures instead of made-up statistics', async () => {
  mount(<Overview />, { '/v1/dashboard': new Error('Database unavailable') })
  expect((await screen.findByRole('alert')).textContent).toContain('Database unavailable')
})
import { Assistant, Source, PaperResearch } from '../src/lab/Research'
import { Comparisons, Gaps } from '../src/lab/Studies'
import { Discovery } from '../src/lab/Discovery'

it('selects a retrieval mode and posts a scoped research question', async () => {
  const { api } = mount(<Assistant />, {
    '/v1/research/conversations': { id: 10, items: [] },
    '/v1/workspaces/4/papers': { items: [{ id: 3, title: 'Synthetic' }], total: 1 },
  })
  fireEvent.click(await screen.findByLabelText('Synthetic'))
  fireEvent.change(screen.getByLabelText('Search strategy'), { target: { value: 'hybrid' } })
  fireEvent.change(screen.getByLabelText('Research question'), { target: { value: 'Reported accuracy?' } })
  fireEvent.click(screen.getByText('Ask collection'))
  await waitFor(() =>
    expect(api).toHaveBeenCalledWith(
      '/v1/research/conversations/10/messages?stream=true',
      expect.objectContaining({ body: expect.stringContaining('"mode":"hybrid","paper_ids":[3]') }),
      expect.any(Function),
    ),
  )
})
it('opens the cited page and preserves the reference to the parent workspace', () => {
  const { lab } = mount(
    <Source
      item={{
        chunk_id: 'test',
        paper_title: 'Trial',
        paper_id: 3,
        page_number: 5,
        content_type: 'table',
        section: 'Results',
        evidence_text: 'Test passage',
        columns: ['Metric'],
        row: ['Synthetic'],
      }}
    />,
    {},
  )
  fireEvent.click(screen.getByText('Trial · p. 5'))
  expect(screen.getByAltText('Cited PDF page 5').getAttribute('src')).toBe('/api/v1/papers/3/preview/5')
  expect(screen.getByRole('cell').textContent).toBe('Synthetic')
  fireEvent.click(screen.getByText('Open in Paper Analysis'))
  expect(lab.open).toHaveBeenCalledWith(3, 4, 5)
})
it('requires two papers to build a matrix', async () => {
  mount(<Comparisons />, {
    '/v1/comparisons': { items: [] },
    '/v1/workspaces/4/papers': {
      items: [
        { id: 1, title: 'First' },
        { id: 2, title: 'Second' },
      ],
      total: 2,
    },
  })
  const button = screen.getByText('Generate comparison') as HTMLButtonElement
  fireEvent.click(await screen.findByLabelText('First'))
  expect(button.disabled).toBe(true)
  fireEvent.click(screen.getByLabelText('Second'))
  expect(button.disabled).toBe(false)
})
it('filters gap candidates and shows empty results', async () => {
  const { api } = mount(<Gaps />, {
    '/v1/workspaces/4/papers': { items: [] },
    '/v1/research-gaps': { items: [], total: 0 },
  })
  fireEvent.change(screen.getByLabelText('Gap category'), { target: { value: 'evaluation' } })
  await waitFor(() =>
    expect(api).toHaveBeenCalledWith(expect.stringContaining('category=evaluation'), expect.anything()),
  )
  expect(screen.getByText(/adjust the filters/)).toBeTruthy()
})
it('shows operational indexing warnings and refreshes the job', async () => {
  const { api } = mount(<PaperResearch id={2} />, {
    '/v1/papers/2/index-status': { status: 'failed', count: 0, details: { warnings: ['Check OCR'] } },
    '/v1/comparisons': { items: [] },
  })
  expect(await screen.findByText(/Check OCR/)).toBeTruthy()
  fireEvent.click(screen.getByText('Reindex'))
  expect(api).toHaveBeenCalledWith('/v1/papers/2/reindex', expect.objectContaining({ method: 'POST' }))
})
it('distinguishes scholarly provider errors from missing metadata', async () => {
  const responses = {
    '/v1/discovery/search': { items: [], warnings: ['Crossref unavailable'] },
    '/v1/workspaces/4/papers': { items: [] },
    '/v1/discovery/saved': { items: [] },
  }
  mount(<Discovery />, responses)
  fireEvent.change(screen.getByLabelText('Research search'), { target: { value: 'Synthetic' } })
  fireEvent.click(screen.getByText('Search research'))
  expect(await screen.findByText('Crossref unavailable')).toBeTruthy()
})

import Laboratory from '../src/lab/Laboratory'
import { Plot } from '../src/lab/Experiments'
it('shows a dataset empty state and disables execution without evidence', async () => {
  const { api } = mount(<Laboratory page="Experiment Studio" />, {
    '/v1/experiments/registry': { models: { classification: {} }, resources: { image_id: '' } },
    '/v1/experiments': { items: [], total: 0 },
    '/v1/workspaces/4/papers': { items: [], total: 0 },
    '/v1/datasets': { items: [], total: 0 },
  })
  expect(await screen.findByText(/Register a dataset in Dataset Library/)).toBeTruthy()
  expect((screen.getByText('Generate plan') as HTMLButtonElement).disabled).toBe(true)
  expect(api.mock.calls.every(([url]) => !url.endsWith('/approve'))).toBe(true)
})
it('surfaces a dataset permission error', async () => {
  mount(<Laboratory page="Dataset Intelligence" />, { '/v1/datasets': new Error('Dataset unavailable') })
  expect(await screen.findByRole('alert')).toHaveProperty('textContent', 'Dataset unavailable')
})
it('shows a measured curve and its data range', () => {
  render(
    <Plot
      title="Validation loss"
      points={[
        [1, 0.8],
        [2, 0.4],
      ]}
    />,
  )
  expect(screen.getByRole('img', { name: 'Validation loss' })).toBeTruthy()
  expect(screen.getByText('x 1 to 2 · y 0.4 to 0.8')).toBeTruthy()
})
it('keeps an empty verification history separate from model review', async () => {
  mount(<Laboratory page="Verification Reports" />, {
    '/v1/datasets': { items: [] },
    '/v1/verifications': { items: [], total: 0 },
  })
  expect(await screen.findByText(/Verify a completed run/)).toBeTruthy()
  expect(screen.queryByText('reproduced')).toBeNull()
})

it('shows scoped empty workflow and repair states', async () => {
  mount(<Autonomous page="Code Repair Lab" />, {
    '/v1/workflows': { items: [] },
    '/v1/runs': { items: [] },
    '/v1/repairs': { items: [], total: 0 },
  })
  expect(await screen.findByText('No repair attempts in this workflow.')).toBeTruthy()
  expect(screen.getByText('No eligible failures recorded.')).toBeTruthy()
})
it('reports workflow API failures without inventing stages', async () => {
  mount(<Autonomous page="Agent Activity" />, { '/v1/workflows': new Error('Workflow service offline') })
  expect(await screen.findByText('Workflow service offline')).toBeTruthy()
  expect(screen.queryByText('Supervisor plan')).toBeNull()
})
it('distinguishes pending feedback from an approved operation', async () => {
  mount(<Autonomous page="Approval Center" />, {
    '/v1/workflows': {
      items: [
        {
          id: 'w',
          objective: 'Testing',
          status: 'awaiting_approval',
          stage: 'submission',
          state: { gate_id: 'g' },
        },
      ],
    },
    '/v1/approvals': { items: [{ id: 'g', kind: 'modified_code', agent: 'coding' }] },
    '/v1/approvals/g': new Error('Review unavailable'),
  })
  expect(await screen.findByText('Pending review')).toBeTruthy()
  expect(screen.queryByRole('button', { name: 'Approve frozen request' })).toBeNull()
})
it('distinguishes an empty benchmark from a measured zero', async () => {
  mount(<Portfolio mode="evaluation" />, { '/v1/evaluations/retrieval': { methods: {} } })
  expect(await screen.findByText('Not evaluated.')).toBeTruthy()
  expect(screen.queryByRole('figure')).toBeNull()
})
