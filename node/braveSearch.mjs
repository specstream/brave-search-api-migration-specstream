// Brave Search API calls, answered by SpecStream. Node 18+, no dependencies.
// The one line that moves: BASE. Brave's path, parameters, header and reply stay as they are.
//
//   SPECSTREAM_API_KEY=your_key node node/braveSearch.mjs "who makes the quietest dishwasher"

export const BASE = process.env.BRAVE_BASE_URL ?? 'https://api.specstream.ai' // was https://api.search.brave.com

export class BraveError extends Error {
  constructor(status, code, detail) {
    super(`HTTP ${status} ${code}: ${detail}`)
    Object.assign(this, { status, code, detail })
  }
}

export async function webSearch(q, { count = 10, offset = 0, freshness = '', key = process.env.SPECSTREAM_API_KEY ?? '', ...more } = {}) {
  const params = new URLSearchParams()
  for (const [k, v] of Object.entries({ q, count, offset, freshness, ...more })) {
    if (v !== undefined && v !== null && v !== '') params.set(k, String(v))
  }
  const res = await fetch(`${BASE}/res/v1/web/search?${params}`, {
    headers: { Accept: 'application/json', 'X-Subscription-Token': key },
  })
  const body = await res.json().catch(() => ({}))
  if (!res.ok) {
    const err = body?.error ?? {}
    throw new BraveError(res.status, err.code ?? '', err.detail ?? res.statusText)
  }
  return body
}

export function results(reply) {
  return (reply?.web?.results ?? []).map((r) => ({
    title: r.title ?? '',
    url: r.url ?? '',
    description: r.description ?? '',
    age: r.page_age ?? r.age ?? '',
  }))
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const q = process.argv.slice(2).join(' ')
  if (!q) {
    console.log('node node/braveSearch.mjs "your question"')
    process.exit(2)
  }
  try {
    const reply = await webSearch(q)
    results(reply).forEach((r, i) => console.log(`${String(i + 1).padStart(2)}. ${r.title}\n    ${r.url}\n    ${r.description.slice(0, 200)}`))
    const answer = reply.specstream?.answer
    if (answer?.value) console.log(`\nAnswer: ${answer.value}  (${answer.page ?? ''})`)
  } catch (error) {
    console.error(error.message)
    process.exit(1)
  }
}
