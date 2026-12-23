"""Stop a push if any private value from .env, or anything that looks like a key, is in a tracked file or in history."""
import re, subprocess
from env import ROOT, _v
run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
text = run("log", "-p", "--all") + run("diff", "--cached")
private = {k: v.strip() for k, v in _v.items() if k in ("SANDBOX_TOKEN", "BOLNA_API_KEY", "TRANSFER_NUMBER") and v.strip()}
private["phone digits"] = private.get("TRANSFER_NUMBER", "")[-10:]
bad = [k for k, v in private.items() if v and v in text] + (["bn- key pattern"] if re.search(r"bn-[0-9a-f]{20,}", text) else [])
if ".env" in run("ls-files").split(): bad.append(".env is tracked")
raise SystemExit("FOUND: " + ", ".join(bad) if bad else print("No keys found"))
