"""Show the Bolna balance. Exits with an error at or below the floor, so tests can be stopped: python scripts/balance.py 3.00"""
import sys
from bolna import api
floor = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
u = api("GET", "/user/me")
w = u.get("wallet")
if w is None: raise SystemExit("No wallet field. Fields: " + ", ".join(u))
w = float(w) / 100  # Bolna reports cents: 388.89 is the $3.89 shown in the dashboard
print(f"balance ${w:.2f}, floor ${floor:.2f}, left for testing ${w - floor:.2f}")
raise SystemExit(0 if w > floor else "STOP: at the floor")
