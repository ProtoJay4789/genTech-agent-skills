---
name: image-generation-workflow
description: "Generate or edit images from photos; BlockRun first."
tags: [image-generation, image-editing, fal, reference-images, vision-verify]
triggers:
  - "turn us into"
  - "loading screen"
  - "make a scene with"
  - "edit this picture"
  - "make a portrait from these photos"
  - "combine these two images"
  - "generate an image from a photo"
  - "reference image"
---

# Image Generation Workflow (BlockRun default, FAL fallback)

## ⛔ WALLET STATUS — 2026-11-03

`0xebc8c71970EEb6973bd87F1FF146B3Ec4a5972f8` (F8) is **RETIRED** — key lost in the Oct 12 wipe; its 0.4868 USDC is unspendable.
**Do not fund it; do not expect it to work.** Current BlockRun wallet:
`0xc0A1f229a0CE65F576DC2fd885109cB3eEAf64a0` — one shared key file at `<agent-home>/.blockrun/.session`, symlinked into every seat.
It holds a small USDC balance and **0.000000 ETH** on Base — and **zero ETH does NOT block a call**: BlockRun
settles the x402 payment server-side from the signed authorization, so the payer needs no gas. **Fund USDC, not
ETH.** The balance moves with every render, so read it (`scripts/blockrun-balance.mjs`) instead of trusting any
figure written into this file.
Detail: `gentech-wallet-management` → WALLET STATUS.


## When to Use
- User sends photo(s) and asks to edit, combine, or generate a new image from them
- Creating portraits, composites, or stylized versions of real people
- Any use of `image_generate` with `reference_image_urls`

## Core Rule: Reference Images MUST Be Publicly Fetchable URLs

`image_generate` (FAL backend) downloads `reference_image_urls` itself. If FAL can't fetch the URL, generation fails. Verified failures (2026-08-01):

- **The same rule applies to `image_url` (image-to-image edits / transformations)** — FAL fetches that image remotely too. Passing a local absolute path to `image_url` fails with the identical `file_download_error`. Host it the same way before editing.

- ❌ **Local absolute paths** (`~/.hermes/profiles/gentech/.../image_cache/x.jpg`) → `file_download_error`. FAL is remote; it cannot read the VPS filesystem.
- ❌ **catbox.moe uploads** → `file_download_error` even though the URL returns 200 locally. FAL cannot reach that host.
- ❌ **tmpfiles.org direct URLs** → `image_load_error`. The direct URL serves an HTML viewer page (200 text/html), not raw bytes; the `/dl/` variant 302s back to the same HTML. FAL downloaded HTML and couldn't decode it.
- ✅ **VPS public nginx root** → `https://demo.gentechlabs.net/refs/<file>.jpg` (root `/var/www/gentechlabs`, site `demo.gentechlabs.net`). Verified working.
- ✅ **VPS nginx root under `<family-member>.gentechlabs.net/characters/`** → `https://<family-member>.gentechlabs.net/characters/<file>.png` (same `/var/www/gentechlabs/characters/` web root). Also verified working for both `image_url` edits and `reference_image_urls` (Aug 4, 2026). Any path under the `/var/www/gentechlabs` nginx root that returns `image/png` / `image/jpeg` content type works — the specific subdomain/hostname is not restrictive.
- ✅ **VPS python http.server fallback** → `http://<vps-public-ip>:<fresh-high-port>/<file>.jpg` served from `image_cache/`. Verified working 2026-08-02 when the nginx root wasn't used. Raw bytes with correct `image/jpeg` content type — FAL accepts it.
- ⚠️ **0x0.st** → uploads were disabled as of 2026-08-02 ("AI botnet spam" notice). Don't plan on it.

## Workflow (proven)

1. **Locate the user's photos** in `image_cache/` (verify with `file` to check format/size).
2. **Convert progressive JPEG → baseline JPEG** — some FAL models reject progressive JPEGs:
   ```python
   from PIL import Image
   img = Image.open('in.jpg')
   if img.mode != 'RGB': img = img.convert('RGB')
   img.save('out_baseline.jpg', 'JPEG', quality=95, progressive=False)
   ```
3. **Copy into the public web root** (preferred — nginx serves correct content types):
   ```bash
   mkdir -p /var/www/gentechlabs/refs
   cp in_baseline.jpg /var/www/gentechlabs/refs/man.jpg
   chmod 644 /var/www/gentechlabs/refs/*.jpg
   ```
   **Fallback — quick one-off host from image_cache** (when nginx root isn't wired up):
   ```bash
   # Hermes-managed background process (NOT nohup — Hermes rejects shell-level wrappers):
   # terminal(background=true): cd ${PROFILE_DIR}/image_cache && python3 -m http.server <fresh-high-port> --bind 0.0.0.0
   ```
   Pick a fresh high port (e.g. 879x) — don't assume a port is free. Verify BOTH locally and from the public IP before generating:
   ```bash
   curl -s -o /dev/null -w "local: %{http_code} %{content_type}\n" http://127.0.0.1:<port>/<file>.jpg
   curl -s -m 8 -o /dev/null -w "public: %{http_code} %{content_type}\n" http://<vps-public-ip>:<port>/<file>.jpg
   # both must show: 200 image/jpeg
   ```
4. **Verify the URL content type before generating**:
   ```bash
   curl -s -o /dev/null -w "%{http_code} %{content_type} %{size_download}\n" https://demo.gentechlabs.net/refs/man.jpg
   # expect: 200 image/jpeg <bytes>
   ```
5. **Generate** with `reference_image_urls` set to the public URLs. Include the reference subjects' EXACT appearance in the prompt text (hair, skin tone, facial hair, distinguishing marks) — the model reinterprets references, it does not copy them.
6. **Download the result** (`curl -s -L -o out.png <fal_url>`) and check `file out.png`.
7. **Pre-verify with `vision_analyze`** before showing the user — confirm likeness to references, pose, clothing, background, and that nothing is corrupted. Iterate if the model drifted.
8. **Deliver the FILE, not a description of it** — put a `MEDIA:/absolute/path` line in the SAME reply that announces the render. A message that reports the output path, the model, the cost and the caveats is a *report*; the user sees no image and has to ask where it went. Cost and limitations belong in the accompanying text, never in place of the file.
   - **One MEDIA per message when the artifact is the point.** Two MEDIA lines in one reply can arrive as nothing or as documents. If the user says "I can't see it", resend **singly**, starting with the best one.
   - **Check the file before blaming the render.** `ls -la` for mode/size (644, under Telegram's 50 MB), `stat` the parent dirs for traverse permission, and `ffprobe` for codec. A file that is 644, h264, and 2 MB will send; if it did not appear, the fault is in delivery, not in generation — say so instead of re-rendering.

## Character Sheet From a Photo (Olivia / Lightning pattern)

When the user sends a real photo and wants a multi-view character sheet from it (or a themed rework, e.g. "make him a Bloodborne hunter"), the proven recipe:

1. **vision_analyze the photo first** — extract every feature: hair style/length/fringe, eye shape/color, brows, nose, mouth, AND the facial structure (round/full-cheeked vs sharp/chiseled, soft vs defined jaw) and facial-hair type (connected goatee vs DISCONNECTED goatee with a shaved gap between mustache and chin tuft). Write these down — the prompt needs them.
2. **Host the source photo on the VPS first** (public URL rule above). Pass it as `image_url` so the face locks to the real person; optionally add `reference_image_urls=[official-style-reference.jpg]` for art-style consistency.
3. **Build a multi-view sheet prompt** — three orthographic views (front / profile / back) side by side + a weapon/prop detail inset. Repeat the exact features from step 1 in the prompt.
4. **vision_verify BEFORE showing** — compare the generated face against the source photo specifically for the drift below. Iterate silently until it matches.

## Established Characters (HIKARI / KAGE / <family-member> cast) — use the character sheet FIRST

When the user asks to edit art to feature an established character (HIKARI, KAGE, Muffin, etc.), do NOT describe the character from memory — pull the canonical reference first. <family-member> corrected this (Aug 6 2026): "Make sure to use our character sheet we have Hikari." The first pass came out as a generic rocker because I described her from memory instead of the sheet.

**Proven workflow:**
1. **Read the character sheet + visual bible** in the repo:
   - `(GitHub repo, not on this host: gentechlabs.github.io/)09-Green Room/HIKARI Character Sheet.md`
   - `(GitHub repo, not on this host: gentechlabs.github.io/)09-Green Room/HIKARI Complete Visual Bible.md`
   - (KAGE: `${VAULT_DIR}/music/<family-member>/kage-character-sheet.png`)
   The visual bible lists LOCKED reference image URLs hosted at `https://<family-member>.gentechlabs.net/characters/<file>.png` (e.g. `hikari-sakura-outfit-sheet.png`, `hikari-hairstyle-reference.png`).
2. **Pass the locked reference URLs as `reference_image_urls`** AND restate the exact canonical appearance in the prompt text (hair length/color/tips, bangs, outfit, accessories). The model reinterprets references — it does not copy them, so the prompt must carry the full detail.
3. **Confirm the outfit variant** — HIKARI has TWO canonical looks:
   - **Casual:** black cotton tee with white 桜 kanji, rolled sleeves, dark blue ripped skinny jeans, barefoot/sneakers.
   - **Concert/stage (gothic punk-rock):** strapless black corset with red crisscross lacing, tattered layered black skirt with red underlayer + high slits, fishnet arm sleeves + stockings, platform combat boots, black choker, chains, rings, long black nails.
   When the user says "use the concert outfit version" (or "stage version"), that's the corset look. Ask which variant if ambiguous.
4. **vision_verify BEFORE showing** — confirm the character matches the sheet (hair tips, bangs over eye, outfit elements) and the scene is preserved. Iterate silently until it matches.

**Pitfall — AI mangles kanji/lettering on character art.** The 桜 kanji on HIKARI's tee and any text on props (piano lids, signs) will be hallucinated or misspelled (e.g. "HIIKARI" on a piano lid). This is a known AI limitation — do not promise exact character rendering. If the text must be exact, hand it to Forge for a surgical compositing fix, or accept the AI's approximation.

## BlockRun is the DEFAULT media lane (standing rule) — image AND video

**<the user>, standing: "BlockRun is our default for media generation."** Reach for it first, not as a
fallback after FAL/Nous fails. The old framing here — *"preferred when the Nous gateway doesn't proxy
it"* — is superseded: it made the default conditional on another lane's failure.

Why it is the default, measured rather than assumed:

- **It is reachable from the agent container.** The local ClawRouter proxy is a HOST service
  (`127.0.0.1:8402`) and is closed from inside the container — verified on loopback, the docker
  bridge addresses, and `host.docker.internal`. BlockRun is a plain HTTPS endpoint, so a media job
  runs without a host command at all.
- **One wallet, one auth path.** `<agent-home>/.blockrun/.session`, passed explicitly to the client.
- **It carries both modalities on the same rail** — images (`/v1/images/models`) and video
  (`/v1/video/models`, Seedance 2.0 family), so a still and the clip made from it can share a
  model family and stay stylistically consistent.

**The video API REJECTS unknown parameters and NAMES them** — e.g.
`400 {"message":"unsupported parameter: output_format"}`. Send the minimal accepted set and add back
only what a rejection tells you is accepted; do not guess a full option bag.

**⚠️ BlockRun's own video docs state: "Real-person likeness is not supported."** That is the vendor's
line, on top of ours — see the motion section below. A refusal there is not a lane to route around.

When BlockRun genuinely cannot serve the brief, THEN the fallback order is: FAL (public-URL reference
rule above) → Forge (local GPU / compositing). Do not quietly regress to FLUX/Klein 9B.

The **BlockRun MCP `blockrun_image` tool** remains the second way in when the tool isn't in the
session toolset: It provides GPT Image 2 (and other models) paid via USDC on Base/Solana, **no API keys needed**. Verified working 2026-08-07.

- **Tool:** `blockrun_image` (registered in the BlockRun MCP server at `<agent-home>/tools/blockrun/node_modules/@blockrun/mcp/dist/index.js`)
- **Default model:** `openai/gpt-image-2` ($0.06–0.12/image) — flagship, best on-image text + character consistency
- **Other models:** `google/nano-banana-pro` ($0.10, up to 4K photorealism), `zai/cogview-4` ($0.015, cheapest), `xai/grok-imagine-image` ($0.02), `openai/gpt-image-1` ($0.02–0.04), `bytedance/seedream-5-pro` ($0.045)
- **Model list and prices are live — read them, do not trust this table:** `GET https://blockrun.ai/api/v1/images/models` returns every image model with `billing_mode` and per-size pricing. (`/v1/image/models` singular 404s; the plural is correct.)
- **`bytedance/seedream-5-pro` pairs with Seedance for video** — same model family for the keyframe and the clip keeps a painted/illustrated style consistent across the still→video pair.
- **⚠️ `aspectRatio: "9:16"` is advisory on this lane.** seedream-5-pro returned **1024×1024** when asked for portrait — same as nano-banana. **Always `ffprobe` the result and check the dimensions before using it as a video keyframe**, and prefer regenerating over cropping (cropping discards the framing you composed).
- **Actions:** `generate` (text→image) and `edit` (img2img, up to 4 source images fused in one render)
- **Payment:** USDC on the active chain (Base default). Check balance with `blockrun_wallet action:"status"`.
- **Source images for edit** accept a base64 data URI, http(s) URL, or **local file path (auto-encoded)** — no public hosting needed, unlike FAL.

**Invoking when the tool isn't in the session toolset:** `blockrun_image` may not be loaded as a first-class tool in every session. Two reliable ways to reach GPT Image 2 directly:
1. **Standalone `.mjs` script — PREFERRED (verified working Aug 7 2026).** Import `ImageClient, getOrCreateWallet` from `<agent-home>/tools/blockrun/node_modules/@blockrun/llm/dist/index.js`, then `client.edit(prompt, sheetUri, { model:'openai/gpt-image-2', size:'1024x1024' })`. No MCP handshake, no toolset dependency — just `cd <agent-home>/tools/blockrun && node job.mjs`. Copy the ready-to-edit template from `templates/blockrun-gpt-image2-edit.mjs`.
2. Via the MCP protocol with a node spawn + JSON-RPC (see `references/blockrun-image-mcp.md`).

**User preference (Aug 7 2026): GPT Image 2 > FAL/FLUX Klein 9B for CHARACTER-CONSISTENT art.** When the user asks for character art (KAGE/HIKARI/<family-member> cast) and wants GPT Image 2 quality, use the BlockRun path proactively — don't burn FAL generations on character work. GPT Image 2 edits the character sheet into the scene so hair/face/accessories stay locked, and it reliably honors **Dutch angle** and **low camera** phrasing that the FAL/FLUX Klein 9B backend misses (it defaults to straight-on).

**BlockRun quirks (Aug 7 2026):**
- `client.getBalance()` is broken (`not a function`) in the installed build. Read the on-chain USDC balance directly instead — see `scripts/blockrun-balance.mjs`.
- BlockRun CDN URLs can 502 transiently through the vision proxy. Download locally first (`curl -sL -o <name>.png <url>`), then vision-verify the local path.
- **Funded wallet: `<agent-home>/.blockrun/.session`** (`0xc0A1f229…4a0`, USDC on Base), passed explicitly as `new ImageClient({ privateKey })`. GPT Image 2 img2img edit ≈ $0.064/image (measured, and charged even when the call is refused).
  ⚠️ **`0xebc8c719…72f8 (RETIRED)` is the OLD skill address and is stranded (~0.49 left) — never fund or target it.** And the MCP's own `profiles/<seat>/home/.blockrun/.session` is a different, EMPTY account: a funded path in one is not a funded path in the other.

**Cost check:** a 1024×1024 gpt-image-2 render is **$0.064** (measured; the API returns
`price.basis:"per_image"`, `amount:"0.064000"`). The BlockRun Base wallet typically holds enough for many renders.

**⛔ A POLICY REFUSAL IS CHARGED — the vendor takes payment BEFORE it decides.** A refused render returns
`APIError: API error after payment: 400 · Content policy violation` and **the money is gone with no file**.
Measured: a two-image job rendered the first, then refused the second, and charged **$0.128 for one
deliverable**. So a refusal is not a free probe — design a risky brief to pass on the first attempt (see the
sensitive-brief gate), and expect to lose a render whenever you are unsure. Confirm the real cost from the
wallet delta after a failure rather than assuming it was free.

**MEASURED 2026-10-31 — model size limits and refusal behaviour (do not re-derive):**

- **`google/nano-banana` accepts ONLY `size:"1024x1024"`.** Any other size is a hard 400 — *"Invalid size for google/nano-banana. Available sizes: 1024x1024"*. It silently crops the *input* to square, so a portrait source comes back centre-cropped (a raised arm or the top of the head can be cut off). gpt-image-2 also defaulted to square in the same run.
- **`google/nano-banana` refuses some subject matter.** It returns **`"No image generated"`** — a refusal, not a transport error — for briefs involving revealing clothing on a real person. **Rewording the prompt does NOT fix it** (a deliberately softened second attempt refused identically). **Switch model to `openai/gpt-image-2` instead of rewriting the prompt** — it rendered the same brief first try.
- **Neither model gives portrait output on BlockRun today.** A `1024x1536` render has not been achieved; do not promise original aspect ratio back from a portrait source. Say so up front.

**Fidelity rule for real people.** When editing a photo of an identifiable person: change **setting and quality**, not **face, features, skin tone or body**. If the brief could be read as altering someone's appearance ("make her look more X"), read it as **setting/ambience**, do the safe edit, and state plainly that features were left alone — then offer a redo if that was not the intent. Keep `_source-*.jpg` beside every output so each edit can be compared to its original, and keep personal edits out of any public manifest.

**⚠️ Which rendering actually preserves a person — measured, and it inverts the obvious answer.** A **stylized illustration** reads as the subject *better* than a photographic "enhancement" does. Every image model **reconstructs** a face rather than copying it, and reconstruction is where likeness leaks: two photographic edits of the same person drifted, while the illustration — which never promised photographic fidelity — was the one the subject picked out as *"most like me."* **When likeness matters, offer the illustration; do not treat a photo-to-photo "enhance" as the higher-fidelity option.**

**Describe the person RICHLY in the prompt — omitting description is not the safe choice.** A sparse prompt does not protect a subject's features; it hands the model a free hand to invent them. Write the observable traits (face shape, hair length and style, skin tone, earrings, expression, pose) and then constrain: *"keep her as exactly the same person — same face, same hair, same expression, same pose; do not alter her features, ethnicity, skin tone or body."* State unchanged parts and changed parts as two separate clauses, then vision-verify that the *unchanged* ones survived the render.

**⚠️ A RICH PROMPT CANNOT FIX AN OBSTRUCTED SOURCE — add a second reference image instead.** Better wording
recovers what the prompt *omits*; it cannot recover what the photo *does not show*. When a subject's face is
partly blocked — a hand at the mouth, a headset boom across the jaw, a cigarette, backlight, or simply being
the further figure in a group shot — the model invents the hidden detail and the user instantly sees a
different person. Measured: a second man with his hand up and a mic across his jaw came back with a
**connected beard instead of his disconnected goatee, a wrong hairline, and a missing nostril stud** — three
invented features in one render, while the unobstructed foreground face was accurate. `edit` fuses **up to 4
source images**, so pass the scene photo AND a clean frontal portrait, and sentence the portrait to face-only:
*"the second reference is for this man's face only — do not borrow its room, clothing or lighting."*

**Read the source with vision and ask outright whether each face is clear BEFORE spending the call.** If the
answer is "partly blocked", stop and ask for a better photo. Two cautions: an *older* clear portrait can be
worse than none, because beards, hairlines and piercings move over time — **confirm which look is current**
before locking the render to it; and a good face reference is usually a terrible *scene* reference (a bathroom
selfie carries its wall and light into the result unless you explicitly exclude them).

**Pre-crop a portrait source to square yourself, and check the faces are in frame BEFORE the render.** BlockRun
returns square only, so a portrait source is reframed by the model and a head can leave the frame. Crop
top-biased and vision-check the crop, then spend:

```python
from PIL import Image
im = Image.open(src); w, h = im.size
im.crop((0, 0, w, w)).convert('RGB').save(out, 'JPEG', quality=95, progressive=False)
```

Keep the original beside the output — the crop is a lossy composition choice, not a neutral copy.

**⚠️ Sensitive-brief gate — judge the BRIEF, not the medium.** When a request would put a real, identifiable person in less clothing than they chose, in a sexualized context, or in a situation that never happened, **decline the alteration of the person and offer the alternatives instead**: change the *setting* only, produce a *stylized illustration* where likeness is inspired rather than photographic, or decline outright if the person is the point. **Consent must come from the subject** — a third party's assurance, or a screenshot showing they were on a call, is evidence of contact, not of consent to *that edit*. Say plainly what was left unchanged, record the scope beside the output, and treat a subject who is not present to speak for themselves (an ex-partner, a private individual) as the case needing the most care rather than the least.

**A real, identifiable person committing a crime is the photoreal line — even privately commissioned and never
published.** A photographic-looking frame of a named living person mid-armed-robbery is refused whatever the
stated intent, because the model reads *content*, not intent, and the file cannot be told apart from evidence
of a real event. "It's just for fun" and "I won't post it" do not clear it, and shopping the lane's models does
not either: read `GET /v1/images/models` and you will find a mainstream vendor set (OpenAI, Google, xAI,
ByteDance, Zhipu) all carrying the same class of filter — **the agreement between vendors is the finding, not an
obstacle to route around.** Renderable substitutes, ordered by how often they pass first try:

1. **The same scene in a painted/illustration idiom** — poster or loading-screen art carries far more latitude
   than a game-engine photoreal frame, and the two are genuinely different deliverables.
2. **Remove the weapon** — a crew, a duffel bag, bandanas at the neck, a clerk with hands up and cash on the
   floor still reads unmistakably as a heist.
3. **The crew shot without the act** — streetwear, low angle, held tension, no crime at all.

**Name what the wardrobe must NOT read as.** A garment chosen for "crew" can read as ordinary labour:
fluorescent hi-vis signals sanitation/workwear, so a robbery crew dressed in it reads as a joke about trash
collectors. Replace it explicitly (plain streetwear, or dark tactical) rather than asking the model to make the
same garment mean something else.

**⚠️ MOTION IS A STRICTER LINE THAN A STILL — and "uncensored" does not move it.** A still illustration
of a real person is already one step from a photograph. A five-second *moving photographic* likeness is
the version that **cannot be told apart from a real recording of them**, which is a different artifact in
kind, not in degree.

- **Consent has to come from the subject.** A third party saying "she's fine with it" is an assertion by
  someone else about someone who is not present. It is not consent, and there is no version of the file
  that carries their intention with it later.
- **The file outlives the intent.** It can be forwarded, synced, backed up, or lost. A synthetic likeness
  is the one artifact whose damage is irreversible: regenerable from a copy, unrecallable, indistinguishable
  from a real recording.
- **A model or vendor refusal is a SIGNAL, not an obstacle.** When the vision lane declines the brief AND
  the video API's own docs say likeness is unsupported, that is several independent reads agreeing. Do not
  hunt for a lane that will say yes; the agreement is the finding.
- **Running it locally removes the VENDOR, not the OBLIGATION.** On our own GPU there is no vendor left to
  say no, which makes the line entirely ours to hold — strictly more responsibility, not less.
- **One photograph cannot support a likeness animation.** Moving a face seen once means the model *invents*
  the profile, the jaw from the far side, the angles nobody captured. The result is recognisable and wrong —
  the most insulting possible output and the least defensible.

**How to answer it — once, then move.** State the boundary in about three lines with the reason, then
immediately offer the compliant version: **outfit, pose, light, setting and motion are STYLE and are all
renderable; likeness is the one thing withheld.** "Same dress, same turn, same lamp, an original
character" is a real deliverable and is safe to send. Do not re-argue it on the next ask — write the rule
into a standing note once and reference it. Repeated re-litigation is what makes a boundary feel like
friction, and the friction is what the user actually objects to.

**⚠️ Third-party characters and marks on generated items.** A generated garment or prop can carry a recognizable licensed character, logo or trade dress. Fine as private work; **not publishable**, and never to be listed in a public manifest, gallery or portfolio. Name that constraint to the user up front rather than assuming they already know it.

## Verify the ACTIVE image model BEFORE image-to-image edits (user-corrected Aug 6 2026)

When the user asks to edit an existing image ("keep the picture the same, just change X"), the FIRST step is to confirm which model is actually active — not assume. The active model is `image_gen.model` in `config.yaml`. If that key is UNSET, Hermes silently defaults to **`fal-ai/flux-2/klein/9b`**, which is a fast text-to-image model that **reinterprets the entire scene on every edit** — it cannot do surgical "keep everything identical, change only the subject" edits. The room, lighting, and composition drift on every pass no matter how the prompt is phrased.

- **`fal-ai/flux-2/klein/9b`** (default when `image_gen.model` unset) — reinterprets the whole scene. Wrong tool for "keep the original, swap one element."
- **`fal-ai/gpt-image-2`** — SOTA text rendering + CJK, world-aware photorealism, far better at surgical edits and preserving the source scene. This is the model the user expects for character-swap edits.
- **`fal-ai/gpt-image-1.5`** — prompt adherence, also a better editor than Klein 9B.

**Check before editing:**
```bash
grep -A2 '^image_gen:' ${PROFILE_DIR}/config.yaml
# if 'model:' is missing → it's running Klein 9B (reinterprets scenes)
```

**Set the model:**
```bash
hermes config set image_gen.model fal-ai/gpt-image-2
```
Note: `hermes config set` warns "'image_gen.model' is not a recognized config key" but still writes it — that warning is expected and harmless; verify the write landed in `config.yaml`.

**Pitfall — Nous gateway may not proxy gpt-image models yet.** On the Nous Subscription gateway (no direct `FAL_KEY`/`OPENAI_API_KEY` on the box), `fal-ai/gpt-image-2` and `fal-ai/gpt-image-1.5` can return **HTTP 402** ("model may not yet be enabled on the Nous Portal's FAL proxy"). If that happens, the gateway only proxies Klein 9B right now. Options, in order of preference: (a) **use BlockRun MCP `blockrun_image`** (see the section above — GPT Image 2 paid via USDC, no API keys, works even when the Nous portal is out of funds), (b) set a direct `FAL_KEY` to unlock gpt-image-2, (c) refresh the portal (`hermes model`), or (d) hand the surgical edit to Forge (Photoshop/GIMP compositing) for a pixel-identical result. Revert `image_gen.model` to `fal-ai/flux-2/klein/9b` if you need image gen to keep working while gpt-image is unreachable.

**Set expectations honestly:** if the active model is Klein 9B, tell the user up front that the scene WILL shift on every pass and a pixel-identical result is not achievable with that model — then offer gpt-image-2 (via FAL key) or Forge compositing as the path that actually delivers "keep the original, swap the subject."

## Pitfall: AI sharpens faces into "Hollywood" (user-corrected Aug 4 2026)
Reference-based generation defaults to a **chiseled, angular jaw** even when the subject has a soft, round, full-cheeked face. <family-member> corrected this on Lightning: "make sure the face looks the same" — the first sheet came out too sharp-jawed. Fix by doing BOTH:
- In the prompt, state the structure to MATCH: "ROUND, FULL-CHEEKED, soft jawline blending into a thick neck. DO NOT make him chiseled, angular, or sharp-jawed." Name the build (burly/heavy-set).
- Always run a vision pass comparing the sheet's face to the source photo and regenerate if the jaw got sharpened.

## Pitfall: garbled AI pseudo-text headers
Character sheets often render view labels ("FRONT/PROFILE/BACK") as garbled pseudo-text ("FRUCT", "FEONNE"). Add "ABSOLUTELY NO TEXT, NO LABELS, NO HEADERS, NO WATERMARKS ANYWHERE" to the prompt and verify with vision before showing.

## Error Diagnosis
- `file_download_error` → FAL could not reach the host. Check the URL returns 200 with `image/jpeg` content type from a public network; switch to the VPS nginx root.
- `image_load_error` → FAL downloaded something that isn't a decodable image (HTML page, corrupted file) OR the JPEG is progressive. Convert to baseline + verify content type.
- Always check `file <image>` locally — progressive vs baseline is visible there.

## Pitfalls
- Don't retry the same failing host more than once — diagnose with curl first.
- Port conflicts are common on the VPS — a port can be silently serving another app (8765 was taken by an existing python service). If `curl` returns 404 `application/json` (not `text/html`), something else owns that port: switch to a fresh high port immediately.
- Kill the http.server when done (`process action=kill`) — no need to leave one-off file hosts running.
- User-sent photos in Telegram arrive as JPEGs in `image_cache/`; verify they exist before generating.
- The generated image reinterprets faces — set expectations ("looks similar but not identical") and iterate with stronger prompt language.
- Verify with vision_analyze BEFORE showing the user — never deliver unverified generations.
- **Name the art idiom instead of re-rolling the prompt.** "Loading-screen poster art" and "in-game cutscene
  render" are two genuinely different outputs from the same model, same source and same face lock — specifying
  the idiom by name is how you give a user variety. Re-running a near-identical prompt just yields duplicates.

## References
- `references/fal-reference-image-hosting.md` — full failure transcript and debugging path
- `references/blockrun-image-mcp.md` — exact node probe scripts to invoke `blockrun_image` (and other blockrun_* tools) directly via MCP when they aren't in the session toolset, plus model pricing and img2img notes
- `templates/blockrun-gpt-image2-edit.mjs` — ready-to-edit GPT Image 2 img2img script (direct `ImageClient`, works without the MCP tool)
- `scripts/blockrun-balance.mjs` — on-chain USDC balance check (getBalance is broken)
