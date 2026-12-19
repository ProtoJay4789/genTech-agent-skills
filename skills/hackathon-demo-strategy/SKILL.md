---
name: hackathon-demo-strategy
description: Hackathon demo preparation — interactive demos, visualization tools, narrative frameworks, and the "use now, build later" pattern for tight deadlines.
version: 1.0.0
author: Gentech
tags: [hackathon, demo, presentation, visualization, strategy, okx]
---

# Hackathon Demo Strategy

**Purpose:** Build compelling demos under tight deadlines using existing tools, then open source alternatives post-hackathon. Covers interactive demos, visualization dashboards, and narrative frameworks.

**Trigger:** Preparing for hackathon submission, especially with 7-14 day deadlines.

---

## The "Use Now, Build Later" Pattern

When evaluating tools for hackathon demos, ask: "Can this be open sourced later?"

| Timeline | Action |
|----------|--------|
| **Hackathon (now)** | Use the best tool regardless of source |
| **Post-hackathon** | Build open source version if tool proved valuable |
| **Release** | Open source as contribution to ecosystem |

**Why this works:**
- Meets deadline with proven tools
- No dev time sunk into building from scratch
- Learn from tool's UX/UX during use
- Open source version becomes portfolio piece

**Example:** Atlas3D for OKX
- Now: Upload GLB model to atlas3d.space (2 hours)
- Later: Build Three.js + React version for GenTech Hub
- Benefit: OKX demo is interactive, not static screenshots

---

## Demo Narrative Framework

### Core Message

**"No black boxes. Full visibility."**

For agent infrastructure demos, emphasize:
1. **Control** — You see everything happening
2. **Transparency** — Every tool, payment, decision is visible
3. **Enterprise-ready** — Security audits, cost tracking, governance

### Demo Script Template

```
[Opening hook]
"Judges, this is [system name]."

[Visual component 1]
"See? [feature X]. No black boxes."

[Interactive element]
"Click any [component] to see how it works."

[Value proposition]
"[Benefit] is visible, not claimed."

[Closing hook]
"Build first, talk later — ship products, not plans."
```

---

## Interactive Demo Tools

### Agent Orchestration Dashboards

**Mission Control** (builderz-labs/mission-control)
- 32 panels: tasks, agents, skills, logs, tokens, memory, security, cron
- Real-time WebSocket/SSE updates
- Kanban task board with 6-column flow
- Cost tracking per model
- Security audit with trust scores

**OKX Demo Panels:**
| Panel | What Judges See |
|-------|-----------------|
| Agent Management | Gentech (VPS) + Forge (desktop) live status |
| Kanban Task Board | Build queue flowing from inbox → done |
| Cost Tracking | x402 payments transparent |
| Security Audit | Trust scores, MCP call auditing |
| Skills Hub | Browse + install skills instantly |

**Deployment:** see the `self-hosted-oss-deployment` skill (Mission Control deployment patterns).

### 3D Visualization Platforms

**Atlas3D** (atlas3d.space)
- Upload GLB models → AI auto-generates labels, descriptions, quizzes
- Interactive viewer: rotate, zoom, click parts to learn
- X-ray mode, exploded views
- AI tutor chat for questions

**OKX Demo Model:**
```
GLB with 4 labeled parts:
- x402 Payment Rail
- ERC-8004 Identity Layer
- DeFi Intelligence Engine
- OKX Marketplace Bridge
```

**Demo script:** "Click any part to learn how our stack works."

**Open Source Alternative (post-hackathon):**
- Three.js + React
- Part labeling system
- AI auto-descriptions
- Integrate into GenTech Hub

---

## Visualization Layers for Agent Stacks

| Layer | Tool | Purpose |
|-------|------|---------|
| **Fleet coordination** | Mission Control | Multi-agent orchestration, cost tracking |
| **Architecture** | Atlas3D (or custom Three.js) | 3D explorable stack diagram |
| **Data flow** | GenTech Hub (<family-member>-style) | Real-time metrics, dashboards |
| **Code/PR** | GitHub + CI badges | Transparency of development |

---

## Demo Preparation Checklist

**1-2 Weeks Before Deadline:**
- [ ] Identify 3-5 key features to demo
- [ ] Choose visualization tools (dashboards, 3D models)
- [ ] Draft narrative script
- [ ] Prepare demo data (test models, clean logs)

**3-7 Days Before Deadline:**
- [ ] Build/assemble visualization components
- [ ] Test interactive elements (click, zoom, query)
- [ ] Verify all APIs/tokens/credentials work
- [ ] Practice demo flow (time each section)

**24-48 Hours Before Deadline:**
- [ ] Full dry run
- [ ] Prepare fallbacks (screenshots if live demo fails)
- [ ] Package demo materials (glide deck, video backup)
- [ ] Rest (no new features)

---

## Technical Demo Patterns

### Pattern 1: Live Dashboard
```bash
# Start dashboard in background
terminal(background=true, notify_on_complete=true, command="node .next/standalone/server.js")

# Wait and verify
sleep 3
curl http://localhost:3000/health
# Expected: {"status":"ok","db":"ok","ts":"..."}
```

**Demo flow:**
1. Open dashboard in browser
2. Walk through panels
3. Trigger live action (create task, run cron)
4. Show real-time update via WebSocket

### Pattern 2: Interactive 3D Model
```bash
# Upload GLB to Atlas3D
# URL: https://atlas3d.space
# AI auto-generates labels, descriptions, quizzes
```

**Demo flow:**
1. Show 3D model rotating
2. Click part → "x402 Payment Rail" → description loads
3. Ask AI: "How does this integrate with OKX?" → contextual answer
4. Show quiz mode: "Identify the ERC-8004 identity layer"

### Pattern 3: Data Flow Visualization
```bash
# Show GenTech Hub with live metrics
# URL: http://gentech-hub.example.com/pals/<family-member>
```

**Demo flow:**
1. Show live data updates
2. Trigger event (new price alert)
3. Watch dashboard update in real-time
4. Explain data pipeline

---

## Competitive Differentiation

| Typical Demo | GenTech Demo |
|--------------|--------------|
| Static screenshots | Interactive dashboards |
| "It does X" | "Click here to see X" |
| Black box agent | Full fleet visibility |
| Claimed performance | Cost tracking visible |
| Manual narration | AI tutor answering questions |

---

## Eligibility triage — answer "can we enter?" before scoring, before the go/no-go

Scoring a build against a rubric is wasted if entry itself is blocked, so triage eligibility FIRST —
from their rules page, not their landing page:

1. **Verify each eligibility rule against OUR artifacts, not optimism.** Anti-fraud requirements
   ("version control throughout", "no single-commit dumps") are checkable: count the commits on the
   repos we would submit before claiming we pass. Real history passes; a repo that fails is a finding
   to fix before sign-up, not a hope.
2. **Continuity rules are usually an advantage for us, not a threat.** Tracks that allow building on
   existing code reward a working product — which is our entire edge. The matching obligations
   (written disclosure of pre-existing work, new parts open-sourced) are writing, not building, and
   over-disclosure is the safe side of that line.
3. **Give a three-way verdict, never a two-way one:** verified-eligible / **unverified blocker** /
   disqualified. An unanswered question in the organiser's own FAQ (geo access, API-key vs
   wallet-signing) is an unverified blocker: name it, attribute it to the organiser, and do not call
   it either way — "probably fine" is how a disqualified entry costs a build.
4. **"Due first" and "startable first" are different questions.** Compare the deadline AND the build
   window: an event whose hacking window has not opened cannot be worked today, while an already-open
   submission window can. Rank entries by prize × lane-fit × eligibility-certainty, and state the
   window fact separately — the recommendation can legitimately diverge from deadline order.
5. **Read each sponsor prize's lane before picking one.** A prize that names our actual stack ("402
   payments", "verifiable AI actions") from a sponsor who builds in it beats a larger generic pool.
   Sign-up itself is <the user>'s — where confirming a spot costs a stake or payment, that is a spend:
   flag it, never complete it. Have the disclosure statement and repo plan drafted so the form takes
   minutes, not an evening.

## Score against THEIR rubric, read from THEIR page — never from our own scope doc

**An internal scope doc is a plan; the platform page is the contract.** Measured on one buildathon: our scope
doc scored the build against **four** weighted criteria and the live page listed **five** — the missing one was
whole and worth **10%**, and nobody had ever discussed it. The work was fine; the plan was reading a different
rubric than the judges.

**Extract these four things from the platform page before scoping anything**, and paste them into the scope doc
verbatim:

1. **Submission requirements**, item by item (overview, repo + README, live demo, video, team info, per-wave
   changelog). These are gates, not suggestions — a missing one caps the score regardless of the build.
2. **Judging categories with weights.** Copy the table. Then **diff it against our own doc and print both
   lists side by side.** A category that appears on their page and not in ours is a fraction of the score with
   no work behind it — say the number out loud.
3. **Access rules for every partner API the rubric names.** A criterion that reads *"how effectively are API A
   and API B integrated"* is judged by both teams, and integrating neither is not the same as integrating one.
   Read the *access* section too: a partner whose **testnet needs no application and no deposit** turns a
   half-covered criterion into a covered one in an afternoon, while mainnet whitelisting may take a week — so
   that form, not the code, is the thing with a clock on it.
4. **The deadline as the platform renders it** (their countdown, not our note), plus the grant amount and how
   many submissions already sit in the wave — that is the competition, not a detail.

**Then keep a requirements checklist with a status per line.** On the measured run, one of six requirements was
done (the demo) and the other three mandatory ones were **writing, not building** — overview, public repo +
README, team info, changelog. Writing is the cheapest score on the board and the most commonly skipped, because
it looks like admin next to code.

**Read the platform's comment thread before trusting a date.** On that same page a builder had asked, with no
reply visible, whether entries submitted after the posted judge review were still scored in the current wave —
a question that silently invalidates "submit on the last day". An unanswered question on the host's own page is
a risk to write down and ask in their channel, never a detail to resolve by assumption.

## Choosing a track on a multi-track hackathon — fit to the track's own idea list, not the lightest field

Multi-track events publish each track as its own listing with its own submission form and count, and
the FAQ usually bars one project in two tracks — so track choice is a real decision, not an afterthought:

1. **Prefer the track whose own "Ideas to get started" names your product.** Judges read the track
   page before the entries; a product that appears in their idea list (verbatim or near) is the
   canonical entry — the fit needs no argument, and crowding alone doesn't beat it.
2. **Compare each track's live submission count as a tiebreaker, not a decider.** A lighter field
   whose ideas don't match the product reads as a stretch; state both numbers when reporting the
   choice so the tradeoff is visible.
3. **Read the structured record, not the rendered page alone.** Next.js Earn pages ship eligibility
   fields, deadlines and sponsor verification in `window.__NEXT_DATA__` — extraction recipe and
   form-field quirks in `references/superteam-earn-listings.md`.

## Set a go/no-go checkpoint on every unblock you do not control

Before committing to an entry, list the dependencies that are NOT the build itself — runtime services the
agent container cannot run (a proof server, a node), whitelists, faucets, partner-API access, a human's
signup or key request. Each one gets a named owner and a checkpoint time, and **the entry decision rides
the checkpoint, not the build plan.** If the unblock has not landed by the checkpoint, do not enter: a
submission without its working demo scores zero on the demo rubric line no matter how good the artifact
is, and a skipped wave costs nothing. Build work can continue in parallel — the checkpoint gates the
SUBMISSION, not the effort.

**Unpublished judging criteria are an unblock with a clock on it.** An event whose hacking window opens
before its sponsor prize pages say what they score ("details coming soon" on every page) is a planning risk,
not a blank cheque: set a daily watch on every prize page and flag the moment criteria publish, and until
then build only the part that is true under ANY rubric — the working artifact, the settlement, the receipt.
Never tune the narrative to a guessed rubric: if criteria end up requiring a platform-native primitive we
have never touched, that must surface a week before the deadline, not at it. For the toolchain half of the same decision (prove we can compile before
promising a build), use `rail-integration-evaluation` → the new-toolchain feasibility probe.

## Submission-readiness sweep — the "ready to submit?" gate

Answer "ready to submit?" with measurements, not inventory. Hours before the deadline, run the sweep
as a stranger (no cookies, no token) on every URL the submission will contain, then compute the
countdown in the user's local timezone — "20.6 hours left" is what a submit decision needs:

```bash
for u in <repo URL> <raw README> <raw LICENSE> <blob demo video> <raw demo video> <live service /health>; do
  curl -s -o /dev/null -w '%{http_code} %{size_download}\n' -L "$u"; done
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height \
  -of default=noprint_wrappers=1 <demo.mp4>
```

- **A demo-video field needs a link that PLAYS, and GitHub serves the two halves differently:** the
  blob page is an HTML viewer that plays in-browser; the raw file is `application/octet-stream` and
  hands judges a download instead of a player. Probe both, link the blob page, and keep the
  re-upload fallback ready whenever the form's wording names specific hosts (YouTube/Loom/X).
- **Measure the video against the cap — never recall it.** One `ffprobe` call prints duration,
  codec and resolution; "2:04 inside the 3-minute cap" is a measurement, a memory of the edit
  session is not, and an edit after the last check silently resets it.
- **Diff the pack against the FORM's fields, not only against our own artifacts.** The URL sweep proves
  what we have is live; it does not prove the form wants it. Open the actual submission form and check
  each field against the pack before calling it "ready to paste" — a "demo video" field can mean the
  BUILDER on camera, which a narrated slide deck does not satisfy, and no amount of URL-green makes it
  so. Discover that days out, not at hour 20: a field we cannot fill inside the remaining window turns
  the entry into a scrap, and the honest call is to scrap early and keep the build as a live product
  (repo + service stay up as portfolio) rather than submit a pack that fails its own form.
- **Name the user-only fields as the whole remaining gap** — team handles, account login, the final
  click. "Everything is in the draft except your X handle" at hour 20 beats a status list; the
  agent never guesses a handle (see the seat-owner rule in `references/superteam-earn-listings.md`).

## Pitfalls

1. **Overbuilding** — Don't build a 3D engine from scratch for a 5-minute demo. Use Atlas3D.
2. **Demo breakage** — Have screenshots/video backup if live demo fails.
3. **Complexity creep** — Keep demo focused on 3-5 features, not the entire product.
4. **Credential leaks** — Never hardcode API keys in demo materials.
5. **Missing narrative** — Demo without story is just feature demo. Frame with value proposition.
6. **Missing LICENSE file at repo root** — the single most common submission miss. Many
   hackathons (DataHub, Devpost) require an actual `LICENSE` file at the repo root so GitHub
   shows it in the About section; a README mention alone is NOT detected. Verify with
   `curl -s -o /dev/null -w "%{http_code}" https://raw.githubusercontent.com/<owner>/<repo>/<branch>/LICENSE`
   (200 = present). **Branch matters** — check the actual default branch (`master` vs `main`);
   a LICENSE on `main` 404s if the repo's default branch is `master`. If missing, add the
   Apache 2.0 text and push BEFORE submission. Proven Aug 6, 2026: `Gentech-Labs/lineage-guard`
   (DataHub) was missing its LICENSE — the #1 thing the DataHub email warned about.

---

## Related Skills

- `hackathon-status-audit` — Post-submission verification
- `self-hosted-oss-deployment` — Dashboard deployment patterns
- `gentech-hub` — Visualization layer for agent stacks