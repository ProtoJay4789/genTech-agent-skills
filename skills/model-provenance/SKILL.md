---
name: model-provenance
description: "Use when checking which model really answered a call."
version: 1.0.0
author: gentech
license: MIT
metadata:
  hermes:
    tags: [observability, routing, fallback, verification]
    related_skills: [model-router, claim-provenance, falsifiable-tests]
---

# Model provenance — which model ACTUALLY answered

## When to Use
When a claim involves which model served a response, when a fallback or aux pin must be audited,
when instrumenting model calls, or when building on the t_c812bc45 per-request router.

Plugin: `~/.hermes/profiles/gentech/plugins/model-provenance/` · sidecar
`<HERMES_HOME>/logs/model_provenance.db` · kanban t_0a90168a (layer under build-queue #115).

## The fact that decides the design
`try_activate_fallback` (`agent/chat_completion_helpers.py:2036`) rewrites `agent.model` **in place
before the retry**, so in `post_api_request` the hook's `model` is ALREADY the fallback and equals
`response_model`. **Comparing those two detects nothing.** Capture intent at the turn's first
`pre_*` attempt and hold it sticky; store requested (intended) / dispatched (attempt) / actual
(responder) separately.

A route change with NO recorded failure is deliberate (`/model` switch, router re-pin): reset
intent, do not report a fallback. This is what keeps false positives at zero.

## Instrument via plugin hooks, never by patching /opt/hermes
/opt/hermes is a sealed Docker image (not a git checkout): a source patch is fleet-wide,
unversioned and wiped on upgrade. The engine already emits everything needed:

- `pre_api_request` — agent/turn_api_request.py:81
- `post_api_request` — agent/turn_response_intake.py:77 (has `response_model`, `usage`)
- `api_request_error` — agent/api_request_hooks.py:176, from turn_api_error.py:139 (failed model,
  classified `FailoverReason`, HTTP status)
- `pre_auxiliary_call` / `post_auxiliary_call` — agent/auxiliary_hooks.py (aux is DISTINCT from the
  turn-scoped events, engine #79733; subscribe or aux traffic is invisible)

## Gotchas measured, not assumed
- Aux `api_request_id` comes from `metadata` (`_AuxCallHooks.__init__`); the real client sets it
  (auxiliary_client.py:2623) but an id-less caller yields `''`. Synthesize and label rather than
  reject — a missing correlation id must not destroy provenance.
- Aux failure payload's `error` is already `"Type: message"`; do not prefix error_type again.
- No pytest and no pip on this host: write stdlib `unittest`, run with BOTH `python3` and
  `/opt/hermes/.venv/bin/python`. No `yaml` module either — use `hermes_yaml.safe_load`.
- Plugin dir names are hyphenated → load in tests via importlib with
  `submodule_search_locations`, mirroring the engine loader. The loader auto-imports every
  top-level `*.py`, so keep tests in a `tests/` SUBDIR.
- `config.yaml` cannot be edited with the patch tool (security guard): use
  `hermes config set plugins.enabled '["vault-memory", "model-provenance"]'` then `config get` to
  read back. Config is read at BOOT → plugin activates only on container restart.
- `session_model_usage` is an aggregate with ON CONFLICT sums and no intent/reason columns;
  `hermes_state_profile_repair.py:267` copies rows by explicit key across profiles. Do NOT ALTER
  it — sidecar + `ATTACH DATABASE … AS prov` join on
  `(session_id, actual_model=model, aux_task=task)`.

## Verify by mutation, not by a green first run
A suite that passes on first write proves nothing. Reverting the intent memory must fail the
fallback tests (it did: 4), disabling the validator's divergence gate must fail the rejection test
(it did: 1). `tests/engine_hook_harness.py` drives the REAL loader + REAL emitters in a throwaway
HERMES_HOME and caught the aux-metadata bug unit tests could not.

## Query
`python3 <agent-home>/scripts/model-provenance-query.py {status|why|silent|rejects|sample-query}` or
`/model-provenance …` in chat. `silent` (fallback hidden as intended) must always be 0.
`selection_reason`: explicit_aux_pin | fallback_chain | classifier (reserved for the t_c812bc45
router, already valid) | default.
