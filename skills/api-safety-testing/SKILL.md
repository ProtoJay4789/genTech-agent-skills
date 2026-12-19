---
name: api-safety-testing
description: "Build and run regression test harnesses for paid API endpoints. Covers golden test sets, 402 response validation, schema drift detection, CORS checks, and cron-based automated safety suites."
---

# API Safety Testing

Build regression test harnesses for paid (x402) API endpoints. The pattern: curl each endpoint → validate response shape → check required headers → verify drift against golden sets → alert on failure.

## When to Use

- Before and after gateway deploys
- As a cron job for continuous monitoring
- When adding new endpoints to an existing x402 gateway
- When auditing third-party APIs for compliance

## Core Pattern

```
run_safety_suite.py
├── tests/          # Individual endpoint tests (optional sub-files)
├── golden/         # Known-good response snapshots for drift detection
└── run.py           # Runner script
```

### Test Shape

Each test should verify:

1. **HTTP status** — endpoint returns 402 (not 403/404/200)
2. **Response body** — contains the x402 **v2 gateway shape** (live as of gateway v9). The exact field set is gateway-version dependent — see the diagnostic pitfall below. Current live shape:
   - `x402Version` — integer `2` (camelCase, not snake_case)
   - `resource` — object with `url`, `description`, `mimeType`
   - `accepts[]` — array with valid payment options
   - `extensions` — optional bazaar/x402 metadata
   - `schema` — response schema description
   - NOTE: older gateway versions used a *different* shape (`status`, snake_case `x402version`, top-level `network`/`asset`/`amount`, `payment_address`). Do NOT hardcode either — verify the live response first.
3. **Accepts array** — first entry has `scheme`, `network`, `asset`, `amount`, `payTo` (amount = positive integer string)
4. **CORS headers** — `Access-Control-Allow-Origin: *`
5. **Health endpoint** — returns 200 with `status: "ok"` and often a `gateway` field naming the version
6. **CORS preflight** — OPTIONS request returns proper CORS headers

### Runner Script Template

```python
#!/usr/bin/env python3
import json, os, sys, urllib.request, urllib.error

BASE_URL = "https://api.example.com/v1"
GOLDEN_DIR = os.path.join(os.path.dirname(__file__), "golden")

def check_endpoint(url, method="GET", body=None):
    req = urllib.request.Request(f"{BASE_URL}{url}", method=method,
        headers={"Content-Type": "application/json",
                 "User-Agent": "SafetySuite/1.0",
                 "Accept": "application/json"})
    if body:
        req.data = json.dumps(body).encode()
    try:
        with urllib.request.urlopen(req, timeout=10):
            raise AssertionError(f"{url}: expected 402, got 200")
    except urllib.error.HTTPError as e:
        if e.code != 402:
            raise AssertionError(f"{url}: expected 402, got {e.code}")
        body = json.loads(e.read())
        # Validate required fields — x402-v2 gateway format. VERIFY the live shape
        # before relying on this (see Pitfall: "wholesale 'missing field' failures").
        if "x402Version" not in body:
            raise AssertionError(f"{url}: missing 'x402Version'")
        assert int(body.get("x402Version")) == 2, "unexpected x402 version"
        resource = body.get("resource")
        assert isinstance(resource, dict) and resource.get("url"), "missing resource.url"
        # Validate accepts array
        accepts = body.get("accepts", [])
        assert isinstance(accepts, list) and len(accepts) > 0
        for f in ["scheme", "network", "asset", "amount", "payTo"]:
            assert f in accepts[0], f"{url}: accepts[0] missing '{f}'"
        # Validate amount (inside accepts[0] in v2)
        amt = accepts[0].get("amount", "0")
        assert str(amt).isdigit() and int(amt) > 0, f"{url}: invalid amount"
        # Check CORS
        cors = e.headers.get("Access-Control-Allow-Origin")
        assert cors == "*", f"{url}: CORS not set"
        return body
```

### Endpoint Discovery

Before building tests, discover actual endpoint paths from the gateway:

```bash
# Get endpoint list from OpenAPI spec
curl -s "https://api.example.com/openapi.json" | python3 -c "
import json, sys
d = json.load(sys.stdin)
for p in sorted(d.get('paths', {}).keys()):
    print(p)
"

# Get count from health endpoint
curl -s "https://api.example.com/health" | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(f\"{d.get('paid_endpoints', '?')} endpoints\")
print(f\"Free: {d.get('free_endpoints', [])}\")
"
```

### Structure Tests by Group

Group endpoints by domain so failures are easy to localize:

```python
endpoint_groups = [
    ("── Market Data ──", [
        ("Price query", "/market/price?symbol=BTC"),
    ]),
    ("── DeFi ──", [
        ("Protocols", "/defi/protocols"),
    ]),
]
```

## Cron Integration

### Standalone Cron (no_agent=True)

```bash
# Every 6 hours, silent unless failures
hermes cron create \
  --schedule "0 2,8,14,20 * * *" \
  --script "api-safety-suite/run_safety_suite.py" \
  --workdir "/path/to/scripts" \
  --no-agent
```

### Context Feed for Compliance Scout

Chain the safety suite's output into an LLM-driven compliance cron:

```bash
# The compliance cron receives safety results as context
hermes cron update <compliance-job-id> \
  --context-from <safety-suite-job-id>
```

## Continuous Improvement

- **New endpoints** — add to the runner script when deployed
- **Goldens** — update when response schema is intentionally changed
- **Failure alerts** — use `deliver: origin` for standalone cron, or route to Telegram, Discord, etc.

## Placeholder-Data Audit (the silent revenue leak)

**A payment gate working ≠ endpoint earning.** An API can return a perfect 402
challenge, pass health checks, and sit indexed on the marketplace — yet return
hardcoded placeholder data (`price:0.0`, `"source":"placeholder"`, `"score":0`,
`"level":"unknown"`, `[]`) when the client actually pays. That listing looks
live but converts nothing. Auditing for 402-compliance (above) is NOT the same
as auditing for real data. Do both.

Real incident (Aug 3 2026): deal-tracker `/v1/deals` returned `{"deals":[]}`,
crypto-price returned `price:0.0 placeholder`, gas-price returned all-zero,
token-security returned `score:0 unknown` — all while showing live and green.

### The Placeholder-Data Audit Recipe

1. **Probe every service** — `curl` each data endpoint (not just health).
   Capture: HTTP status, response body length, first ~150 chars.
2. **Classify the response body:**
   - ✅ HEALTHY — real data, OR a proper `402` payment challenge (the 402 IS
     healthy for a paid endpoint)
   - ❌ PLACEHOLDER — hardcoded zeros / `"placeholder"` / `"level":"unknown"`
   - ⚠️ STUB — empty array `[]` / empty dict `{}` shell
   - 🔗 REDIRECT — 3xx, follow it
3. **Flag placeholders FIRST** — they're the silent revenue leaks. A 402
   challenge means the gate works (good). A hardcoded `0`/`[]` means the data
   layer is dead (fix).
4. **Fix the data layer** — replace placeholder bodies with a real source:
   - A public API (CoinGecko, Etherscan, free REST endpoint)
   - A live RPC call (`eth_gasPrice`, etc.)
   - **A working internal engine you already built — don't duplicate, reuse.**
5. **Add a test** — a pytest asserting "not placeholder" prevents regression.
6. **Restart + re-audit** — confirm the endpoint now returns real data.

### Reuse, Don't Duplicate (proxy pattern)

The fastest fix for a placeholder API is often a **thin proxy to an engine you
already have running**, not a from-scratch rebuild. token-security-api was a
hardcoded stub; the working Rugcheck v2 engine (port 8088) already scored
Solana tokens with real logic + caching + 402 compliance. Fix: forward
`/v1/score/{mint}` to Rugcheck, preserve its 402 challenge. One source of truth,
inherits the engine's caching/errors/compliance, far less code.

### Detection pitfall — match EXACT zeros, not decimals

A naive `"price":0` regex flags real low-value responses (`"price":0.09` — real
data) as placeholder. Match exact zero tokens only: `"price":0}`, `"price":0,`,
`"price": 0}`, `"price": 0,` (and the `level":"unknown"`, `[]`, `{}` signals).
This exact-matching rule is built into the kit's `services/api-audit.py`.

### The reusable tool

The agent kit ships `services/api-audit.py` (in `Gentech-Labs/genTech-agent-kit`)
— a ready auditor that probes defined targets and classifies HEALTHY /
PLACEHOLDER / STUB / REDIRECT. Add targets, run, fix placeholders, re-run.
Full worked incident + detection-token list: `references/api-placeholder-audit.md`.

## Testing a gateway code fix when you cannot import the app

A paid gateway usually runs in a container whose runtime deps (`fastapi`, `httpx`) are absent on the agent
host, so `import server` proves nothing and a syntax check proves less. Execute **the patched functions
themselves**, read out of the source by AST, against the **real manifest** — never a hand-written fixture:

```python
import ast, json, re
tree = ast.parse(open("server.py").read())
want = {"_static_leaf_prefix", "_svc_cfg", "_subpath_rejection", "_path_param_names"}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in want]
ns = {"SERVICES": json.load(open("x402.json"))["services"], "re": re}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "<f>", "exec"), ns)
```

**A fix to "wrong paths are accepted" needs a two-sided matrix, and both halves are mandatory:**

| side | expectation |
|---|---|
| every declared endpoint, concretised (`{address}` → real address, `{symbol}` → real ticker) | **allowed** — 0 false rejections |
| a nonsense tail under every service (wrong leaf, and right-leaf-plus-junk) | **rejected** — 0 misses |

Print the per-case verdict, not a total. A prefix-only rule passed every "wrong leaf" case and still let
`/v1/nft/search/nope` through — the matrix caught it; reading the diff did not.

**Then test the live pair, from outside, after the restart.** For each service: the nonsense tail must go
`402 → 404`, and the **real leaf must stay `402`**. A fix verified only on the negative direction can happily
404 a paying customer's path.

**A bind-mounted file is not live until the process restarts.** Ship the change with a timestamped copy and
print the rollback beside the restart command — on a paid path the operator needs the undo in the same
message as the change, not one round-trip later.

Full defect shape and fix (param-less services accept any tail; settle-before-proxy means the buyer pays for
a 404): the `x402-api-compliance` skill, in its `path-validation-before-challenge` reference file.

## Building a provider client BEFORE the credential exists

**The credential is usually the critical path of a deadline, and it is usually not self-serve.** When an
integration is gated on a key that arrives by application, build the client so that *everything except the
live call* is already tested — then the credential lands into a config value, not a build.

1. **Inject the transport.** One callable `(url, headers) -> (status, headers, body)` behind the client,
   swapping for `urllib` in production and a lambda in tests. Every behaviour below is then provable with
   no key and no network.
2. **Refuse to invent an undocumented base URL.** If the provider does not publish one, require it as an
   argument and raise on empty — a guessed host produces a 404 you will spend the deadline debugging as if
   it were your own bug.
3. **One exception type per documented error code.** Providers distinguish "invalid symbol" from "valid
   symbol with no such listing"; collapsing both into `ApiError` makes a real-world condition look like a
   defect in your own argument. Name them after the meaning, keep the provider's code on the exception.
4. **Pace and cache from the published quota, not from observed 429s.** A sliding window over the stated
   limit plus a per-endpoint TTL is what keeps a dashboard that renders many symbols inside a 20/min budget.
   Assert the pacing in a test by pre-filling the window and stubbing `time.sleep` — do not spend a minute.
5. **Clamp the documented ceilings** (page sizes, lookback) in the method, and test the clamp.
6. **Pessimistic parsing:** a non-JSON body must raise, never be coerced into `{"_raw": ...}` and treated
   as data.

**Ship the tests with the client, and report the count.** "17/17 PASS with no key" is a receipt that the
deadline half you control is actually done; "the client is written" is not.

## Proving a paid route END TO END — one real call, and a CONTROL beside it

A route is not proven paid until money moves and you read the response. Four steps, and the fourth is the
one that finds the defect a lone pass cannot see.

**1 · Check the payer's balance FIRST, on-chain.** A paid call that fails because the wallet is empty is a
false negative about the CODE and a false positive about "we tested the paid path" — and the two are
indistinguishable in a log. Read `balanceOf(payTo)` (or the payer's) before spending, and print it:

```python
data = "0x70a08231" + payer.lower().replace("0x", "").rjust(64, "0")
# eth_call → int(result,16)/1e6 ; assert >= a few cents before you call anything
```

**2 · Build the payer in a contained venv.** The agent host's python usually lacks `eth_account` / the x402
SDK. Do not conclude "we cannot test payments from here" — create the environment once, under scratch, and
point the payer at its interpreter:

```bash
python3 -m venv <scratch>/.x402pay && <scratch>/.x402pay/bin/pip install -q 'x402[evm]' eth-account
<scratch>/.x402pay/bin/python <scripts>/x402-paid-call.py <URL> <keyfile>
```

**3 · Never let the key touch a chat message, a log, or a command line.** Read the wallet JSON, write the
private key to a `mkstemp` file chmod `0600`, pass the PATH, and `os.unlink` in a `finally`. Print the payer
ADDRESS only — an address is not a secret, and it is the receipt.

**4 · Run the control in the same minute, and diff the HEADERS.** A 200 with the right body proves the
handler returned data. It says nothing about the settlement receipt, and the receipt is what a buyer needs.

Measured: a newly-implemented native route answered `200` with correct data and **no `PAYMENT-RESPONSE`**,
while a proxied route paid for seconds later returned one. Cause: the native branch returned EARLY, before
the code that attaches the facilitator's settlement as a base64 header — so the buyer had paid and could not
prove it. Every field of the body was right. A single call could never have found it.

| check | new route | control route | verdict |
|---|---|---|---|
| status | 200 | 200 | both serve |
| body shape | correct | correct | both parse |
| `PAYMENT-RESPONSE` header | **absent** | present | **the defect** |

**Report both columns.** "The route works" is a claim about the body; the header is a separate assertion and
it is the one a compliant client reads.

**Anything with an early return is a suspect.** A handler that answers before the shared middleware/post-step
ran inherits none of it — check the response HEADERS on that path specifically, on every rail it serves.

## Shape guards: read the source before the diff, and calibrate against a control

A static shape guard (placeholder path, duplicate segment, untemplated param) flags the DEFECT as
it appears in the ROUTE STRING — but route strings lie about intent, and you are the one who has to
know which. Before writing the fix diff:

1. **Read the server source for the flagged route.** A "duplicate segment" like `/gas/gas` is
   commonly a deliberate namespace alias — the gateway nests a product vhost under its service
   name, so the first segment is the SERVICE and the second is the bare call. An enum containing a
   nonsense-looking literal is the same shape: the literal may be a legitimate subpath key in one
   place and a wrongly-added enum value (the same string playing two roles) in another. **Grep the
   declaration, not the observation** — the fix is usually to delete the wrong ROLE of the literal,
   not the route itself, and templating a deliberate alias can break a working route a paying
   client uses.
2. **Calibrate the guard against controls before trusting its findings.** Run it beside routes
   that are known-correct: properly templated routes must validate clean, and a genuinely bad
   input that the server already rejects with 400 before the 402 must not be flagged as
   CHARGES_A_BAD_ASK. A guard that flags a documented alias is crying wolf, and a guard that
   cannot distinguish "server refuses correctly" from "server prices nonsense" is graded against
   the wrong expectation.
3. **Check the live build agrees with the source you read.** A served `openapi.json` that still
   contains the buggy enum proves the deployed build contains the buggy line — no container
   access needed. A deploy doc that contradicts the live endpoint is stale; the wire outranks
   both the doc and the vault copy.

## Pitfalls

- **User-Agent required:** Many gateways (behind Cloudflare) block Python urllib requests that lack a User-Agent header. Always set `User-Agent: SafetySuite/1.0`.
- **Path prefix mismatch:** If `BASE_URL` already includes `/v1`, don't prefix endpoint paths with `/v1/` again — that creates `//v1/v1/` doubling.
- **x402-payment header not always present:** Some gateways embed payment metadata in the body's `accepts[]` array rather than a response header. Check both.
- **Timeout on large payloads:** Set `timeout=5` for health/CORS checks (always fast), `timeout=10` for paid endpoints.
- **Rate limiting:** Running suite every 6h is fine. Running every minute will get you rate-limited or blocked.
- **Golden set aging:** Stale goldens cause false positives. Update them when endpoints intentionally change schema.
- **Wholesale "missing field" / "schema drift" failures = stale harness, not outage.** When EVERY paid endpoint fails at once with `402 response missing '<field>'` or `schema drift — missing key '<field>'`, while health + CORS still pass, the gateway almost certainly upgraded its response format and the harness (or its golden snapshots) is validating against an old schema. Do NOT treat it as an outage. Diagnosis:
  1. `curl -si <BASE_URL>/<any-paid-endpoint>` and inspect the **actual live 402 body + `payment-required` header**.
  2. Check `/health` — it usually reports the live `gateway` version (e.g. `"gateway":"x402-v2"`).
  3. Compare the live field names to what the validator demands. If they differ (e.g. live uses camelCase `x402Version`/`resource`/`accepts[].payTo`, harness expects snake_case `x402version`/`payment_address`), the harness is stale — patch `check_402()` to the live shape.
  4. If the schema-drift check still fails after fixing the validator, the **golden files** themselves hold the old snapshot. `ls golden/` and delete them; the harness regenerates goldens from the live response on next run. Re-run to confirm 0 failures.
- **Never hardcode a gateway schema.** Field casing and layout (`snake_case` vs `camelCase`, `status` vs `resource`) change across gateway versions. Every "expected field" in a validator and every golden snapshot is version-dependent — verify the live response before trusting either. A health-check `gateway` field naming the version is your best anchor.
