"""Check the live route without a key. Spends nothing: a call with no key, or a made up key, is refused before any search.

    python check_live.py
"""
import json
import urllib.error
import urllib.request

URL = "https://api.specstream.ai/res/v1/web/search?q=quietest+dishwasher"


def call(key):
    headers = {"Accept": "application/json", "User-Agent": "brave-migration-check/1.0"}
    if key is not None:
        headers["X-Subscription-Token"] = key
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, headers=headers), timeout=60) as reply:
            return reply.status, json.load(reply)
    except urllib.error.HTTPError as error:
        with error:
            return error.code, json.load(error)


for label, key in (("no key", None), ("made up key", "made-up-key")):
    status, body = call(key)
    error = body.get("error") or {}
    assert status == 401 and body.get("type") == "ErrorResponse" and error.get("status") == 401, (status, body)
    print(f"{label:12} 401 {error.get('code')}: {error.get('detail', '')[:90]}")
print("The route answers in Brave's own error shape. Set SPECSTREAM_API_KEY to search.")
