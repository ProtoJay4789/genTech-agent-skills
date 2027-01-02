---
name: cloudflare-zone-prune
license: MIT
description: "Use when a zone audit is followed by a green-lit delete set."
metadata:
  hermes:
    tags: [cloudflare, dns, prune, verification]
version: 1.0.0
author: Gentech HQ
---

# Cloudflare zone prune

## When to use

A zone audit has produced a named delete set and the owner has green-lit it.

The expensive mistake is treating a green light as permission to stop verifying. A green light names WHAT may
gap; it does not make the delete self-verifying. The verification sequence is the work.

## Always-on rules

- **Write the pre-delete record FIRST.** Before deleting anything, write a durable record holding every id,
  type, content and proxied flag, with the one-line restore call for each. A DNS record is only
  restorable if its content was written down before it was deleted.
- **Prove write capability with a throwaway record before deleting anything.** Create a disposable TXT,
  read it back from the collection, delete it, read back absent. `success: true` on a probe delete does not
  prove capability on the collection you are about to prune.
- **Delete one, re-count, then the rest.** Re-read the DNS record list after each batch. Assert the total
  dropped by exactly the number deleted and none of the deleted names remain.
- **Re-probe each deleted hostname from the edge after the deletes.** A proxied record whose DNS entry is
  gone should return `no-resolve`/NXDOMAIN. If it still answers, something else is serving it and the prune
  is incomplete — the goal is that the 404 is *gone*, not merely *moved* somewhere else.
- **Grep every referencing surface for the deleted names after the deletes.** Include vault docs, skill
  files and scripts, not just the page that mentioned the hostname. Zero surviving references is a finding
  to state, not an assumption to skip.
- **Re-measure instead of re-asking.** A hostname already covered by an earlier owner decision does not need
  that decision re-confirmed; re-check the record before flagging it as "needs approval".
- **A root-route gap is not a dead service.** A Worker that errors on `/` but answers `200` on `/health` is
  alive and missing a route pattern, not missing a deployment. Read the body on every path before declaring
  a hostname dead.
- **The orphan count is (scripts − routed), recomputed today.** It is not the last audit's number carried
  forward; the estate grows between audits.
- **Orphan scripts (deployed, unrouted) are preserve-by-default.** Each may be the only copy of its code;
  name them in the record and keep them until content-checked or explicitly approved.

## References

- `cloudflare-zone-operations` (the parent skill) — its `references/zone-record-audit.md` carries the audit
  buckets, the two safety checks, and the capability probe pattern this prune relies on.
- `references/prune-execution.md` — the full sequence, including the delete-one-then-batch step and the
  post-delete edge re-probe.
