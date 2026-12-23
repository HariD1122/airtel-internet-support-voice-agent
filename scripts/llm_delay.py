"""Seconds from each caller line to the model's first reply, for recent sessions: python scripts/llm_delay.py 6 [skip]"""
import statistics as st, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from bolna import api
from report import sessions
n = int(sys.argv[1]); skip = int(sys.argv[2]) if len(sys.argv) > 2 else 0
def one(e):
    r = api("GET", f"/executions/{e['id']}/log"); out = []; t = None
    for x in r.get("data", r):
        if x["component"] == "llm" and x.get("created_at"):
            now = datetime.fromisoformat(x["created_at"])
            if x["type"] == "request": t = now
            elif t: out.append((now - t).total_seconds()); t = None
    return out
v = [x for o in ThreadPoolExecutor(6).map(one, sessions(n + skip)[skip:]) for x in o]
print(f"{len(v)} model replies, median {st.median(v):.2f}s, worst {max(v):.2f}s")
