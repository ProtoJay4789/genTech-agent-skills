---
name: model-router
description: route around a chat model that silently degrades - CJK contamination detector + honest-model fallback
category: agent-economy
version: 2.0.0
author: gentech-treasury
license: MIT
metadata:
  hermes:
    tags: [model-routing, contamination, drift, chat-seat, economics]
---

# Model Router

Use when a chat turn must be routed because the cheap measured model is no longer safe to use:
its output has silently degraded (language bleed, dropped tool use, invented numbers). The router
owns one decision per turn — **clean thread → cheap model stays; contaminated thread → honest model**.
The agent keeps the loop; this skill owns the decision.

## Always-on rules

1. **Split the seats.** Cron, scripts, every job: deepseek-v4.1-flash (measured, cheap, and never
   sees a conversation). The human-facing chat seat: the router decides per turn. Jobs never drift;
   they are the cheap measured side of the setup.
2. **Contamination rule.** Next turn routes to grok-4.7 whenever the last 10 messages carry >= 4% CJK
   characters, OR any DeepSeek output in the last 5 assistant turns printed Chinese. Otherwise DeepSeek
   stays.
3. **No patching the model.** DeepSeek has no language switch and nobody can flip one. The bleed was
   self-inflicted by the thread; a prompt rule loses to the text already on the page. Do not try to
   pin it — route around it. If a provider later ships an output-language lock, re-evaluate the
   cost/benefit before enabling it.
4. **Tie the window yourself.** Do not quote CJK user messages into the chat history. If a quote is
   genuinely needed, treat it as a contaminated window: route that turn to grok-4.7.
5. **English gate.** Everything the chat seat says is in English. A tool result is data in its own
   language; when you use it, re-emit in English. (Enacted 2026-11-13: a Chinese reply is a defect,
   not a preference.)
6. **Read-only.** The router moves nothing. If a measured action is warranted it opens with
   `rebalance_gate.py`, and only <the user> may say GO.
7. **Permanent drift is not a routing problem — change the seat default.** The per-turn router exists for
   *intermittent* windows. When the model emits the wrong language on **every** reply regardless of what the
   window contains, routing each turn only re-decides the same answer at extra cost: set `model.default` to
   the non-mirroring model (provider unchanged), then read `config.yaml` back to confirm the line, and
   restart — env/model changes land only on a fresh gateway. **Verify the target id on the provider's own
   list first** (`curl -s <base_url>/models` and grep the id): a typo'd default is a seat that cannot answer
   at all, which is worse than one answering in the wrong language. A single one-shot completion request is
   not an availability test — transport and auth errors read exactly like "model missing".

**A topic is not a trigger — gate on the WINDOW, not on the subject.** The route keys on CJK content
already in the thread, never on what is being discussed. A sensitive or uncomfortable subject written
in English leaves the cheap model fully in English; a single pasted Chinese line contaminates the
window no matter how mundane the subject. So "run the router when we are about to talk about X" is the
wrong mental model and produces both false routes (benign topics) and missed ones (a quoted line) —
run the gate on every turn and let the window decide.

## How to use it

    # recommendation for a transcript window (pipe-delimited: ROLE | TIME | text)
    tools/model_router.py --transcript window.txt
    # routing state readback
    tools/model_router.py --status
    # test mode
    tools/model_router.py --simulate window.txt

    # one-turn gate for the chat loop (same policy, thin wrapper) — copy from this skill's scripts/
    python3 scripts/router_gate.py < window.txt     # prints `ADOPT: <model>` + `SELECT: {json}`
    python3 scripts/router_gate.py --self-test      # proves clean -> cheap and contaminated -> safe

The gate imports `model_router` from the profile's **`tools/`** directory, not the profile root — 
a gate that puts the root on `sys.path` raises `ModuleNotFoundError` on first use, after the policy
was already reported working. Run `--self-test` once after wiring: it must show the two models
differing, or the gate is decoration.

Emit JSON: {"model": "deepseek-v4.1-flash" | "grok-4.7", "clears_in": N, "score": 0.0-1.0, "reason": "..."}.
Agent runtime: call once per turn, adopt `model`, persist the window + verdict to state/model-router.json
(the --status readback), and alert once on each model change.

## Why we did not patch DeepSeek

One of the cheapest and most measured models in the fleet drifted into Chinese twice. Its language is
not switchable; the contamination is always in our own window. The fix is therefore routing, not
editing: detect the contamination, and send that turn to the model that cannot mirror it.

## Pitfalls

- **Reading repeated identical requests as impatience.** When the same ask arrives two or three times after
  a correct answer, suspect the **language or the transport** before redoing the work: a human who cannot
  read the reply has no way to distinguish it from silence, so they re-send. Check what actually left the
  seat (which language, which channel) before assuming the content was wrong.
- **Fixing the prompt when the model is the variable.** An always-on language rule at the top of the system
  prompt is necessary and **cannot** win against a model that mirrors its context — if the rule is present
  and the output is still wrong, the lever is the model, not another sentence of instruction. Adding a
  second "reply in English" paragraph costs tokens every turn and changes nothing.
- **A config edit is not adoption — re-read the config before saying which model is live.** Rule 7's write is
  only half the loop. A seat's `model.default` change can be overwritten by a fleet-wide rollout minutes later,
  and anything you write afterwards from memory of your own edit (a note, a memory line, a report) becomes an
  invented present-tense fact with no receipt. **Read `model.default` + `provider` + `base_url` and cite the
  config lines** every time you state the live model, and describe a tried-but-reverted model as
  *"tested <model> on <date>, not adopted"* — a test is not a configuration.
- **A fallback provider list is not the model in use.** `fallback_providers` names what the seat may fall back
  TO; quoting an entry from it as the current model reads as precise and is wrong. Only `model.default` answers
  "what is running".

## Library position

Complements the cost-based model routing family (agent-kit/hermes-model-routing, gentech-ops/model-routing),
which decides *which model* a task should use. This skill decides *whether the chosen model is still safe
to use* and routes around silent degradation instead.
