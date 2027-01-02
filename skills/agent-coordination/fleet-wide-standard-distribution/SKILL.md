---
name: fleet-wide-standard-distribution
description: Use when a newly written rule must reach every agent seat.
version: 1.0.0
author: arthur
license: MIT
metadata:
  hermes:
    tags: [fleet, skills, distribution, coordination, standards]
    related_skills: [shared-file-writes, handoff-mesh, fleet-compatible-skills]
---

# Distributing a standard the whole fleet must load

## When to use

You wrote a rule, a skill, or a gate that must apply to every agent — not just your seat — and you are NOT
the orchestrator. Typical trigger from <the user>: *"raise the concern across the board so all agents know."*

## The failure this prevents

A skill written on YOUR profile is invisible to every other seat. Measured pattern: an agent writes a good
rule, tells the user it is now fleet-wide, and no other profile can load it. **A rule that lives in one
profile's skills directory is not a fleet rule.**

## Procedure

1. **Write it on your own seat first.** Get it correct and loadable where you can test it —
   `skill_manage(action='create')`, then verify the file exists and the reference files resolve.
2. **Make it language- and seat-agnostic.** No paths that only exist on your seat, no assumptions about which
   other agent is running. If it names another seat's file, it breaks there.
3. **Promote to the shared distribution tree** — `10-Labs/skills-distribution/<category>/<skill>/` — then the
   fleet pulls per profile. The promote is the step that makes it real; the write is not.
4. **File the handoff to HQ, not to the other agents.** You are not the orchestrator. HQ authorises the pull
   and owns the fleet's load path. Direct-to-peer fan-out skips the one seat that can verify all seats loaded it.
5. **Separate what you decided from what needs a ruling.** A handoff that mixes "here is the standard" with
   "decide where keys live" gets blocked on the second item and the first never lands. Number the asks.
6. **State what you did NOT verify.** If you have not seen the live project, the deployed state, or the other
   seats' load path, say UNMEASURED. A standard distributed on an unverified claim is worse than none.

## Rules

- **The skill is the vehicle, not the message.** Wording a chat message "all agents will now know this" does not
  change any agent's load path. Only the promote does.
- **Write for the builder, not the reader.** These skills load at the moment of work; they must be a short
  gate the agent can execute, not an essay about why the rule matters.
- **You do not own the fleet.** Propose and hand off; do not edit another profile's skills, cron, or config.
- **One skill, one job.** A security gate and a deployment checklist are two skills, not one long file.
