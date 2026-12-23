"""Tiny Bolna API client. The key comes from .env and is never printed."""
import json, urllib.error, urllib.parse, urllib.request
from env import env

def api(method, path, body=None, **query):
    url = "https://api.bolna.ai" + path + ("?" + urllib.parse.urlencode(query) if query else "")
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, method=method, headers={
        "Authorization": "Bearer " + env("BOLNA_API_KEY"), "Content-Type": "application/json", "User-Agent": "airtel-voice-agent"})
    try:
        raw = urllib.request.urlopen(req, timeout=40).read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Bolna {method} {path} -> {e.code}: {e.read().decode(errors='replace')[:600]}")
    return json.loads(raw) if raw else {}
