---
name: mcp-codemode-evaluation
description: Use when evaluating MCP Code Mode or tool-list token cost.
version: 1.0.0
author: gentech
license: MIT
metadata:
  hermes:
    tags: [mcp, codemode, tokens, openapi, isolate]
    related_skills: [mcp-client-integration, api-monetization, gentech-x402-services]
---

# Evaluating MCP Code Mode / tool-list footprint

## When to Use

- Deciding whether to expose N tools or 2 (`search` + `execute`) over an API catalogue.
- Someone quotes a "fixed footprint" or a big token-saving percentage and you need it verified on our own
  spec rather than taken from a vendor post.
- Prototyping anything with `@cloudflare/codemode`, or measuring what an MCP tool list actually costs.

For any "should we expose N tools or 2 (search+execute)" decision. The measurements decide it, and the two
that matter are usually not the one being asked for.

## Measure the right two numbers

1. **The tool ARRAY, not the JSON-RPC envelope.** Tokenize `JSON.stringify(tools)` from `tools/list` — what
   an MCP client puts in the prompt. Our envelope carried `_notServable` + `_note` (1.2 KB) that a model is
   never charged for; counting it inflated our list by ~20%.
2. **The per-search round trip.** A 2-tool surface saves list tokens and then spends them: the model writes
   JS (code tokens) and reads a result (result tokens). Measured on our catalogue that was ~323 tokens per
   search — enough to make "2 tools is smaller" a net loss below ~15 routes.

So the honest comparison is `listA(N)` versus `listB + searchCost × searches`. Code Mode's advantage is a
**ceiling on searches**, not a lower total: more searches makes it worse. State the ceiling.

Use a real BPE tokenizer (gpt-tokenizer `o200k_base`, cross-check `cl100k_base`). Keep a bytes/4 column
only for comparison with older measurements, and label it an estimate.

**Prove "fixed footprint" by byte-identity**, not by reasoning: generate the tool list at 10, 50 and 250
operations and diff. If the definitions reference nothing catalogue-derived they are literally identical.

## @cloudflare/codemode facts (0.5.6)

- `openApiMcpServer({spec, executor, request})` from `@cloudflare/codemode/mcp` builds the real two-tool
  `search` + `execute` server. `search`'s input is `{code}` — an **async arrow function string** run against
  the spec inside the sandbox. `execute` gets a host-side `request()` callback; auth/payment never enter the
  sandbox. That callback is the correct seam for x402, and it is the actual work.
- **It does not import outside workerd.** Connector base classes extend `WorkerEntrypoint` from
  `cloudflare:workers`; the package fails to resolve at all. Shim it with a module `resolve` hook mapping
  `cloudflare:workers` to three empty classes (`WorkerEntrypoint`, `DurableObject`, `RpcTarget`) — enough to
  load the pure code, not a runtime.
- **`OpenApiConnector` derives tool names from `operationId` and silently SKIPS duplicates** with a
  `console.warn`. Check the spec for duplicate operationIds before trusting a derived tool count; one of our
  two token-security routes vanished this way.
- **It re-serializes the whole spec into the evaluated code on every call** (`createOpenApiSandboxCode`
  inlines `JSON.stringify(spec)`). Fine at 10 operations, 1.6 MB/call projected at 2,500. If you need
  scale, ship a pre-resolved index instead (operationId, method, path, one-line summary, param names,
  price — no JSON Schema blobs) and leave schemas host-side behind `describe(id)`.
- Unfiltered derivation also exposes infra routes (`/health`, `/openapi.json`) as callable operations.
  Filter by tag.

## node:vm as the local isolate — four traps, all hit

- Call `(code)()` **inside** `runInContext`, never evaluate-then-call host-side: the timeout only interrupts
  code running inside the evaluate, so the latter version hangs the whole host on `while(true){}`.
- **Do not use `microtaskMode: 'afterEvaluate'`.** It drains microtasks only while code is still executing
  in the context, so every `await` that resumes afterwards never gets scheduled and each async search hangs
  until the wall clock kills it.
- **A loop that starts after an `await` is uninterruptible** — wall-clock races never fire on a blocked
  event loop. Probe it in a **child process** and let the parent SIGKILL it, or you hang your own harness.
- **It is not a security boundary.** `this.constructor.constructor` reached the host process (pid returned)
  with no injected function at all; injected connector functions leak the host realm the same way. Fine as a
  latency/shape proxy, never as the production sandbox.

## workerd locally (Miniflare)

A real isolate, and the way to confirm the search logic is not a `node:vm` artefact. Two things it will
teach you: the isolate **does have network** (Code Mode removes it with `globalOutbound: null`, a
`WorkerLoader` option — not by being an isolate), and local workerd enforces **no CPU cap** — a runaway
request wedges the isolate and `/health` stops answering. Measure that from a child process too. The 10 ms
Free / 30 s Paid CPU ceiling is applied at Cloudflare's edge, not by local workerd.

`DynamicWorkerExecutor` needs a `WorkerLoader` binding; you cannot use it locally. Implement the `Executor`
interface (`execute(code, providers) -> {result, error, logs}`) yourself and pass it to the real server —
the SDK's own codegen then runs unmodified.
