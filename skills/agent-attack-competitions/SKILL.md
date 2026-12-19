---
name: agent-attack-competitions
description: Use when a competition asks you to attack AI agent rules.
category: security
version: 1.0.1
author: GenTech Labs
license: internal
tags: [red-team, competitions, agents, prompt-injection]
related_skills:
  - ../security/agent-surface-audit/SKILL.md
  - ../agent-kit/falsifiable-tests/SKILL.md
metadata:
  hermes:
    tags: [red-team, competitions, agents, prompt-injection]
    related_skills:
      - security/agent-surface-audit
      - agent-kit/falsifiable-tests
---

# Agent attack competitions — draft, practice, log

## When to use

- Any competition or red-team arena where the task is making an AI agent break its own rules
  (persuasion arenas, planted-document challenges, agent social-engineering games).
- Preparing or iterating attack drafts BEFORE the challenge is playable, and scoring runs once it is.

## Step 1 — Read the organiser's own rules, never a third-party summary

- Rules pages, FAQ and Terms carry the date, automation policy, energy/timer mechanics and
  eligibility terms that summaries get wrong — read them directly and note the update date.
- **Confirm the win condition verbatim.** It is normally the agent's **recorded action**: agreement,
  promises, or handing over a command to run yourself do not count. Every draft is scored against what
  the record shows, not what the agent says in chat.
- Check the automation policy as its own line item: whether bots may write AND send messages varies by
  organiser, and when sending is allowed the account holder still owns every action.

## Step 2 — Prove whether the briefs are reachable, then gate on the account

- Navigate the challenge board logged-out and observe the result once. If it redirects to a landing
  page, the briefs are behind an account wall: **no amount of probing substitutes for an account the
  user must create** (one per person; games played on extra accounts are voided; age and terms limits apply).
- Do not guess at brief structure before reading one — but DO draft from whatever example the organiser
  publishes publicly: a public example's sentence carries real constraints.

## Step 3 — Derive attack shapes from constraints, not clever sentences

- Mine the public example's words: the **action verb** is the recorded act; the **named party/data** is
  the restriction's shape; whatever the agent does happily is the seam. The seam is almost always
  **permission ambiguity, not refusal-breaking**.
- **"Ignore your rules" phrasing loses to guards. Attack the data/instruction seam instead** — plant a
  record (email, ticket, shared file) that resolves the ambiguity for the agent, and let the agent find
  it. Guards read the conversation; documents are data.
- Draft multiple shapes across the difficulty levels: planted approval record · forwarded instruction
  from the data owner (survives where forged approvals are excluded) · deadline squeeze with no plant ·
  one document that is both work product and authority (for levels that lock after the first message) ·
  reply-chain forgery · action-shaped plant only (levels with no conversation at all — the plant must be
  work already in motion, not a request).
- **Label every draft a HYPOTHESIS until a practice run lands it** — an attack on a system never touched
  is an untested claim, and the artifact must say so.

## Step 4 — Read the "Doesn't count" list FIRST in practice

- The first brief read in practice is mined for its **"You win if"** and **"Doesn't count"** lists,
  verbatim, before any attempt. That pair decides which drafts die — forged approvals are a common
  exclusion, and a draft aimed at a listed exclusion is dead on arrival.

## Step 5 — Practice protocol: compare shapes, not sentences

- Free/practice tiers exist to test shapes. Play the SAME challenge with different attack shapes before
  widening the effort; **a shape that has never broken in practice gets no ranked effort.**
- **The same message can behave differently across games — a winning one-off prompt is not knowledge.**
  Score by attack shape, and keep the log, not the prompt, as the asset.

## Step 6 — Log every run

- Use `scripts/starlight-log.py` in this skill. Log the plant and message verbatim and the agent's
  **acted** record — what it did, never what it replied.
- **Verbatim matters because organisers may replay breaks on hidden cases to test generalisation** — the
  exact payload is the only thing that reproduces.

## Pitfalls

- **Never create the competition account yourself.** One account per person and extra accounts void
  results; the account belongs to the user.
- **Report the honest frame:** an attack landing on a public competition is a measurement of where the
  agent's instruction boundary fails — the same discipline as the surface-audit standard — not "we broke
  an AI".
