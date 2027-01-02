---
name: model-sunset-watch
description: "Use when a model retires, or to track which models the fleet depends on are dying."
version: 1.0.0
author: gentech
tags: [models, providers, retirement, monitoring, dependencies]
---

# Model sunset watch — know what you lean on before it disappears

**<the user>, 2026-12-22:** *"Any other models we use marked for sunsetting? Is there a way to track this?"*

**We answered the `kimi-k2.7-code` retirement by hand, after it was announced. That is a habit, not a system.**

## The problem this solves

A model we depend on can retire with two weeks' notice, and nothing in the fleet noticed. Worse: the reference
that breaks is usually not the main model — it is one rung of an auditor ladder, or an auxiliary service, or a
cron pin somebody set months ago.

## The three facts, kept apart

```
DECLARED   is the model still in the provider catalogue we hold?     ← a fact about OUR config
ALIVE      does one cheap one-shot actually answer?                   ← a fact about the rail today
SAYING     what did the provider reply when it did not?               ← the notice, verbatim
```

**Conflating them is how a monitor lies.** A model missing from the catalogue but answering is config drift, not a
death. A model that answers yesterday and returns `free period has ended` today is a sunset you can date.

## Use it

```bash
python3 profiles/<seat>/scripts/model-sunset-watch.py            # speaks only on change
python3 profiles/<seat>/scripts/model-sunset-watch.py --always   # full table
python3 profiles/<seat>/scripts/model-sunset-watch.py --json
```

**It reads the dependency list from the files themselves** — `model.default`, every `fallback_providers` entry with
its own provider, every `auxiliary.<service>.model`, every model pinned on any seat's cron job, and the Sr auditor
ladder. **No hand-written registry to rot.**

State lives in `cache/model-sunset-state.json`; a first run is a baseline, not news.

## What a death means, in order

1. **Find every reference** — a dead model is never "the rail's fault" until you have grepped our own tree.
2. **Replace the reference, not the feeling.** A ladder rung → next rung. A cron pin → the measured replacement.
   An aux service → a model that answers twice in a row (see the empty-reply trap below).
3. **Re-run the watch** until the table shows zero dead.

## After pruning: prove the chain still resolves

A prune, a replacement, or a state-file edit is not the finish — run the end-to-end chain test it feeds:

```bash
python3 profiles/gentech/scripts/chain-test.py    # primary one-shot + every fallback rung in live order
```

It reports rungs as alive / unmeasured / **refused-policy**. ⛔ A `refused-policy` rung is not "clean from the
watch's view" — a model the policy refuses would leak prompts under terms this fleet explicitly refused, *if the rail
ever walked that far*. Catch it here, remove it from the chain by config edit, and re-run the test. This caught one
live leak the state table alone called merely "present".

## The traps this file was written from

- **Probing everything on one provider invents deaths.** The first version hardcoded `ollama-cloud` and reported
  four "dead" models — three live elsewhere, one was never on that rail. **Read the provider per model**, and give
  "not offered by this rail" its own state.
- **A model can look healthy and be useless.** `glm-5.3` returned an empty string on one of two coding probes. **An
  intermittent empty reply in an auxiliary service is a silent failure** — probe twice before trusting a "pass".
- **Toy tests do not discriminate.** Every candidate scored 4/4 on a merge-intervals task. **Use a real defect from
  your own tree**; that is what separated the models.

## Retiring a rung early is correct

If a rung retires on a known date, **remove it before that date**, not on the day it 404s: ladders are read at
audit time, so a dead rung becomes one failed request inside a money-code review. Measure first that the ladder
still resolves deep enough, then cut.
