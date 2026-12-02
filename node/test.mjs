// node --test node/test.mjs  (Node 18+). A local stand-in for the route, so it runs offline and spends nothing.
import { test, before, after } from 'node:test'
import assert from 'node:assert/strict'
import http from 'node:http'

const seen = []
const REPLY = {
  type: 'search',
  web: { type: 'search', results: [
    { title: 'Quietest dishwashers of 2026', url: 'https://reviews.example/dishwashers', description: 'Tested at 38 dBA.', page_age: '2026-11-20' },
    { title: 'Bosch 800 Series', url: 'https://maker.example/800' },
    { title: null, url: 'https://forum.example/t/1', description: '' },
  ] },
}
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x')
  seen.push({ path: url.pathname, query: Object.fromEntries(url.searchParams), key: req.headers['x-subscription-token'] })
  res.setHeader('Content-Type', 'application/json')
  if (!req.headers['x-subscription-token']) {
    res.statusCode = 401
    return res.end(JSON.stringify({ type: 'ErrorResponse', error: { status: 401, code: 'MISSING_API_KEY', detail: 'Missing API key.' } }))
  }
  res.end(JSON.stringify(REPLY))
})
let mod
before(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r))
  process.env.BRAVE_BASE_URL = `http://127.0.0.1:${server.address().port}`
  mod = await import('./braveSearch.mjs')
})
after(() => server.close())

test('same path, parameters and header as Brave', async () => {
  await mod.webSearch('quiet dishwasher', { count: 20, offset: 1, freshness: 'pw', key: 'test-key' })
  assert.deepEqual(seen.at(-1), { path: '/res/v1/web/search', query: { q: 'quiet dishwasher', count: '20', offset: '1', freshness: 'pw' }, key: 'test-key' })
})

test('missing and null fields read as empty', async () => {
  const found = mod.results(await mod.webSearch('quiet dishwasher', { key: 'k' }))
  assert.equal(found.length, 3)
  assert.equal(found[1].description, '')
  assert.equal(found[2].title, '')
  assert.deepEqual(mod.results({}), [])
})

test('a missing key is a Brave shaped error', async () => {
  await assert.rejects(mod.webSearch('q', { key: '' }), (e) => e.status === 401 && e.code === 'MISSING_API_KEY')
})
