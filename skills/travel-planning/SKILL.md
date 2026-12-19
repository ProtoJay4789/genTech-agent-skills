---
name: travel-planning
description: "Trip planning workflow: flight price research, hotel platform comparison, budget analysis, cultural intelligence, and destination guides. Covers Southeast Asia focus (Philippines, Thailand, Bali, Vietnam) with Agoda/Booking.com/Airbnb comparison."
tags: [travel, flights, hotels, budget, southeast-asia, cultural-intelligence]
trigger: "When the user mentions trip planning, vacation, flights, hotels, travel budget, destination research, cultural rules for a country, theme park tickets, amusement park deals, or entertainment venue pricing."
related_skills: [agent-coordination, market-macro-monitor]
version: 1.4.0
author: Gentech
---

# Travel Planning Workflow

## When to Use
- User asks about visiting a country/city
- User wants to compare flight prices or routing options
- User mentions a trip, vacation, or travel dates
- User asks "can I afford this trip?"
- Creating or updating trip docs in the vault

## Prerequisites
- `letsfg` **CLI** at `/usr/local/bin/letsfg` — the supported interface WHEN PRESENT (the Python SDK
  (`/root/LetsFG`) documented here previously never imported). **Verify `command -v letsfg` before the
  first search** — the binary disappears with host rebuilds, and when it is absent the Google Flights
  path (`references/google-flights-and-share-urls.md`) and the `web_search` fallback below are what
  returns fares.
- **Our own fare engine — the rung BEFORE any scraping.** `travel.gentechlabs.net` (Cloudflare worker
  `gentech-travel`) wraps the LetsFG MCP with our stored OAuth credential and returns **live, dated,
  bookable fares over plain HTTPS** — no local binary, no browser. See §2 rung 0.
- Web search for fallback price data
- Vault location: `00-HQ/01-Travel/[Country]/`

## Workflow

### 1. Trip Affordability Engine

Before researching destinations, check if the user can afford the trip.

**Required inputs:**
- Pay rate ($/hr)
- Average weekly hours
- OT pattern (hours/week at 1.5x)
- Monthly bills
- Savings window (weeks until trip)
- Trip cost range (flights + accommodation + spending)

**Calculation:**
```
Weekly gross = (regular hrs × rate) + (OT hrs × rate × 1.5)
Net weekly = weekly gross × 0.78 (after ~22% tax)
Total available = net weekly × weeks until trip
Trip cost = flights + accommodation + spending
Buffer = total available - trip cost
```

**Verdict scale:**
- 🟢 **Solid** — Buffer > 30% of trip cost
- 🟡 **Doable, but tight** — Buffer 10-30%
- 🔴 **Not this time** — Buffer < 10% or negative

**Also provide:**
- Week-by-week savings tracker
- Price sensitivity ("if flights go up $200, you're still OK")
- Recommended buy date for tickets

### 2. Flight Research

⚠️ **Tool choice is settled and measured** — see `references/flight-search-tool-comparison.md` (LetsFG vs Tourmind vs flightclaw, verified 2026-11-28, incl. the native Hermes plugin install).

**Rung 0 — our own fare engine (`travel.gentechlabs.net`). Check it BEFORE any manual pricing.**
The worker `gentech-travel` wraps the LetsFG MCP with our stored OAuth credential and serves live, dated,
bookable fares over plain HTTPS — no local binary, no browser, no scraping:

```bash
curl -s "https://travel.gentechlabs.net/api/search?origin=CVG&destination=BKK&date=2027-01-19"
```

- **Prove it alive in two calls, not one**: `/health` must show `has_credential: true` (that is the
  credential check), then ONE real search. Do NOT consult `/api/tools` for the capability list —
  measured, it returns an empty tool list while search works fine; a degenerate introspection endpoint
  is not evidence the engine is dead.
- **Quote the offer's own verbatim link** (`letsfg.co/en?…&offer=<id>`, straight from the response) —
  a bare letsfg.co link is the home page, not the fare.
- **Check our own infrastructure for a capability before scraping a third-party site for it.** The
  engine beat the hand-scraped Google path on the same route and date ($622 vs $668) at ~90s per query,
  roughly twice the CLI rung's speed — and a full manual pricing pass ran anyway because the skill never
  mentioned the worker. The brain's `gentech-travel-status` doc records what shipped.
- **Read `/api/trip` BEFORE pricing anything.** The worker holds a stored itinerary, and it can diverge
  from the trip actually being discussed — measured: the stored plan routed through a different first
  country while the conversation priced the destination direct. Reconcile stored trip vs the ask (and
  flag the divergence to the user) before quoting fares, or every number pulled may be for the wrong
  journey.

**Verify the primary tool before planning a search around it — run `command -v letsfg` first.** A
"verified working" claim in this skill has outlived the binary before (host rebuilds drop unmanaged
binaries), and an absent primary silently routes every query through the fallback. If absent, go
straight to the Google Flights path: `references/google-flights-and-share-urls.md` — the measured
recipe (share-URL decoding, batch-date failure rates, the leave-date day-count check) that produced a
bookable itinerary without the CLI.

**Primary: LetsFG (try first)** — the **CLI** is the working interface:
```bash
letsfg search CVG MNL 2026-11-10 --return 2026-11-20 --currency USD --limit 10 --sort price
```
- Returns real offers with prices, carriers, stops, **per-leg durations, and bookable links**
- ⚠️ **Verified 2026-09-30:** `/usr/local/bin/letsfg` works. The Python form
  (`from letsfg.local import search_local`) documented here previously **does not import** —
  treat the CLI as the supported path and do not reintroduce the SDK import without testing it.
  **Re-measured 2026-11-24 on the VPS: the binary is ABSENT** (`command -v letsfg` empty) —
  the 2026-09-30 check describes a host state that no longer holds; do not read it as current.
- ⏱ **~182 seconds per query** (measured, one CVG↔MNL round trip, 5 results). Background it;
  never run inline where someone is waiting. A two-route sweep is ~6 min of wall clock.
- If zero offers or errors → fall back to the static/web path below

**Fallback: Web Search (price discovery only — see rule 11)**
Search Google Flights, Skyscanner, Expedia, Kayak via `web_search`.
Compile results into a comparison table. **Expedia is a place to find fares, never a place to
recommend booking** — rule 11 governs.

> ⚠️ **TWO RUNGS, TWO DIFFERENT PRODUCTS.** The `letsfg` rung takes an explicit date; the
> static Google page does **not** and reports whatever window it surfaces that day. **Never diff
> a dated reading against an undated one** — tag every reading with the rung that produced it.
> Measured 2026-09-30: the same route read **$1,076 (static, Oct 24 departure)** vs **$1,225
> (letsfg, real Nov 10)** — ~14% apart, with the undated reading making the trip look *cheaper*
> than it is.
>
> 📍 **`flight-tracker.py` — restored to a live path, STAGED but NOT scheduled (measured
> 2026-11-24).** Live at `<your-vault>/10-Labs/flight-tracker.py` (the brain repo
> working tree; its `/root/...` constants were repointed to `<agent-home>/...` in commit `263096a`,
> `grep /root/` → 0). **Nothing invokes it:** 0 of 92 cron jobs across all five seats mention it,
> and the script has no `--selftest` flag — call `main()` directly if you need a reading. A real
> network run today measured **zero fares** and exited 0: the static rung proxies through
> anonymous `r.jina.ai`, which answers `HTTP 403 AbuseAlleviationError`, and the dated rung needs
> `/usr/local/bin/letsfg` + `xvfb-run`, both absent on the VPS. Repair is in flight
> (kanban `t_f397bf2b`); scheduling is gated on a proven non-zero reading. **Treat the tracker as
> staged, not as a live service — the `web_search` path in §2 is what actually returns prices today.**


**Price benchmarks (save to trip doc):**
| Route | Great Deal | Good Price | Fair | Overpaying |
|-------|-----------|------------|------|------------| 
| CVG → MNL RT | Under $900 | $900-1,100 | $1,100-1,400 | Over $1,400 |

**Browser tools on flight SPAs: slow and throttled, not impossible.** Google Flights, Kayak, and Skyscanner are JS-heavy and flaky headless — but a driven browser DID produce dated fares that search snippets could not. The working recipe (natural-language date queries, reload between queries, expect per-date failures, decode the share URL when the page will not render) is in `references/google-flights-and-share-urls.md`. Snippets stay first when they carry the date you need; go to the browser when they do not:

1. **Primary method: web_search snippets** — Aggregator search results embed actual prices in their snippets (e.g., "Cheap Flights from Cincinnati to Manila...$916 for round trip"). Run parallel searches across 4-5 aggregators and extract prices directly from snippets. This is faster and more reliable than visiting the sites.

2. **Secondary method: terminal curl + grep** — For deeper data (airline names, route details), `curl` the Kayak route page and `grep -oP '\$[\d,]+'` to extract all dollar amounts from the HTML. Works because Kayak renders some price data server-side.

3. **Route intelligence: flightconnections.com** — Not a booking site, but excellent for understanding route structure: which airlines serve the route, typical stops, flight duration, alliances. Search snippets from this domain contain rich metadata.

### 2b. Bookings, cancellations and credits — a credit is an asset with an expiry

**The moment a ticket is cancelled, record it.** An unrecorded fare credit behaves exactly like a lost one, and
the trip file is where the next session looks.

```json
"bookings": {"items": [{
  "what": "round-trip ticket to <city>",
  "state": "CANCELLED <date>",
  "value": "credit held — AMOUNT NOT RECORDED YET",
  "credit_expiry": "UNKNOWN — must be confirmed",
  "airline": "UNKNOWN — decides whether the credit can touch the transpacific leg",
  "source": "<who said it, and when>"
}]}
```

**Four unknowns, named rather than guessed — write them into the file, not into a reply.**

1. **Carrier.** This decides everything. A **Philippine-carrier credit generally cannot pay for a CVG→MNL
transpacific leg**; its realistic use is the intra-Asia flights or a future trip. Assuming otherwise inflates the
credit into money it cannot become.
2. **Amount.** Never netted against the budget until confirmed — the estimate stands, and the credit is upside.
3. **Expiry, and which date it runs from.** From *cancellation* gives roughly a year from now; from the *original
purchase* it can expire **before** the trip it was meant to fund. Ask, do not assume.
4. **Passenger-binding and splittability.** A credit locked to one named passenger cannot cover four separate legs.

**A companion name in the trip file reads as a booking.** When a relationship changes, set `companion` to null
with a one-line note saying it was cleared and why — leaving the name in place tells every later reader (and
every generated page) that someone is travelling who is not.

**When a new entry point appears, compare DOOR TO DOOR, never fare to fare.** Adding a second arrival city is not
a routing tweak: landing in Bangkok deletes the Manila→Bangkok leg entirely, so the two options are only
comparable once that leg is removed from one side. Record it as an OPEN decision in `decisions[]` with the
reason, so the comparison is not quietly settled by whichever number was quoted last.

### 2c. Approval-gated bookings — the leave window can outrank the fare

§2b governs money already spent (credits after a cancellation); this governs money about to be spent on a
trip that is not yet approved. **A sale price is not a buy signal until the external gate that could void
the trip is measured.** When a fare sale meets an approval gate (employer leave, visa, shift swap), resolve
EVERY candidate "N days" rule before endorsing the purchase — the readings differ by multiples, and the
same number can carry OPPOSITE verdicts:

```
"N days" runs in one of two opposite DIRECTIONS — settle the direction before calling any date dead:
  trip Feb 2, 67 days out, under a "90 days" figure —
  · minimum-NOTICE reading (must file by day X or it is too late): deadline passed Oct 21 → CLOSED
  · maximum-ADVANCE reading (filable only within 90 days of the trip): window opened Nov 4 → OPEN
```

- **Name what kind of "N days" it is before acting on it — then which DIRECTION it runs.** An in-app AI
  assistant may state a number that is a notice window, an eligibility/service-length requirement, a
  peak-season blackout, or a maximum duration — four different facts, and only the first can close a purchase
  window. Even within notice rules the direction is ambiguous: a minimum-notice deadline kills dates that
  missed it, a maximum-advance window kills dates that are TOO early. One reading can pass while the other
  fails on the very same date, so never declare a window CLOSED (or OPEN) off a single reading — get the
  governing sentence from the user's own case text.
- **The authoritative policy is the user's own case page in the employer's system, not public summaries.**
  Public sources routinely disagree (2 weeks vs 30 days for the same leave type); the language inside the
  user's own case is the one that governs. Ask for a screenshot of the case text when the number decides money.
- **Sequence file-before-buy for a non-refundable fare, and check change/cancel terms before calling a
  discount a win** — a cheap fare on an unapproved leave is the most expensive ticket in the file. (Rule 11's
  book-direct preference is also what makes those terms worth having.)
- **Anchor every deadline to the user's home timezone.** A UTC-rolled date moves a filing deadline a full
  day and can flip an OPEN window to CLOSED at the boundary.
- **When the leave reading is still ambiguous, buy the leg that is correct under EVERY reading and hold the
  leg the ambiguity moves.** A fixed homebound date survives both directions of the rule; the outbound date
  does not. Buy the reading-proof leg while it is on sale, resolve the rule, then price the remaining leg —
  two one-ways beat a round trip here because each leg moves independently.
- **Day-count the itinerary against the traveller's hard numbers before presenting any fare — and show
  the arithmetic.** No fare site checks a constraint: the cheapest option is not an option if the trip
  runs 16 days against a 15-day leave, or the return lands a day past a report date. When the traveller
  states a duration ambiguously ("15 days by Feb 2"), say which reading you priced — boundary day inside
  or outside the allowance — because the readings can differ by weeks.
- **Spend a wallet or expiring credit against the HIGHEST-fare leg.** A credit is a depreciating asset, and
  the homebound transpacific leg usually carries peak demand — applying the credit there captures the most
  value per credit dollar. Check the fare's change fee and whether paying with the credit restricts
  refundability before calling the discount a win.

### 3. Hotel Platform Comparison

**Key platforms for Southeast Asia:**

| Platform | Best For | Why Cheaper in SE Asia |
|----------|----------|----------------------|
| **Agoda** | SE Asia specifically | HQ in Bangkok, lower commission, Agoda Homes |
| **Booking.com** | Global, flexible cancellation | Larger inventory, Genius rewards |
| **Airbnb** | Unique stays, monthly trips | 20-30% monthly discount |
| **HotelsCombined** | Price comparison | Searches multiple platforms |
| **Travala** | Crypto payments, x402 agent bookings | 2.2M+ hotels, USDC on Base, ~$0.01/tx |

**Travala MCP Integration (NEW — x402 agent bookings):**
- MCP Server: `https://travel-mcp.travala.com/mcp`
- No API key needed — public search endpoints
- Agent can search, compare, and book hotels autonomously
- Payment via x402 (USDC on Base, gasless)
- Register at 8004scan.io/agents for cbBTC rewards
- See vault: `Strategies/travala-mcp-integration-spec.md`
| **Travala** | Crypto-native, x402 agent bookings | 2.2M+ hotels, USDC on Base, ~$0.01/tx |

**Travala MCP Integration (Live June 2026):**
- MCP server: `https://travel-mcp.travala.com/mcp`
- No API key needed for search endpoints
- Tools: `travala_search_hotel`, `travala_search_package`, `travala_book`, `travala_book_status`, `travala_manage_bookings`, `travala_cancel_booking`
- Payment via x402 (USDC on Base, gasless)
- Agent registration at 8004scan.io/agents → earn cbBTC on bookings
- Coinbase payments MCP (`@coinbase/payments-mcp`) required for payment completion
- See vault: `Strategies/travala-mcp-integration-spec.md` for full spec

**Price differences explained:**
- Agoda: 15-20% commission, no guest service fee
- Booking.com: 15-25% commission, included in price
- Airbnb: 14-16% guest service fee + cleaning fee added at checkout
- **Example (10 nights Makati):** Agoda $450 vs Airbnb $558 vs Booking.com $520

**Recommendation logic:**
- Short stay (1-3 nights) → Agoda or Booking.com (no fees)
- Week+ vacation → Agoda (best SE Asia prices)
- Monthly stay → Airbnb (20-30% discount beats Agoda)
- Groups → Airbnb (multiple bedrooms)
- Budget backpacker → Hostelworld

**Airbnb rules change frequently:** Always check local regulations. Many Makati condos prohibit short-term rentals (<30 days). BGC is stricter.

### 4. Destination Guides

**Build for each destination:**
- Neighborhood breakdown (where to stay, where to avoid)
- Transport guide (ride-sharing, public transit, airport transfers)
- Daily budget worksheet
- Cultural rules and laws
- Safety tips and common scams
- Food recommendations
- Weather and packing list

**Neighborhood breakdown as a MAP, not only prose (<the user>'s ask, 2026-11-02).** A district list in
markdown does not answer "where am I staying relative to the beach, the pier, the highway" — a
labelled map does, and it is the artifact he actually wants for a destination. Build it from real geo
data (aerial base + OSM road geometry + district overlays), never from an image model, which invents
streets a traveler will then look for. **Full recipe and the licensing rules (Google basemap tiles may
not be cached, scraped or shipped in a printed/electronic document — Esri imagery and OSM may, with
attribution):** `maps` skill → `references/static-map-rendering.md`. Pin TRIP destinations and the
city's tourist districts, not the whole country — the strip is what a visitor navigates.

### 5. Shopping Lists & "Pack Light, Shop Local" Philosophy

**Trigger:** <the user> asks about packing, shopping for a trip, or "what should I bring?"

**Core Insight:** Many destinations (especially Southeast Asia) have cheap, high-quality local shopping at night markets, street vendors, and local stores. Pack light on basics, buy当地 (locally) for clothes, toiletries, and beach gear.

**Shopping List Pattern (per trip):**
1. Create separate lists per traveler (e.g., `trip-1-shopping-lists.md`)
2. Split each list into:
   - **Pack from US** — Electronics, documents, prescriptions, items cheaper/better in US
   - **Buy locally** — Clothes, beach gear, toiletries, souvenirs
3. Include budget estimates per item
4. Include where to buy locally (specific markets, stores, neighborhoods)

**What to Pack from US (typically):**
- Passport, documents, flight confirmations
- Electronics (phone, charger, power bank, headphones)
- Prescription meds (30-day supply + copy)
- Sunscreen SPF 50 (expensive in SE Asia)
- Rain jacket (if wet season)
- Items she can't easily find locally

**What to Buy Locally (typically):**
- T-shirts (night markets: $3-5 each)
- Beach gear (rash guards, towels, snorkel gear: $5-9)
- Toiletries (7-Eleven, Watsons: $1-4)
- Sarongs/cover-ups ($4-7)
- Souvenirs/pasalubong ($2-9)
- Hair accessories ($1-2)

**Night Market Intelligence:**
For each destination, document:
- Best night markets (name, day, vibe)
- What they're known for
- Bargaining expectations
- What to avoid

**Philippines Example:**
- Salcedo Saturday Market — artisanal food, crafts
- Legazpi Sunday Market — similar vibe
- Poblacion night market — street food, clothes
- Divisoria — bargain capital (take Grab)

**The Product Angle:**
This could be a travel companion product — most travel apps focus on booking. This focuses on the EXPERIENCE: what to wear, what to buy, where to shop, how to blend in. "Pack light, shop当地" is the philosophy.

### 6. Cultural Intelligence Layer

**For each country, document:**
- Laws (visa, drinking age, drugs, dress codes, photography)
- Cultural norms (greetings, sacred body parts, tipping)
- Safety (common scams, transport, areas to avoid)
- Food/water (tap water safety, must-try dishes)

**Key countries covered:**
- Philippines — `references/philippines-rules.md`
- Thailand — `references/thailand-rules.md`
- Bali — `references/bali-rules.md` *(reference not shipped with this release — the body was consolidated and the file was not carried across; treat the guidance above as complete)*
- Vietnam — `references/vietnam-rules.md` *(reference not shipped with this release — the body was consolidated and the file was not carried across; treat the guidance above as complete)*

### 6b. Visa & Crackdown Research (Active Monitoring)

**Trigger:** When planning a trip to a country with changing rules (Thailand, Philippines, etc.), proactively research current visa rules and enforcement trends.

**Research workflow:**
1. Search for "[country] tourist visa rules 2026" + "[country] crackdown tourists"
2. Check official embassy sites (thaiembassy.com, immigration.gov.ph)
3. Check news sites (aseannow.com, straitstimes.com, bangkokpost.com)
4. Compare current rules vs. what's documented in vault

**What to document:**
- Visa-free stay duration (and any recent changes)
- Proof of funds requirements (amount, enforcement level)
- Health insurance requirements (mandatory or recommended)
- Overstay penalties (fine amount, jail time, re-entry bans)
- Behavioral enforcement (zero tolerance, cultural rules)
- Entry via land vs. air (different limits)

**Dashboard integration:**
- Add `travelRules` section to trip JSON file
- Include both current and neighboring country rules (for multi-country trips)
- Update checklist with visa-specific items (eTravel, proof of funds, insurance)

**Destination entry requirements — the 9-question gate:**
Before a destination is treated as chosen, run it through **`references/destination-entry-requirements.md`**.
That file is the reusable framework (length+purpose, proof of funds, onward travel, arrival card, autogate
eligibility, passport validity, season, regional side-effects, currency) with Thailand worked through as the
example. **A destination with unanswered questions is UNVERIFIED — not "fine by default".**

**Thailand 2026 — CORRECTED 2026-09-27 (this block previously carried two errors):**
- **30-day visa-free, tourism only — effective 15 September 2026** (four Royal Gazette orders, 31 Aug 2026).
  ⚠️ The old line here read *"60→30 day visa reduction (May 19, 2026 Cabinet approval)"* — the **Cabinet date is
  not the effective date**, and quoting it made a rule that was already live in September look proposed.
  **Record the EFFECTIVE date, not the approval date.**
- **Proof of funds: 20,000 THB/person, 40,000/family** under the tourist visa exemption (VOA/transit 10,000/20,000).
  ⚠️ **The old line said "20,000 Baht CASH" — that is WRONG.** Accepted is baht, an equivalent in another
  currency, **or documents proving access to an equivalent amount** — a bank statement qualifies.
  **Do not tell <the user> to carry cash he doesn't need to carry.**
- **TDAC mandatory** — online within **72h before arrival**, no earlier than 3 days out.
- **Autogates: departure ✅ fully live; ARRIVAL ⚠️ expansion still in progress** (approved in principle 17 Aug
  2026). A first-time visitor may still need a staffed counter; **a repeat visitor is the better candidate but
  it is still not a guarantee — carry the proof anyway.**
- Season: **Nov–Feb is PEAK** (prices up) while floods pull down — **the forces oppose, so a "cheaper because
  of floods" story is unproven.** Gulf side (Samui/Phangan) rough Nov–Dec.
- Zero tolerance enforcement (Phuket driving, cultural respect). Health insurance under review.
- Full detail: `references/destination-entry-requirements.md`


### 6. Cron Job Price Monitoring (Automated)

When running as a scheduled cron job to track flight prices:

**Search pattern** — run these in parallel:
```
web_search("CVG MNL flights [month] [year] round trip cheapest")
web_search("Google Flights Cincinnati Manila [date range]")
web_search("Expedia flights CVG to Manila [year]")
web_search("cheapest flights Cincinnati to Manila summer [year]")
```

**Data extraction hierarchy:**
1. Prices embedded in search snippets (fastest, most reliable)
2. Terminal curl + regex on Kayak route pages (for airline details)
3. Browser tools (almost always timeout — skip unless needed for booking)

**Report structure** (for cron delivery):
1. Current cheapest price found
2. Price change from previous check (if baseline exists)
3. Assessment: Steal / Good / Average / Overpaying
4. Recommendation: Buy now / Wait / Set alert
5. Airlines found: top 3 with prices

**Alert logic:**
- Only deliver report if: meaningful price change (>$50), price hits target range, or new low detected
- Otherwise, log silently — don't spam with "no change" reports
- Track previous prices in vault: `00-HQ/01-Travel/[route]/price-history.md`

**Date-aware `letsfg` rung for actual trip dates:**
- When a trip file declares specific departure/return dates, prefer `letsfg search <ORIG> <DEST> <DATE> --return <DATE> --currency USD`.
- A single round-trip `letsfg` query takes **~180 seconds measured**; run it in the background, never inline where someone is waiting.
- Tag every reading with the rung that produced it (`letsfg-dated` vs `static-undated`). Never compare a dated reading against an undated one — they are different products, not a price trend.
- The static Google page remains the cheap fallback for routes with no attached trip dates.

**See:** `references/flight-monitoring.md` for full methodology.

### 7. Vault Organization

**Dashboard data goes to:** `09-Green Room/travel/{traveler}/`
- `{trip-name}.json` — structured trip data (drives the travel dashboard)
- Dashboard loads from JSON, renders visually, updates on refresh

**Trip docs go to:** `00-HQ/01-Travel/[Country]/`
- `README.md` — Trip overview, status, links
- `YYYY-Trip-Name.md` — Detailed trip doc (itinerary, budget, flights, hotels)
- `flights.md` — Flight research and price tracking
- `rules.md` — Cultural rules and laws

**Research/reference goes to:** `09-Green Room/`
- `southeast-asia-booking-platforms.md` — Platform comparison
- `travel-rules-framework.md` — Cultural intelligence
- `philippines-trip-planner.md` — Trip-specific planning
- `travel-affordability-engine.md` — Budget analysis spec

### 8. Travel Dashboard (Visual Output Layer)

The travel dashboard is the visual output of trip planning data. Same pattern as the gaming dashboard — JSON data + HTML renderer.

**Dashboard URL:** `https://protojay4789.github.io/Travels/travel-dashboard.html`
**Data source:** `00-HQ/01-Travel/travel-<the user>.json` (canonical since 2026-10-17 — the old `Travels/` name
never existed and `Travel/` was removed on 2026-10-15)
**Vault copy:** `09-Green Room/travel/{traveler}/{trip-name}.json`

**What it shows:**
- Trip selector tabs (multiple trips in one dashboard)
- Trip overview (legs, dates, destinations)
- Budget tracker with category breakdown
- Flight cards with booking status
- Restaurants (must try + nearby)
- Places to go (parks, malls, neighborhoods)
- Day-by-day timeline (color-coded: travel/explore/work/relax/home)
- Interactive checklist + packing list (localStorage persisted)
- Travel tips

**Multi-trip support (Jun 2026):**
- JSON structure: `trips: [...]` array with `activeTrip` field
- Trip selector tabs at top — click to switch between trips
- Each trip has its own theme colors
- Shows flight companion (e.g., "Flying with: <family-member>") and special dates (e.g., "Christel's Birthday")
- Status badges: Planning (blue), Dreaming (pink), Active (green)

**Theme system:** Each trip can have its own color palette via `theme.colors` in JSON. Philippine Sunset = warm cream, gold, orange, blue. Thai Islands = ocean blue, green, gold. Songkran Splash = blue, yellow, orange. See `gentech-hub` skill references for palette templates.   <!-- ⚠️ not installed (checked 2026-11-17): no skill named `gentech-hub` exists on this seat -->

**Workflow:**
1. Plan trip → generate JSON data
2. Agent updates JSON from conversation
3. Dashboard renders visually
4. User checks off items, agent tracks progress
5. Dashboard re-renders on refresh

**See:** `gentech-hub` skill for full template documentation and JSON schema.

## Agent Hotel Booking (Travala MCP)

Travala's MCP server enables AI agents to search and book 2.2M+ hotels autonomously via x402 payments on Base.

**MCP Server:** `https://travel-mcp.travala.com/mcp`
**No API key needed** for search endpoints.

### Tools
- `travala_search_hotel` — location, dates, price range, filters
- `travala_search_package` — room types, rates, meal plans
- `travala_book` — book + x402 payment (USDC, ~$0.01/tx)
- `travala_book_status` — recovery for failed bookings
- `travala_manage_bookings` — lookup existing bookings
- `travala_cancel_booking` — cancel with refund

### Agent Registration
Register at 8004scan.io/agents for ERC-8004 agentId. Set `rewardWallet` in skill file. Earn cbBTC on completed bookings.

### Integration with GenTech Travel
Travala MCP = data + booking engine. Our x402/Q402 = payment layer. Privacy wrapper = our moat. Telegram/Discord/X = distribution.

**Full spec:** `Strategies/travala-mcp-integration-spec.md` in vault.

## MCP-First Approach (When Bot Detection Blocks You)

Agoda, Airbnb, Booking.com, and most booking sites use heavy JavaScript + aggressive bot detection. When they block or paywall you (date picker loops, cookie walls, 403s), **stop and check available MCP servers first** instead of fighting the browser.

### Available MCP Routes

| Service | Cost | What It Does | Status |
|---------|------|-------------|--------|
| **Tripadvisor** (Pay catalog - `paysponge/tripadvisor`) | $0.01/call | Hotel/restaurant/attraction search, details, reviews, photos | Needs Pay account setup + USDC |
| **Google Places** (Pay catalog - `solana-foundation/google/places`) | $0.001/call | Text & nearby search for places, hotels, businesses | Needs Pay account setup + USDC |
| **Travala MCP** | Free search, x402/book | 2.2M+ hotels, search/book autonomously, USDC on Base | Live, no API key for search |

### Workflow

1. **Bot detected?** → Don't retry the browser more than once
2. **Check Pay catalog:** `mcp__pay__search_catalog(query="hotel search tripadvisor travel")`
3. **If Pay is unfunded:** Fall back to `web_search` snippets (aggregators embed prices in text)
4. **If you find a match:** `mcp__pay__get_catalog_entry(fqn="...")` for endpoint details, then `mcp__pay__curl` to call

## Pitfalls

1. **LetsFG connectors fail on headless VPS** — Fall back to web search immediately, don't debug Playwright paths mid-conversation
2. **Flight-SPA browsing is throttled, not forbidden** — web_search snippets + terminal curl stay first, but when snippets lack the date, a driven browser produced dated fares where they could not. Follow the measured recipe in `references/google-flights-and-share-urls.md` (natural-language dates, reload between queries) instead of retrying the same query blind.
3. **Airbnb total cost is misleading** — Always calculate with service fee (14-16%) + cleaning fee
4. **Agoda prices change by currency** — Always check in USD and local currency
5. **Airbnb rules change frequently** — Check local regulations before recommending
6. **Flight prices are volatile** — Set alerts, don't commit to a price without checking multiple sources
7. **Don't assume accommodation type** — Ask: solo? couple? group? budget? luxury?
8. **web_extract doesn't work for flight sites** — Uses DuckDuckGo backend which blocks URL extraction for most booking sites. Use terminal curl instead.
9. **Clarify full routing before quoting prices** — When the user says "fly from X to Y", confirm the complete itinerary (origin → destination → any intermediate legs) before researching. The user may mean CVG→CEB (direct international) not MNL→CEB (domestic). A wrong assumption wastes the whole research pass.
10. **Philippines island geography trips up first-timers** — Cities like Lapu-Lapu are on separate islands (Mactan) connected by bridges, not remote. Cebu City is on Cebu Island proper. Clarify this early — users often think "city" = "mainland" and get confused about ferry vs bridge access.
11. **Book DIRECT with majors, not OTAs (<the user>'s standing preference, Aug 2026)** — <the user> wants to book with the major airlines (United, Air Canada, Delta, Alaska) directly for status benefits, miles, and direct support. He explicitly treats OTAs like Expedia as risky: "if something happens you might be shit out of luck." Do NOT lead with Expedia/Orbitz/Travelocity as the booking recommendation. Use OTAs only as a *price-discovery* cross-reference, then recommend booking the same fare direct on the airline's site. When a cheap OTA fare is on a major (e.g. Alaska), say so and point to booking it direct. Note: airline deep-link search URLs (united.com/flights-search?..., delta.com/flights-search/results?...) often 404 or redirect, and their search widgets fight automation — use web_search snippets for airline fares and give the user the direct booking link rather than fighting the widget.

> **⚠️ SEARCH ≠ BOOK.** Rules 11 and 12 constrain *booking*. The fallback research path in §2 ("search Google Flights, Skyscanner, Expedia, Kayak") is **price discovery only** and is still allowed — Expedia is a legitimate place to *find* a fare and a disallowed place to *recommend booking it*. Read the §2 fallback line through rule 11, not against it.

12. **ROUTING QUALITY — short layovers, bounded total time, majors (<the user>, 2026-09-30):**
    > *"We want to stick with layovers that are close to an hour, hour and a half plus but not like super long
    > layovers… the overall flight time should be around 30 hours or less — any more than that and more than
    > likely they want a long layover and I'm trying to avoid long layovers. We also want to look at major
    > airlines. We want to avoid the Frontiers if we can."*

    Three checks, applied to **every** offer before it reaches him:
    - **Layover: ~1h is the floor, ~1½h+ is comfortable, long is disqualifying.** A ~1h connection is
      acceptable *if it is not the only option* — below an hour is a misconnect risk, not a saving.
    - **Total trip time ≤ ~30h.** This is the *primary* filter, because **layover length hides inside
      total duration**: an offer advertising "2 stops" and a seemingly fine connection is usually
      showing a long wait somewhere the summary doesn't surface. **A total over ~30h IS the long
      layover** — treat it as a disqualifier, not a detail to mention.
    - **Majors preferred; budget carriers flagged and deprioritised.** Explicitly calls out **Frontier**
      (F9). Same family: Breeze (MX), Spirit, Allegiant. A budget carrier may win on price — say so
      plainly and name the tradeoff, but never present it as the headline recommendation.

    **Applied to the 2026-09-30 CVG↔MNL reading, this reorders the results:** the cheapest offers
    ($1,225 Frontier / $1,265 Breeze) are both disqualified on carrier, and the 51h Frontier routing
    fails the 30h ceiling outright. **The honest recommendation was the United option at $1,314** —
    2 stops but 21h07m total, on a major. Cheapest ≠ best, and the gap here is ~$90 to avoid a
    budget carrier and 30 hours of extra travel.


13. **One-way legs booked separately are the default shape (<the user>'s standing preference).** He prices
    outbound and return as independent one-ways even when a round trip saves ~$50-100 — per-leg
    flexibility is worth the premium to him, and credits/wallet value applies per leg (spend it on the
    highest-fare leg, §2c). Present the round trip as the comparison baseline, not the recommendation.

## References

- `references/philippines-rules.md` — Philippines cultural intelligence
- `references/switzerland-schengen-visa.md` — Switzerland/Schengen visa from the Philippines (documents, fees, process, links)
- `references/cebu-lapu-lapu-guide.md` — Cebu & Lapu-Lapu City first-timer guide: geography, flights, hotels, tips
- `references/cvg-ceb-route.md` — CVG→CEB route reality: no nonstop, October cheapest, Alaska ~$480 sweet spot, direct-with-major tradeoffs
- `references/thailand-rules.md` — Thailand cultural intelligence
- `references/booking-platforms.md` — Agoda vs Booking.com vs Airbnb comparison
- `references/cost-of-living-in-worker.md` — Embed city cost-of-living data in Cloudflare Workers (zero-API-cost alternative to Numbeo's $260/mo plan)
- `references/flight-monitoring.md` — Cron job flight price monitoring methodology, report template, alert logic
- `references/google-flights-and-share-urls.md` — Dated fares without the SPA: decoding a Google Flights share URL whose page will not render, batch-date scraping failure rates, the leave-date day-count check, port-of-entry/transit document traps, wallet-credit leg math
- `references/travala-mcp-integration.md` — Travala Travel MCP: 6 API tools, x402 payments, agent registration, GenTech Travel integration plan
- `references/travala-mcp.md` — Travala Travel MCP integration: tools, setup, x402 payments, agent rewards
- `references/theme-park-tickets.md` — Theme park & entertainment ticket research: Groupon/reseller comparison, deal structures, Universal Orlando specifics, blockout date handling

## Missing references

The following paths are cited above but are not shipped with this release. They were written on our own seat and belong to work that was never published. The guidance in this skill stands without them.

- `references/bali-rules.md`
- `references/vietnam-rules.md`
