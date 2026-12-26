import { test, expect } from '@playwright/test'
import { createApi, validatePdf } from '../src/api'
test('API errors, authentication, request headers, and no-content responses', async () => {
  const original = globalThis.fetch
  try {
    let headers = new Headers()
    globalThis.fetch = async (_url, options) => { headers = new Headers(options?.headers); return new Response(JSON.stringify({ detail: [{ msg: 'Invalid email' }] }), { status: 422 }) }
    await expect(createApi('secret')('/projects', { method: 'POST', body: '{}' })).rejects.toThrow('Invalid email')
    expect(headers.get('Authorization')).toBe('Bearer secret')
    expect(headers.get('Content-Type')).toBe('application/json')
    let expired = false
    globalThis.fetch = async () => new Response('{}', { status: 401 })
    await expect(createApi('secret', () => { expired = true })('/projects')).rejects.toThrow('401')
    expect(expired).toBe(true)
    globalThis.fetch = async () => new Response(null, { status: 204 })
    expect(await createApi('secret')('/projects/1', { method: 'DELETE' })).toBeNull()
  } finally { globalThis.fetch = original }
})
test('PDF selection rejects wrong types, empty files, and oversized uploads', () => {
  expect(() => validatePdf(new File(['a'], 'paper.txt'))).toThrow('PDF')
  expect(() => validatePdf(new File([], 'empty.pdf'))).toThrow('nonempty')
  expect(() => validatePdf({ name: 'large.pdf', size: 20_000_001 } as File)).toThrow('20 MB')
  expect(() => validatePdf(new File(['%PDF-'], 'paper.PDF'))).not.toThrow()
})
