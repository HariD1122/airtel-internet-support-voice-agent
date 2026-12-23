"""Call every Airtel sandbox endpoint with the seed data and compare with what the brief promises.

    python scripts/check_api.py
"""
import json, time, urllib.error, urllib.parse, urllib.request
from env import env

def call(method, path, data, token=None):
    url, body = env("SANDBOX_BASE_URL") + path, None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(data)
    else:
        body = json.dumps(data).encode()
    req = urllib.request.Request(url, body, method=method, headers={
        "Authorization": "Bearer " + (token or env("SANDBOX_TOKEN")),
        "Content-Type": "application/json", "User-Agent": "airtel-voice-agent"})
    t = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=15); code, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        code, raw = e.code, e.read()
    return code, json.loads(raw), round((time.time() - t) * 1000)

A, O, L, T = "/telecom/accounts", "/telecom/outages", "/telecom/line-test", "/telecom/tickets"
ticket = {"mobile": "9100000204", "issue": "no_internet", "priority": "P2", "summary": "No internet since morning. Cable check did not help."}
CASES = [
    ("Kiran verified", "GET", A, {"mobile": "9100000204", "account_last4": "3388"}, 200, None),
    ("Rohit verified", "GET", A, {"mobile": "9100000201", "account_last4": "4821"}, 200, None),
    ("Sneha verified", "GET", A, {"mobile": "9100000202", "account_last4": "1137"}, 200, None),
    ("Wrong last 4", "GET", A, {"mobile": "9100000202", "account_last4": "0000"}, 200, None),
    ("Unknown mobile", "GET", A, {"mobile": "9100000999", "account_last4": "1234"}, 404, None),
    ("Outage", "GET", O, {"pincode": "560034"}, 200, None),
    ("No outage", "GET", O, {"pincode": "400076"}, 200, None),
    ("Bad pincode", "GET", O, {"pincode": "5600"}, 422, None),
    ("Line fault", "POST", L, {"mobile": "9100000204"}, 200, None),
    ("Line ok", "POST", L, {"mobile": "9100000201"}, 200, None),
    ("Ticket P2", "POST", T, ticket, 200, None),
    ("Bad issue", "POST", T, {**ticket, "issue": "wifi"}, 422, None),
    ("Bad priority", "POST", T, {**ticket, "priority": "P9"}, 422, None),
    ("Wrong key", "GET", O, {"pincode": "400076"}, 401, "wrong-key"),
]
if __name__ == "__main__":
    bad = 0
    for name, m, path, data, want, tok in CASES:
        code, body, ms = call(m, path, data, tok)
        ok = code == want; bad += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {name:15} {code} {ms:5} ms  {json.dumps(body, ensure_ascii=False)}")
    print(f"{len(CASES) - bad}/{len(CASES)} as expected")
