export function createApi(token: string, onExpired?: () => void) {
  return async (
    path: string,
    options: RequestInit = {},
    onEvent?: (event: string, data: unknown) => void,
  ) => {
    const headers = new Headers(options.headers)
    if (token && token !== 'cookie') headers.set('Authorization', `Bearer ${token}`)
    if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')
    const signal = options.signal ?? AbortSignal.timeout(180_000)
    let response: Response
    try {
      response = await fetch(`/api${path}`, { ...options, headers, signal })
    } catch (error) {
      if (error instanceof DOMException && error.name === 'TimeoutError')
        throw new Error('The request timed out. Refresh saved history before retrying a write action.', {
          cause: error,
        })
      throw error
    }
    if (!response.ok) {
      if (response.status === 401 && token) onExpired?.()
      const body = await response.json().catch(() => null)
      const detail = body?.detail
      throw new Error(
        typeof detail === 'string'
          ? detail
          : Array.isArray(detail)
            ? detail.map((item: { msg: string }) => item.msg).join('; ')
            : `Request failed (${response.status}). Check the backend service.`,
      )
    }
    if (onEvent && response.body && response.headers.get('content-type')?.includes('application/x-ndjson')) {
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
      let pending = '',
        saved = false
      while (true) {
        const next = await reader.read()
        if (next.done) break
        pending += next.value
        const lines = pending.split('\n')
        pending = lines.pop() || ''
        for (const line of lines) {
          const { event, data } = JSON.parse(line)
          if (event === 'error') throw new Error(String(data))
          if (event === 'saved') saved = true
          onEvent(event, data)
        }
      }
      if (!saved) throw new Error('The answer stream closed. Check saved history before retrying.')
      return null
    }
    return response.status === 204 ? null : response.json()
  }
}

export function validatePdf(file: File) {
  if (!file.name.toLowerCase().endsWith('.pdf') || file.size > 20_000_000 || file.size === 0) {
    throw new Error('Choose a nonempty PDF of 20 MB or less. Use Paper Library for OCR.')
  }
}
