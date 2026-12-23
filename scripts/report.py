"""Print test sessions from Bolna: transcript, tool calls, latency and cost.

    python scripts/report.py            last 5 sessions
    python scripts/report.py 20 --brief one line each
    python scripts/report.py 5 --latency  add raw latency data
"""
import json, sys
from bolna import api
from env import env

def sessions(n, agent="BOLNA_AGENT_ID"):
    out, page = [], 1
    while len(out) < n:
        r = api("GET", f"/v2/agent/{env(agent)}/executions", page_number=page, page_size=min(50, n))
        d = r.get("data", r) if isinstance(r, dict) else r
        out += d; page += 1
        if len(d) < min(50, n): break
    return out[:n]

def obj(v):
    return json.loads(v) if isinstance(v, str) and v[:1] in "[{" else (v or {})

def tools(e):
    """Tool calls live in the per-session log, not in the session list. Private values are masked."""
    r = api("GET", f"/executions/{e['id']}/log"); res = []
    for x in r.get("data", r):
        if x.get("component") == "function_call":
            arrow = "->" if x["type"] == "request" else "<-"
            line = f"{arrow} {x.get('tool_name', '').replace('custom_task_', '')} {x.get('data')}"
            res.append(line.replace(env("SANDBOX_TOKEN"), "<key>").replace(env("TRANSFER_NUMBER"), "<transfer number>"))
    return res

if __name__ == "__main__":
    n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 5)
    ag = "BOLNA_FAILURE_AGENT_ID" if "--failure" in sys.argv else "BOLNA_AGENT_ID"
    sys.stdout.reconfigure(encoding="utf-8")
    from concurrent.futures import ThreadPoolExecutor
    found = sessions(n, ag)
    calls = [] if "--brief" in sys.argv else list(ThreadPoolExecutor(5).map(tools, found))
    for i, e in enumerate(found):
        tr = e.get("transcript") or ""
        print(f"\n### {e['id']} {e['created_at'][11:19]} {e.get('provider')} {e['status']} {e.get('conversation_duration')}s cost={e.get('total_cost')} end={e.get('termination_reason')}")
        if "--brief" in sys.argv: continue
        print(tr)
        for t in calls[i]: print("  TOOL", t[:260])
        if "--latency" in sys.argv: print("  LATENCY", json.dumps(obj(e.get("latency_data")))[:3000])
