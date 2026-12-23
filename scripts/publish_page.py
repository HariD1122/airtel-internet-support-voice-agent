"""Create the public web-call key once and fill the agent ID and key into docs/index.html.

    python scripts/publish_page.py harid1122.github.io
The pk_ key is public by design: it only starts web calls, only from the listed website, within these limits.
"""
import re, sys
from bolna import api
from env import ROOT, env
from push_agent import save_id

pk = env("BOLNA_WIDGET_KEY", False)
if not pk:
    pk = api("POST", "/web-call/public-keys", {"name": "Airtel demo page", "allowed_domains": [sys.argv[1], "localhost"],
        "allowed_variables": [], "per_minute_limit": 30, "per_day_limit": 500,
        "per_ip_minute_limit": 10, "per_ip_day_limit": 100, "max_call_seconds": 360})["key"]
    save_id("BOLNA_WIDGET_KEY", pk)
f = ROOT / "docs" / "index.html"; s = f.read_text(encoding="utf-8")
s = re.sub(r'agent-id="[^"]*"', f'agent-id="{env("BOLNA_AGENT_ID")}"', s)
s = re.sub(r'public-key="[^"]*"', f'public-key="{pk}"', s)
f.write_text(s, encoding="utf-8"); print("page filled in")
