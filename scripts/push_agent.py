"""Build the Bolna agent from agent/ and .env, push it, then read it back and compare.

    python scripts/push_agent.py --dry-run             build only
    python scripts/push_agent.py                       create or fully update the agent
    python scripts/push_agent.py --with-transfer       add the real call transfer (off by default)
    python scripts/push_agent.py --failure-copy        separate copy with a wrong sandbox key (eval 10)
"""
import json, re, sys
from bolna import api
from env import ROOT, env

A = ROOT / "agent"
read = lambda n: json.loads((A / n).read_text(encoding="utf-8"))

def build(transfer=False, broken=False):
    cfg, tools, params = read("config.json"), [], {}
    token = "Bearer " + ("wrong-key-for-testing" if broken else env("SANDBOX_TOKEN"))
    for t in read("tools.json"):
        p = t["parameters"]
        # Soft errors: the API answers 200 with the real status inside, so the model always sees the error body.
        value = {"method": t["method"], "url": env("SANDBOX_BASE_URL") + t["path"], "api_token": token,
                 "param": {k: f"%({k})s" for k in p["properties"]},
                 "headers": {"Content-Type": "application/json", "X-Mesa-Soft-Errors": "1"}}
        tools.append({k: t[k] for k in ("name", "description", "pre_call_message", "parameters")} | {"key": "custom_task"})
        params[t["name"]] = value
    if transfer:
        t = read("transfer.json")
        tools.append({**t, "key": "transfer_call", "parameters": {"type": "object", "properties": {
            "call_sid": {"type": "string", "description": "unique call id"}}, "required": ["call_sid"]}})
        params[t["name"]] = {"method": "POST", "url": None, "api_token": None,
                             "param": {"call_transfer_number": env("TRANSFER_NUMBER"), "call_sid": "%(call_sid)s"}}
    cfg["tasks"][0]["tools_config"]["api_tools"] = {"tools": tools, "tools_params": params}
    if broken:
        cfg["agent_name"] += " - failure test"
    return {"agent_config": cfg, "agent_prompts": {"task_1": {"system_prompt": (A / "prompt.md").read_text(encoding="utf-8")}}}

def diff(want, got, path=""):
    """Every value we sent must come back unchanged. Extra fields from Bolna are fine. Secrets are never printed."""
    if isinstance(want, dict) and isinstance(got, dict):
        return [d for k in want for d in (diff(want[k], got[k], f"{path}.{k}") if k in got else [f"{path}.{k} missing"])]
    if isinstance(want, list) and isinstance(got, list) and len(want) == len(got):
        return [d for i, (w, g) in enumerate(zip(want, got)) for d in diff(w, g, f"{path}[{i}]")]
    if isinstance(got, str) and isinstance(want, dict):
        try: return diff(want, json.loads(got), path)
        except ValueError: pass
    return [] if want == got else [f"{path} differs"]

def save_id(name, value):
    f = ROOT / ".env"; s = f.read_text(encoding="utf-8")
    line = f"{name}={value}"
    s = re.sub(rf"(?m)^{name}=.*$", line, s) if re.search(rf"(?m)^{name}=", s) else s.rstrip("\n") + f"\n{line}\n"
    f.write_text(s, encoding="utf-8")

if __name__ == "__main__":
    broken = "--failure-copy" in sys.argv
    body = build("--with-transfer" in sys.argv, broken)
    print("tools:", [t["name"] for t in body["agent_config"]["tasks"][0]["tools_config"]["api_tools"]["tools"]],
          "| prompt:", len(body["agent_prompts"]["task_1"]["system_prompt"]), "chars")
    if "--dry-run" in sys.argv:
        raise SystemExit
    name = "BOLNA_FAILURE_AGENT_ID" if broken else "BOLNA_AGENT_ID"
    aid = env(name, False)
    if aid:
        api("PUT", f"/v2/agent/{aid}", body)
    else:
        aid = api("POST", "/v2/agent", body)["agent_id"]; save_id(name, aid)
    live = api("GET", f"/v2/agent/{aid}")
    got = {"agent_config": live, "agent_prompts": live.get("agent_prompts", {})}
    problems = diff(body, got)
    print("agent:", aid, "| read back:", "all fields match" if not problems else problems)
