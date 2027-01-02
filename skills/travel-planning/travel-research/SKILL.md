---
name: travel-research
description: Systematic travel research — flight routing, multi-country options, budget breakdowns, visa requirements, employment constraints, and timing considerations. Covers solo, couple, and group travel.
category: travel-planning
version: 1.2.0
author: GenTech
tags: [travel, flight-research, budget, multi-country, visa, timing, employment-constraints, peak-season]
---

# Travel Research — Trip Planning

**Purpose:** Systematic research for travel, including flight routing, multi-country options, budget breakdowns, visa requirements, employment constraints, and timing considerations.

---

## When to Use

- **Solo trip planning** (<the user> or other solo travelers)
- **Multi-country routes** (Philippines → Cambodia, Thailand → Laos, etc.)
- **Budget optimization** (base trip vs add-on options)
- **Visa and logistics research**
- **Weather and timing considerations**

---

## Core Philosophy: Traveler-First Constraints

**The first question is who is traveling, not where.** Solo, couple, and group trips optimize differently:
- **Solo:** most flexible, lowest per-person cost, can decide mid-trip
- **Couple/group:** coordination cost, shared lodging economy, companion constraints (PTO alignment, interests, relationship to travelers already in records)
- **Employment-constrained:** a job's peak season, blackout dates, or conversion timeline can override price and weather

**Research priorities, in order:**
1. **Hard constraints:** employment blackouts, visa windows, companion availability
2. **Cost optimization:** day-of-week, seasonality, base trip vs add-ons
3. **Usable time:** travel duration, jet lag, time-zone flip, calendar days vs on-the-ground days
4. **Flexibility:** routes that allow mid-trip changes
5. **Safety and logistics:** visas, transport, weather, health

---

## Trip Research Workflow

### Step 0: Audit Existing Trip Data and Its Data Path

Before changing any trip record, find where the **live source** is and what surfaces are generated from it.

```bash
# 1. Find the source file in the vault
grep -R "<destination>" ${VAULT_DIR}/Travel/ --include="*.json" -l

# 2. Find any generator / cron that rebuilds the public feed
grep -R "travel.*\.json\|build-travel" ${PROFILE_DIR}/cron/ ${PROFILE_DIR}/scripts/ -l

# 3. Check whether repo / webroot copies are stale mirrors
md5sum ${VAULT_DIR}/Travel/travel-*.json \
      (GitHub repo, not on this host: gentechlabs.github.io/)Travel/travel-*.json \
      /var/www/gentechlabs/Travel/travel-*.json 2>/dev/null
```

**Rule:** edit the source the generator reads, then re-run the generator. Hand-editing a generated file (e.g. `travel-live.json`) is silently erased at the next cron run.

**Rule:** verify the public surface by reading the **served bytes**, not the local file. `curl` the live URL and check the value there.

**Rule: the trip JSON exists in more than one place, and the copies drift.** Measured: the consolidation left
`Travel/travel-<the user>.json` and `00-HQ/01-Travel/travel-<the user>.json` both present and **different**, while the
dashboard fetches `Travel/…` and the routing index names `00-HQ/01-Travel/…` as canonical. So `diff` the copies
before editing, `grep` the dashboard/generator for which path it actually fetches, and then write the same bytes
to both (backing up each). Editing one copy is how a plan silently reverts in the UI an hour later.

**Rule: retire a superseded plan, do not delete it.** Rename the old note to `_RETIRED-<slug>.md` with a
SUPERSEDED header naming the replacement and the one measured fact that killed it, and keep the booking refs /
leave-window maths that are still true. Deleting it loses the evidence; leaving it in place invites the next
agent to plan from a dead itinerary. Then add the live plan to the routing index in the same pass — an
unindexed plan is one the next session routes past.

### Step 1: Define Trip Parameters

**What to ask:**
- Origin (e.g., CVG, SFO, LAX)
- Primary destination (e.g., Manila, Philippines)
- Duration (calendar days, not "trip length" marketing)
- Traveler status (solo vs couple vs group; if couple, name the companion and update records)
- Budget range
- Timing (season, weather preferences)
- **Employment constraints:** PTO blackout dates, peak season, conversion timelines, mandatory overtime

**Example:**
```
<the user>: Solo trip, CVG → Angeles City (8 days) + Cambodia (4 days), Aug/Sep 2026, budget $2,000
```

---

### Step 2: Research Flight Routing and Day-of-Week Fare

**What to research:**
- Direct vs connecting flights
- Open-jaw vs round-trip options
- **<the user> books one-way legs, not round trips** — he accepts roughly $50–100 more in total because splitting the journey suits him; price each direction separately by default, and surface airline-wallet / credit-card-combo savings when you quote (he pays with points and wallet credits)
- Airport proximity to destination (e.g. Clark/CRK is 2–3 hours from Manila by road; traffic can stretch it)
- Multi-country routing (if applicable)
- **Day-of-week effect on international fares**

**Sources:**
- **GenTech Travels engine** (ours: `travel.gentechlabs.net`, LetsFG-backed) — try FIRST. `GET /api/search?origin=CVG&destination=BKK&date=YYYY-MM-DD` returns ranked offers; `GET /api/tools` lists its 26 MCP tools (`search_flights`, `watch_price`, `check_price`, `find_deals`, `book_from_link`, `get_traveller_profile`, `add_preference`…); `GET /api/trip` = the plan it renders. Credential: `shared-secrets/letsfg-token.json`.
- **LetsFG MCP called directly** (no plugin, no worker route): `references/letsfg-mcp-direct.md` —
  refresh-token → bearer → JSON-RPC at letsfg.co/mcp, plus price-watch mechanics (`watching_until` is
  shorter than you think; watches are pull-based and need a scheduled caller).
- Google Flights
- Airline websites
- Travel forums (Reddit r/solotravel, TripAdvisor)

**Day-of-week is a HYPOTHESIS per route — probe the adjacent dates, never apply a rule.**
Generic guidance ("Tuesday or Thursday is cheapest") is a population average, and a single-carrier one-way
long-haul fare routinely violates it: the same itinerary measured one day apart can differ by 2–3x, and which
day is cheap moves with the carrier and the season. Measured on one route, the Thursday fare was ~3x the
Tuesday on identical routing; on another route the Thursday was the cheap one. **So quote a date and its
observed price, never a weekday rule** — search the target date plus the Tuesday and Wednesday either side,
and report the spread you actually saw.

### Step 2a: Price it fast — and price the alternate gateway

When no flight API is wired (a search token answering `unauthorized` is a credential state, not a fact about
the market), Google Flights answers a plain query URL and its offers can be read as text:

```
https://www.google.com/travel/flights?q=Flights%20one%20way%20from%20CVG%20to%20MNL%20on%202027-02-07&curr=USD&hl=en
```

Load it, take `document.body.innerText`, and slice from `Search results` — each offer prints price, total
duration, stops, carriers and connecting airports in that order, which is exactly the table you need.

- **A shared `/travel/flights/s/<id>` link is a BOOKING page, not a search.** It names the sellers (and that
  is its value — "who am I actually buying from"), but it tells you nothing about whether that is the
  cheapest date. Read the seller off it, then run a fresh query for price.
- **When the shared link's page will not load, the link itself still carries the itinerary.** A
  `/travel/flights/s/<id>` URL embeds routing, dates, flight numbers and fare in its own parameters — decode
  those before declaring the page unreachable, and treat any price baked into the link or its page as a
  stale quote to re-verify live, never as the current fare.
- **Collect what you have if the endpoint starts throttling.** After several consecutive searches it can
  return an empty result block; that is a rate state, not "no flights". Re-run the remaining dates after a
  pause and say which dates you did not reach.

**Always price the alternate gateway before booking a secondary airport.** Secondary airports look
convenient and are frequently served by one punishing routing. Measured on the same trip: the secondary
gateway was ~2x the capital's airport price and ~2.5x the elapsed time (60h, two long connections), while the
ground transfer between them was a few dollars and three hours. Compare **`origin → secondary`** against
**`origin → capital + ground leg`** as two complete trips — price AND door-to-door hours — and recommend the
whole journey, not the airport.

**An airline credit or voucher is only redeemable where the airline holds the booking.** A refund credit in
particular usually cannot be attached to an aggregator/OTA listing of the same flight, so price that leg on
the carrier's own site. And read the fare class behind a cheap number before recommending it — the cheapest
international fare bucket is often change-forbidden, which is a strange thing to buy immediately after a
refund taught everyone what flexibility costs.

### Step 2b: The traveler's own saved-places list is an intent document

When the traveler shares a Google Maps list (`maps.app.goo.gl/…` resolving to `…/placelists/list/<id>`), read it
as a statement of intent, not as a to-do list:

- **The list pane is virtualised — a scripted browser materialises only the first screenful.** Measured: a list
  titled "70 places" yielded **25** entries, and ~25 scroll / click / wheel attempts plus three URL variants all
  returned the same 25. **Do not present a partial capture as the list.** Ask for a **KML export** (Maps app →
  the list → ⋮ → export) or a Google **Takeout → Maps** JSON, both of which parse directly, and say how many of
  the total you actually hold.
- **Read the composition.** The ratio of food / nightlife / attractions / logistics tells you what the trip is
  for — a list that is six bars, three massage venues and one attraction is a *where-to-be* trip, not a
  sightseeing one, and the itinerary should be built accordingly.
- **A district appearing twice is a base clue.** A transit point and a venue in the same neighbourhood is the
  traveler telling you where they intend to sleep, before they have said it.
- **Check each entry's live status.** A saved venue marked *Permanently closed* will send the traveler to a
  shuttered door; flag them for pruning rather than quietly carrying them forward.

**Ground transfers are a first-class line item, with a payment method and a boarding point.** The airport-to-city
bus is often a few dollars, **cash only**, departing from a named bay at a named terminal, on a published
pattern that is not a timetable guarantee. Hand those three facts over *before* the flight, not at the kerb — and
allow a buffer if the traveler connects to another flight the same day.

**What to document:**
| Route | Duration | Stops | Cost | Airlines | Notes |
|-------|----------|-------|------|----------|-------|
| CVG → MNL | 19–21h | 1–2 | $1,225–1,314 | United, etc. | Add MNL → CRK road time if going to Angeles City |
| MNL → CRK | 2–3h road | 0 | $20–60 | Bus/van/Grab | Traffic-sensitive |
| MNL → PNH | 3h | 0 | $80–150 | Cebu Pacific, AirAsia | Daily flights |

---

### Step 3: Research Multi-Country Options

**When traveler wants add-ons:**

**Key questions:**
- Can you reach second destination from primary?
- What's the routing? (direct, via hub, train, bus)
- How much does it cost? (flight vs ground transport)
- Visa requirements for second country?

**Example: Angeles City → Cambodia**

| Option | Route | Duration | Cost | Pros | Cons |
|--------|-------|----------|------|------|------|
| **Phnom Penh** | CRK → MNL → PNH | 4h 45min | $240-280 | Cheaper, capital city | Less iconic |
| **Siem Reap** | CRK → MNL → REP | 5h 15min | $260-340 | Angkor Wat | More expensive |

---

### Step 4: Break Down Budget

**Base trip vs add-on structure:**

**Base trip (primary destination):**
| Category | Cost |
|----------|------|
| Flights (round-trip) | $800-1,100 |
| Hotels (8 nights) | $120-200 |
| Food & drinks (8 days) | $80-120 |
| Transport (local) | $40-60 |
| **Base subtotal** | **$1,040-1,480** |

**Add-on (secondary destination):**
| Option | Flights | Hotels | Food | Tours | Total |
|--------|---------|--------|------|-------|-------|
| Phnom Penh (4 days) | $240-280 | $60-120 | $32-48 | $40-60 | $372-508 |
| Siem Reap (4 days) | $260-340 | $80-160 | $40-60 | $60-100 | $440-660 |

**Total options:**
- Base only: $1,040-1,480
- Base + Phnom Penh: $1,412-1,988
- Base + Siem Reap: $1,480-2,140

---

### Step 3: Research Employment and Calendar Constraints

**Employment constraints can override price and weather.** Ask explicitly:
- Are there PTO blackout dates?
- Is there a peak season with mandatory overtime?
- Are there conversion, review, or training windows that must be cleared?
- Does "already approved PTO survives blackout" apply?

**How to treat conflicting sources:** record every claim rather than picking one. If operators say "Nov 15 – Dec 31" and a 2026 alert says "Nov 28 – Dec 24," state both and flag the risk window as the union (earliest start to latest end).

**Key distinction:** "I don't care about holiday pay" ≠ "I can be absent during peak." Pay is a money choice; attendance policy is a job-risk choice. Keep them separate in the recommendation.

### Step 4: Compute Usable Days, Not Calendar Days

Long-haul travel consumes days on both ends. Report usable time honestly.

| Calendar days | CVG ↔ Manila round trip (~50h door-to-door) | Jet lag (~2 days inverted) | Approx usable days |
|---------------|-----------------------------------------------|----------------------------|--------------------|
| 7             | 2 days lost                                   | 2 days slow                | ~3                 |
| 8             | 2 days lost                                   | 2 days slow                | ~4                 |
| 10            | 2 days lost                                   | 2 days slow                | ~6                 |
| 14            | 2 days lost                                   | 2 days slow                | ~10                |

**Rule:** state the usable-days estimate before booking, so the traveler chooses the duration with the right expectation.

### Step 5: Research Visas and Logistics

**Visa research:**
- **Destination:** What's required?
  - Visa on arrival? ($, duration, photos needed)
  - E-visa? (apply online, processing time)
  - No visa? (passport validity only)
- **US citizens:** 30-day visa-free common in SE Asia
- **Other passports:** Check requirements

**Example: Cambodia**
- Visa on arrival: $30 USD
- Duration: 30 days
- Required: Passport photo, USD cash
- Alternative: E-visa (apply online, faster processing)

**Onward-travel proof is a document, not a detail — and on a multi-leg build it is a LATER LEG that must be
booked EARLY.** Immigration and, more often, the check-in desk at the origin will refuse a one-way arrival
without evidence of onward travel (or a return). So on a three- or four-leg build, the leg that *proves exit*
is load-bearing for the leg that *enters*: a one-way into the Philippines needs the onward sector out of it, and
a one-way into Thailand needs the sector that leaves Thailand. Check the pairing when the itinerary is drawn,
not at the airport — the constraint rarely shows up in a fare search and never shows up in a price comparison.

**Logistics:**
- Airport to city transport (taxi, train, bus)
- Local transportation (Grab, tuk-tuk, transit)
- Safety considerations for the traveler profile
- **Time-zone flip:** note the direction and duration of inversion

---

### Step 6: Research Weather and Timing

**Seasonal factors:**
- **Rainy season:** Philippines/Cambodia (May-Oct) — cheaper, but expect rain
- **Dry season:** Philippines/Cambodia (Nov-Apr) — expensive, better weather
- **Peak season:** December/January — most expensive, crowded

**Weather research:**
| Month | Rainfall | Temp | Typhoon Risk | Crowds | Price |
|-------|----------|------|--------------|--------|-------|
| June | Moderate | 27-32°C | Low-Moderate | Moderate | High |
| July | Heavy | 26-31°C | Moderate | Moderate-High | High |
| August | Heavy | 26-31°C | Moderate-High | Moderate | Medium |
| **September** | Moderate-Heavy | 26-31°C | Moderate | Low | **Low** ⭐ |
| **November** | Low-Moderate | 26-31°C | Low | Moderate | Medium-High |

**Recommendation:** September is cheapest (30-45% less than June/July) but rainy. Travelers can work around rain (indoor activities, museums, malls). November begins the dry season but sits near peak-season pricing and employment blackout windows in US retail/logistics.

---

### Step 7: Create Decision Framework

**Option A: Base only**
- ✅ Lower cost ($1,040-1,480)
- ✅ More time in primary destination
- ✅ Simpler logistics
- ❌ Less variety

**Option B: Base + Cheapest add-on**
- ✅ More variety
- ✅ Still reasonable cost ($1,412-1,988)
- ✅ Capital city experience (Phnom Penh)
- ❌ More travel time

**Option C: Base + Premium add-on**
- ✅ Bucket list item (Angkor Wat)
- ✅ Iconic experience
- ❌ Higher cost ($1,480-2,140)
- ❌ More travel time

**Option D: Shorter window before peak**
- ✅ Avoids employment blackout / MET risk
- ✅ Still visits the destination
- ❌ Less time on the ground

When the trip is employment-constrained, **Option D may be the best Option A**. Lead with the calendar constraint, then optimize price within the safe window.

---

## Trip Documentation

### File Structure

```
${VAULT_DIR}/HQ/01-Travel/
├── Philippines/
│   ├── 2026-Solo-Trip-Angeles-City-Cambodia.md (full plan)
│   └── 2026-Birthday-Trip-Pampanga.md (updated status)
```

### Trip Plan Template

**Header:**
```markdown
---
type: trip
title: "Solo Trip — Destination"
status: planning
dates: "Aug/Sep 2026"
origin: CVG
tags: [travel, solo, philippines, cambodia]
updated: 2026-07-07
---
```

**Sections:**
1. Trip overview (origin, destination, duration, traveler status)
2. Proposed itinerary (day-by-day)
3. Flight research (routing, costs, airlines)
4. Budget breakdown (base + add-ons)
5. Logistics (transport, visa, safety)
6. Weather and timing (seasonal factors)
7. Recommendations (options, trade-offs)
8. Next steps (decisions needed, booking actions)

---

## Theme Park Ticket Research

**When the user asks about theme park tickets** (Universal Orlando, Disney, etc.), follow this workflow:

### Step 1: Identify the Deal

The **Buy 3 Get 2 Free** promo is the standard Universal Orlando deal in 2026:
- Buy a 3-Day Park-to-Park ticket → get 2 days FREE = 5 days total
- Covers: Epic Universe, Universal Studios Florida, Islands of Adventure
- Park-to-park = hop between all parks same day
- Valid through December 16, 2026
- Blockout dates: July 1-6, Oct 9-12, Nov 18-28

### Step 2: Check Discount Resellers

**Undercover Tourist** (undercovertourist.com) is the best discount reseller:
- Usually $20-30 cheaper per ticket than gate price
- E-ticket delivery, go straight to gate
- Calendar shows per-day pricing (varies by date)
- August pricing typically $75-85/day per person for the 3-Day Park-to-Park + 2 Free deal

### Step 3: Present Options Clearly

| Option | What You Get | Estimated Cost |
|--------|-------------|---------------|
| **3-Day Park-to-Park + 2 Free** | 5 days, 3 parks, park-to-park | ~$225-255/person total |
| **Add Volcano Bay** | Water park upgrade | Higher, check site |
| **Bundle with hotel** | Save up to $300 on package | Varies |
| **Universal direct** | Same deal, slightly higher | ~$260-300/person |

### Step 4: Check Blockout Dates

The promo has specific blockout dates where first visit is NOT valid:
- July 1-6, 2026
- October 9-12, 2026
- November 18-28, 2026

### Step 5: Use Browser for Calendar Pricing

The Undercover Tourist site uses a dynamic calendar widget. To get exact August pricing:
1. Navigate to the ticket page
2. Dismiss any popup
3. Click the right arrow (>) next to the month name to advance to the desired month
4. Read the per-day prices from the calendar buttons

**Pitfall:** The browser may struggle with the calendar navigation. If clicking the right arrow doesn't advance the month, try clicking it multiple times or use browser_vision to confirm the current month.

**Pitfall — Cloudflare blocking:** Undercover Tourist uses Cloudflare bot detection. The browser may get stuck on a "Just a moment..." / "Performing security verification" page. When this happens:
- The site is effectively blocked — no amount of retrying will get through
- Do NOT keep retrying the same URL — it will keep hitting Cloudflare
- Fall back to search result snippets for pricing (Google shows "from $X" in search results)
- Try Universal's own ticket store as an alternative (though it may also error)
- Present the "from" price as an estimate and note that exact pricing requires visiting the site directly
- Provide the direct link so the user can check themselves

### Step 6: Quote as Estimates

Always present ticket prices as **estimates** — the calendar shows per-day prices that vary, and final checkout may include tax. Use "~$X" or "estimated $X-XX" language.

**CRITICAL — "Starting from" is NOT the price for your dates:**
The "from $X" price shown on search results and product pages is the cheapest possible date (usually a Tuesday in September or off-peak). Peak dates like August 1st can be **$80-100+ more** than the "from" price. Always:
- Quote the "from" price as a range: "starting from ~$X, but August 1st will likely be higher"
- If you can't get the exact calendar price (blocked by Cloudflare, etc.), say: "I can only see the starting price of ~$X — the actual August 1st price will be higher. Here's the link to check yourself."
- Never say "it costs $X" based on the starting price alone — the user will see a different number at checkout and lose trust

### What Happened

**Context change:**
- User: "Kristell is no longer in the group. We've broken up. This is going to change the trip drastically."
- Original plan: Couple trip to Philippines (Makati/BGC)
- New plan: Solo trip to Angeles City (8 days) + Cambodia (4 days)

**Research completed:**
1. **Flight routing:** CVG → CRK (Clark Airport, literally in Angeles City)
2. **Multi-country option:** CRK → MNL → Cambodia (no direct flights, must route via Manila)
3. **Budget breakdown:** Base ($1,040-1,480) + Cambodia add-on ($372-660)
4. **Visa research:** Cambodia visa on arrival ($30 USD, 30 days)
5. **Weather timing:** September is cheapest (30-45% less) but rainy
6. **Decision framework:** Phnom Penh (cheaper) vs Siem Reap (Angkor Wat, bucket list)

### Key Learnings

**Solo trip planning:**
- Solo = more flexibility (can decide on Cambodia option while in Angeles City)
- Solo = lower costs (one person, not two)
- Solo = no coordination needed (book when ready)

**Multi-country routing:**
- Angeles City → Cambodia requires Manila layover (CRK → MNL → PNH/REP)
- No direct flights to Cambodia from Clark Airport
- Total travel time: 4h 45min - 6h 45min each way

**Budget structure:**
- Base trip vs add-on options help traveler see trade-offs
- Solo traveler can decide mid-trip (book Cambodia hotel from Angeles City)

**Visa research:**
- Cambodia visa on arrival is easy ($30 USD, passport photo, cash)
- No e-visa needed for US citizens

**Weather timing:**
- September is cheapest but rainy (monsoon season)
- Rain is usually brief (1-2 hours), mornings often clear
- Pack waterproof gear, plan indoor activities

### Files Created

- `HQ/01-Travel/Philippines/2026-Solo-Trip-Angeles-City-Cambodia.md` — Full plan
- `HQ/01-Travel/Philippines/2026-Birthday-Trip-Pampanga.md` — Updated status (solo, not couple)

---

## Pitfalls

### Pitfall 1: Not Confirming Solo Traveler Status

**Symptom:** Research assumes couple travel, then traveler status changes.

**Impact:** Wrong budget (double costs), wrong logistics (2 people vs 1), wrong recommendations.

**Fix:** **Always ask:** "Solo, couple, or group?" before starting research.

**Session 2026-07-07 example:**
- Original research: Couple trip to Makati/BGC
- User update: "Kristell is no longer in the group. Solo trip."
- Fix: Re-plan for solo traveler, adjust budget, change destination to Angeles City + Cambodia

---

### Pitfall 2: Assuming Direct Flights Between Secondary Destinations

**Symptom:** Assume CRK → Cambodia has direct flights.

**Impact:** Wrong travel time, wrong cost, wrong logistics.

**Fix:** **Always research multi-country routing:**
- Check if direct flights exist
- If not, identify hub cities (Manila, Bangkok, Singapore)
- Calculate total travel time (layovers included)
- Factor layover costs (meals, airport waiting)

**Session 2026-07-07 example:**
- Assumption: Angeles City → Cambodia direct
- Reality: CRK → MNL (45min) + MNL layover (1-3h) + MNL → Cambodia (3h) = 4h 45min - 6h 45min total
- Fix: Document full routing, including layovers

---

### Pitfall 3: Not Separating Base Trip from Add-ons

**Symptom:** Present single cost for entire trip (e.g., "$1,500 for Angeles City + Cambodia").

**Impact:** Traveler can't see trade-offs, can't decide mid-trip.

**Fix:** **Break down budget:**
- Base trip cost (primary destination)
- Add-on costs (secondary destinations)
- Total for each option
- This shows: "I can do base only ($1,040-1,480) and decide on Cambodia later"

**Session 2026-07-07 example:**
- Good: Base ($1,040-1,480) + Phnom Penh ($372-508) = $1,412-1,988 total
- Bad: "$1,988 for Angeles City + Cambodia" (no breakdown)

---

### Pitfall 4: Not Researching Visa Requirements

**Symptom:** Assume visa-free or visa on arrival without checking.

**Impact:** Traveler denied entry, stranded at border, forced to return.

**Fix:** **Always research:**
- Visa requirements (free, on arrival, e-visa, embassy)
- Cost ($ USD, local currency)
- Duration (30 days, 60 days, etc.)
- Requirements (photos, cash onward ticket, proof of funds)
- Processing time (e-visa: 3-5 days vs on arrival: immediate)

**Session 2026-07-07 example:**
- Good: Cambodia visa on arrival ($30 USD, passport photo, cash)
- Would be bad: Assume free entry (wrong for some passports)

---

### Pitfall 5: Not Considering Weather and Timing

**Symptom:** Recommend cheapest month without considering weather.

**Impact:** Traveler arrives during monsoon, experiences constant rain, disappointed.

**Fix:** **Research seasonal factors:**
- Rainfall (mm/month, patterns)
- Temperature (average, humidity)
- Typhoon/hurricane risk
- Crowds (peak vs off-peak)
- Price (how much cheaper off-peak)
- **Trade-offs:** "September is 30% cheaper but rainy — can you work around rain?"

**Session 2026-07-07 example:**
- September is cheapest (30-45% less) but rainy season
- Recommendation: "Pack waterproof gear, plan indoor activities (museums, malls)"
- Silver lining: Rains are intense but brief (1-2 hours), mornings often clear

---

### Pitfall 6: Not Providing Decision Framework

**Symptom:** Present options without helping traveler choose.

**Impact:** Traveler overwhelmed, delays decision, no clarity.

**Fix:** **Create decision framework:**
- Option A vs Option B vs Option C
- Pros and cons for each
- Total cost for each
- Trade-offs (cost vs experience vs time)

**Session 2026-07-07 example:**
- Option A: Base only (cheaper, simpler)
- Option B: Base + Phnom Penh (more variety, still reasonable cost)
- Option C: Base + Siem Reap (bucket list, more expensive)
- Help traveler choose based on priorities

---

### Pitfall 7: Date Arithmetic in the Wrong Timezone or on the Wrong Endpoint

**Symptom:** A window verdict that is off by a day, or that flips on re-check.

**Fix:** Pin every "N days from today" to the traveler's timezone — a UTC-naive date rolls at 19:00 ET, so
"today" is a different day for most of the user's evening. And when a traveler re-anchors a date, confirm
WHICH trip endpoint moved (outbound vs return) before redoing the window maths — the same calendar date
reads as "outside the window" or "inside with days of buffer" depending on which end moved.

---

## Quick Reference: Research Checklist

**Before starting:**
- [ ] Confirm traveler status (solo, couple, group)
- [ ] Confirm origin and primary destination
- [ ] Confirm duration and budget range
- [ ] Confirm timing (season, weather preferences)

**Research phase:**
- [ ] Flight routing (direct vs connecting, open-jaw options)
- [ ] Airport proximity (how far from destination)
- [ ] Multi-country options (if applicable)
- [ ] Budget breakdown (base + add-ons)
- [ ] Visa requirements (free, on arrival, e-visa)
- [ ] Weather and timing (seasonal factors)
- [ ] Logistics (transport, safety)

**Documentation:**
- [ ] Create trip plan file in vault
- [ ] Document flight routing table
- [ ] Document budget breakdown
- [ ] Document visa requirements
- [ ] Create decision framework
- [ ] List next steps (decisions needed, booking actions)

---

## Related Skills

- **vault-research-protocol** — Always search vault before external research
- **context-loading** — Load prior travel research from vault
- **auto-logging** — Auto-log trip details to vault
- **public-artifact-verification** — Verify outward-facing artifacts as the consumer sees them
- **source-of-truth-verification** — Find the file/code that actually runs

## Support Files

- `references/trip-data-path-and-privacy-check.md` — data-path audit for travel hubs and the companion-photo boundary
- `references/booking-channel-choice.md` — airline-direct vs OTA vs consolidator: read the seller off the page, the one-ticket-vs-separate-tickets test, and how to answer "what if I miss my connection / there's an emergency"

## Tools

- **GenTech Travels engine** (`travel.gentechlabs.net`, ours) — LetsFG-backed; endpoints and credential in Sources, Step 2
- **Google Flights** — Flight search
- **Airline websites** — Direct booking, seat selection
- **Travel forums** — Reddit r/solotravel, TripAdvisor for real experiences

---

## Tools

- **GenTech Travels engine** (`travel.gentechlabs.net`, ours) — LetsFG-backed; endpoints and credential in Sources, Step 2
- **Google Flights** — Flight search
- **Airline websites** — Direct booking, seat selection
- **Travel forums** — Reddit r/solotravel, TripAdvisor for real experiences

---

---

*Created: July 7, 2026 | Updated: November 3, 2026*
*Status: Active*
*Applies to: Solo, couple, and group travel; multi-country trips; budget optimization; employment-constrained trips*

**Changelog note:** the day-of-week table this file used to carry ("Thursday is typically cheapest") was
replaced by the adjacent-date probe in Step 2 — it mispredicted the route it was consulted for by ~3x.
