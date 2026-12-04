# Move from the Brave Search API to SpecStream in one line

Keep your Brave Search API code. Change the host from `https://api.search.brave.com` to `https://api.specstream.ai` and put a [SpecStream](https://specstream.ai/migrate/brave?src=gh-brave-migration) key where your Brave key was. The path, the parameters, the `X-Subscription-Token` header and the reply stay Brave's own.

```diff
- https://api.search.brave.com/res/v1/web/search
+ https://api.specstream.ai/res/v1/web/search
```

SpecStream is the live web data engine: first on WideSearch and 99 on SimpleQA Verified ([benchmarks](https://specstream.ai/benchmarks)). Every Brave call runs on its fast tier, at a 937 ms median over 6,548 live calls in the 7 days to December 1, 2026, for $1 per 1,000 calls.

## cURL

```bash
curl -G https://api.specstream.ai/res/v1/web/search \
  -H "X-Subscription-Token: $SPECSTREAM_API_KEY" \
  -d count=10 --data-urlencode "q=quietest dishwasher 2026"
```

## Python

```python
import os, requests

r = requests.get(
    "https://api.specstream.ai/res/v1/web/search",          # was https://api.search.brave.com/res/v1/web/search
    headers={"X-Subscription-Token": os.environ["SPECSTREAM_API_KEY"]},
    params={"q": "quietest dishwasher 2026", "count": 10},
)
for result in r.json()["web"]["results"]:
    print(result["title"], result["url"], result.get("description", ""))
```

[`python/brave_search.py`](python/brave_search.py) is the same call with the standard library only, Brave's errors and a command line:

```bash
cp .env.example .env            # then put your key in it, or export it
export SPECSTREAM_API_KEY=your_key
python python/brave_search.py "quietest dishwasher 2026"
```

## Node

```js
const res = await fetch(
  'https://api.specstream.ai/res/v1/web/search?' + new URLSearchParams({ q: 'quietest dishwasher 2026', count: '10' }),
  { headers: { 'X-Subscription-Token': process.env.SPECSTREAM_API_KEY } },   // host was api.search.brave.com
)
const { web } = await res.json()
for (const r of web.results) console.log(r.title, r.url)
```

[`node/braveSearch.mjs`](node/braveSearch.mjs) is the same with Brave's errors, for Node 18 and later, with no dependencies.

## What carries over

| Brave | On SpecStream |
|---|---|
| `GET /res/v1/web/search`, and `POST` with a JSON body | the same |
| `q`, `count` (1 to 20), `offset` (0 to 9), `freshness` (`pd`, `pw`, `pm`, `py` or `YYYY-MM-DDtoYYYY-MM-DD`), `country`, `search_lang`, `safesearch` | the same |
| `web.results[]` with `title`, `url`, `description`, `meta_url`, `profile`, `page_age` | the same |
| Errors as `{"type": "ErrorResponse", "error": {...}}` | the same shape, so your error handling stays |
| Images at `/res/v1/images/search` | the same |

Each reply also carries a `specstream` object: the direct answer with the page it was read from when the pages give one, the `request_id` and the `price_usd` of the call. Clients that read `web.results`, such as LangChain's `BraveSearchWrapper` and Open WebUI, read these replies as they are.

## Prices

| | Price |
|---|---|
| A Brave call with up to 10 results (a call that names no `count` gets 10) | $0.001, which is $1 per 1,000 |
| Each started block of 10 more results | $0.0012 more: `count=20` is $0.0022 |
| Free credit on sign up | $2, which is 2,000 fast searches, no card |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

The default search tier is $5 per 1,000 on [`/v1/web-search`](https://specstream.ai/search-api), and the Extract API reads any page as Markdown for $0.80 per 1,000 pages.

## Check it without a key

```bash
python check_live.py
```

```
no key       401 MISSING_API_KEY: Missing API key. Send your SpecStream API key in an X-Subscription-Token header. Get a key
made up key  401 INVALID_TOKEN: SpecStream didn't accept this API key or token. Create a key under Agents & API, or connec
The route answers in Brave's own error shape. Set SPECSTREAM_API_KEY to search.
```

A call with no key or a made up key is refused before any search runs, so the check spends nothing.

## Test

```bash
python -m unittest discover -s tests -v
node --test node/test.mjs
```

The tests run against a local stand-in for the route, with missing, null and empty fields, so they need no key and spend nothing.

## Links

* Brave Search API migration guide: [specstream.ai/migrate/brave](https://specstream.ai/migrate/brave)
* SpecStream vs Brave: [specstream.ai/vs/brave-search-api](https://specstream.ai/vs/brave-search-api)
* All 70 drop-in APIs on 78 routes: [specstream.ai/docs/integrations/drop-in-search](https://specstream.ai/docs/integrations/drop-in-search)
* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)
* Get a key: [specstream.ai/workspace](https://specstream.ai/workspace)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
