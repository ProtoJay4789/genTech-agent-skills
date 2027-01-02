---
name: genlayer-intelligent-contracts
description: Use when building or deploying GenLayer contracts.
version: 1.0
author: arthur
license: MIT
metadata:
  hermes:
    tags: [genlayer, genvm, studio, ai-consensus]
    related_skills: [rail-integration-evaluation, senior-audit-kimi-k3]
---

# GenLayer intelligent contracts — build, deploy, verify

## When to use

- <the user> asks to build, fix, deploy, or verify a GenLayer intelligent contract (GenVM, Studio, StudioNet 61999).
- A Studio deploy fails, the methods panel is empty, or a contract's state vanishes after transactions.
- GenLayer Builder/Portal GLP program work that requires shipping a contract artifact.

<the user> builds GenLayer contracts via Builder/Portal programs (GLP-earning) and deploys them on
Studio (chain 61999, StudioNet). The failure class that costs the most time is **schema load**:
contracts that parse as Python but are refused by Studio before anything executes. Apply the
hard rules below at write time — they are not discoverable by testing, because the contract
never runs.

## Contract source rules (always-on)

- **Line 1 must be the `# { "Depends": "py-genlayer:<hash>" }` magic comment.** Anything above it — even a blank line — invalidates it and fails schema load. Never delete or reorder this line.
- **Never put `typing.Any` in a public method signature.** The schema parser cannot represent it; Studio fails with `could not load contract schema` and the methods panel stays empty. Return concrete `str` even when the payload is JSON.
- **Never put `float` or bare `int` in a public method PARAMETER.** Same failure, same message — this is the one that survives a `typing.Any` fix and makes you think the fix did nothing. Pass numbers as decimal `str` and parse them inside the method body, where ordinary Python is allowed. The schema only round-trips `str`, bool, sized integers (`u8`…`u256`, `i8`…`i256`), `Address`, `bytes`, `DynArray[T]`, `TreeMap[K, V]`.
- **Separate a bad signature from a bad environment before rewriting anything.** Keep a `minimal_check` contract in the repo — one `str` field, one write taking one `str`, one view, no model, no web. If it loads, the fault is the signature. If it also fails, the fault is the wallet, the tab cache, or the `Depends` pin. Guessing between those two costs turns; the two-file triage costs one deploy.
- **Every state field is `str`.** Rich types (`TreeMap`, `dict`, `bool`, `int`) do not persist on Studio. Serialize state as JSON with `json.dumps(..., sort_keys=True)` so validators produce byte-identical output during consensus.
- **Type `__init__` as `-> None` and never read `gl.message.sender_address` inside it** — that is a deploy-time runtime error. Pass the owner address as a constructor parameter and validate it with `assert`.
- Give each public method an honest concrete return type: the raw-state view (JSON string) AND a human-surface view (just the sentence/field). Two views, one state field.

## Verify BEFORE Studio, always — the linter is installed on this seat

**Never hand <the user> a contract that has only been `ast.parse`d.** A Python parse proves syntax; it proves nothing about whether GenVM accepts the file, and Studio's only message is `could not load contract schema` for every cause.

```bash
python3 ~/.hermes/profiles/arthur/scripts/genvm-check.py --all        # every known contract
python3 ~/.hermes/profiles/arthur/scripts/genvm-check.py <file.py>    # one file
# exit 0 = all passed · 1 = real failure · 2 = linted but NOT validated (not a pass)
```

`genvm-lint check` runs AST lint + SDK semantic validation + schema extraction. **Validation is the same gate Studio's schema loader uses**, so it names the cause Studio hides. Venv: `~/.hermes/profiles/arthur/cache/scratch/genvm-tools/` (`pip install genvm-linter`, v0.11.0 measured 2026-12-07). Artifacts cache to `~/.cache/genvm-linter/` (129 MB per version, once).

**A cache miss reads exactly like a bad pin.** `Failed to load SDK: filename 'runners/py-genlayer/xx/…tar' not found` means THIS BOX lacks that GenVM release's index — not that the hash is stale. Check the cache index (`~/.cache/genvm-linter/*.index.json`) before concluding anything about a pin, and **never rewrite a pin just to make a local check go green.** Measured: `1jb45aa8…` (the pin in every docs example) is current in GenVM v0.3.0-rc7 and validates clean; a wrong "the pin is four versions stale" theory cost a full round-trip.

## Execute for free — gltest direct mode (installed, 7/7 passing on the court contract)

**Static validation is not execution.** `gltest` runs a contract against a local DirectVM with web and LLM mocked — no chain, no GEN, no browser. This is how a contract gets exercised before anyone spends testnet funds.

```bash
# the venv also carries gltest (genlayer-test 0.30.2) + genvm-linter
cd /path/to/project        # MUST be the project root; relative contract paths resolve from cwd
~/.hermes/profiles/arthur/cache/scratch/genvm-tools/bin/python -m pytest tests_direct/ -v
```

```python
def _resp(status, body):
    from gltest.direct.types import MockedWebResponseData
    return MockedWebResponseData(status=status, body=body.encode(), headers={"content-type": "application/json"})

def _llm(payload: dict) -> str:
    return json.dumps(json.dumps(payload))   # double-encode: see pitfall 2

def test_x(direct_vm, direct_deploy):
    direct_vm.mock_web(r".*", _resp(200, '{"price": 0.42}'))
    direct_vm.mock_llm(r".*", _llm({"verdict": "SERVED"}))
    c = direct_deploy("contracts/my_contract.py")   # extra args = constructor params
    c.some_write(1, "x")
    assert json.loads(c.some_view()) == ...
```

The `direct_vm` and `direct_deploy` fixtures come from an auto-registered pytest plugin — **do not pass `-p gltest.direct.pytest_plugin`**, that raises "Plugin already registered under a different name": `gltest_direct`.

### Pitfalls measured on 2026-12-07

1. **The pin must match the runner tree, and the tree changes per GenVM release.** gltest-direct v0.6.0-rc19 ships **`kzybg95x…`** under `trees-v2/v0.6.0-rc19/runners/py-genlayer/`, while genvm-linter's v0.3.0-rc7 archive ships `1jb45aa8…`. Running a `1jb45aa8…` contract through gltest raises `DecodingError: unexpected end of memory` — which sounds like memory pressure and is actually a missing runner. **Check what is in the tree before blaming the contract.**
2. **`mock_llm` needs a JSON-encoded string, not an object.** Passing `{"verdict": "SERVED"}` raises `NondetException: invalid nondeterministic response: JSON result is not text`. `json.dumps(json.dumps(payload))` is the working shape for a contract that calls `gl.nondet.exec_prompt(..., response_format="json")`.
3. **`py-genlayer:test` resolves to a runner literally named `test`** and fails with `runner py-genlayer:test not under …/trees-v2/<version>` unless such a runner was built. Use a real hash for anything you intend to deploy.
4. **First run downloads a 325 MB `genvm-universal-<version>.tar.xz`** into `~/.cache/gltest-direct/bundles-v2/`. A deploy attempted during that download fails in ways that look like contract bugs — wait for the bundle, then retry.

## Studio deploy flow (order matters)

1. **Connect the browser wallet first.** Studio signs transactions from the browser wallet; with no wallet connected, Run & Debug has nothing to sign with and fails for reasons that look unrelated. Read the balance in the top bar before blaming the contract — a connected wallet showing **0 GEN** cannot deploy, whatever the schema says.
2. Paste the full source over the editor file; confirm line 1 is the magic comment.
3. **Refresh the Studio tab before deploying.** An outdated contract cached in the browser reproduces the previous failure even after the source was fixed.
4. Run & Debug → deploy. Studio's supported path is paste-into-editor; raw EVM wallet transactions are rejected. Fill constructor parameters per the `__init__` signature.
5. **Read the methods panel before anything else.** Methods listed = schema loaded. Empty panel = schema error; the deploy never really started — go back to the source rules.
6. Wait for `FINALIZED` / `SUCCESS` (30–90 s), then copy the contract address and the deploy tx hash.
7. Need gas from the Studio faucet; testnet GEN only — no real funds on StudioNet.

## Verify the deploy, not the receipt

- Studio and the CLI can print `Contract deployed successfully` for a contract that failed to load (`invalid_contract`). The address in the output is not proof.
- `eth_getCode` returns `0x` even for contracts that exist on StudioNet — do not use it to prove existence. Confirm with `gen_getContractSchema` or by calling a read method.
- Read `consensus_data.leader_receipt.execution_result` (`SUCCESS`/`ERROR`) from the leader receipt — that is the truth of whether the contract executes.

## Design standard: falsifiable contracts

For GLP/builder-program artifacts, <the user>'s bar is output that **can be proven wrong**, not a pipeline demo. The tutorial contract (one string, one LLM call, one read) proves nothing because no output can falsify it. Build so validators can check the answer: e.g. an LLM verdict about numbers, with the criteria telling validators to judge the verdict against the *input figures* — a verdict naming the wrong direction then fails consensus.

**Cannot run GenVM from a seat with no GenVM SDK — say so plainly.** A contract checked against docs and parsed by AST is 'unproven until first deploy', not 'verified'. Never report schema-load rules as runtime-verified.

## Related on this seat

Portal task wizard (profile-guarded, attempts-limited): `scripts/genlayer-wizard.py` in the workspace — guard reads `agent.id` and refuses anything but the registered profile before acting.

Portal REST API rules (base-host renames that 301 a POST into a 405, 2xx-means-success, state discipline, request shape): `references/portal-api.md` — read it before debugging any Portal cron that suddenly errors.

For symptom→cause→fix when Studio shows a dead panel or state vanishes, see `references/studio-failure-modes.md`.
