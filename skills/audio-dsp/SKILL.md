---
name: audio-dsp
description: "Use for audio DSP builds: SFX synth, key detect, pitch shift"
category: media
version: 1.1.0
author: Gentech
tags: [audio, dsp, synthesis, key-detection, pitch-shift, plugins]
---

# Audio DSP — pure-Python synthesis, analysis, plugin-format routing

**Purpose:** build audio proofs (SFX, key detection, pitch shifting) and answer
audio-engineering questions ("can an agent make a VST?") with verified output, using the Python
standard library. Known-good reference implementations (stdlib only, in `<agent-home>/projects/audio-sfx-poc/`):
`sfx_engine.py` — ONE engine with ATTACK/DECAY as parameters: the same function renders a 4.2 s
bomb (attack 5 ms, decay 3.8 s, sub sweep 95→24 Hz) and a 0.40 s gunshot (attack 0.5 ms, decay
90 ms, 165 Hz body resonance, no sweep), plus attack- and decay-knob sweep demos; ships its own
acceptance tests (triad fixture, shift-tracking +2/−3/+5 semitones). `sfx_poc.py` — earlier
fixed-render version (4 s explosive, 5-shot burst, key detect/shift; full run ≈3 s).

## When to Use

- The user asks for sound effects, one-shots, or samples to be generated (games, arcade
  cabinets, video), or for audio to be analysed or transformed (key detection, pitch shifting).
- The user or a family member asks whether the agent can make sounds, VST/AU/CLAP plugins, or
  work in a DAW — route the plugin half via `references/plugin-formats.md`.
- Do NOT use for sung/spoken voice processing or song production — `media/audio-post-production`
  and `songwriting-and-ai-music` own those.

## Standing rules

- **Stdlib first at proof scale.** `math` + `wave` + `struct` render and analyse minutes of audio
  in seconds — do not install numpy/librosa for a proof of concept. Reach for libraries only when
  the user wants production DSP or scale beyond PoC.
- **You cannot listen — verify with numbers and functional tests.** Before delivering audio, check
  duration, peak dBFS and RMS (an SFX kit wants peaks near −0.5 dBFS, crest 15–20 dB). Before
  delivering an analyser, run a fixture whose answer you already know (see Acceptance tests).
- **Use phase-accumulating oscillators.** Carry `phase += 2*pi*f/SR` across the whole render
  instead of recomputing `sin(2*pi*f*t)` per note — restarting phase per segment clicks, and the
  click pollutes chroma analysis.
- **Deliver MP3, keep the generator.** Convert WAV → MP3 with
  `ffmpeg -i x.wav -codec:a libmp3lame -q:a 4 x.mp3` for Telegram delivery; keep the generating
  script under `<agent-home>/projects/<slug>/` — cache/scratch is pruned, and the script is the
  artifact the user iterates on.

## Procedure

1. **Decide synth vs sample.** If the target sound has a real-world referent (gunshot,
   ambience), layer synthesised components — and say plainly that "any sound from nothing" is not
   a real capability; quality comes from iterating parameters, not one prompt.
2. **Render with an envelope per component.** Recipes: `references/dsp-recipes.md`.
   Parameterise "long or short" as ATTACK/DECAY knobs on ONE engine, never two hardcoded
   generators — verified: the same function spans bomb (slow decay + sub sweep) ↔ gunshot
   (0.5 ms attack, 90 ms decay, body resonance). The knob settings ARE the sound library.
3. **Analyse with Goertzel, not FFT.** Sum Goertzel magnitudes over 48 bins (12 pitch classes ×
   4 octaves) into a chroma vector, normalise, correlate against Krumhansl-Schmuckler profiles
   for all 24 keys. Recipe and profile values: `references/dsp-recipes.md`.
4. **Run the acceptance tests before reporting.**
5. **Port to C++ before wrapping in a plugin framework.** When the deliverable is a VST/AU/JSFX,
   keep the DSP in a framework-free C++17 header and re-run the acceptance fixtures in a plain
   `g++` harness BEFORE adding JUCE — the wrapper is mechanical plumbing, the port is where
   silent errors live (RNG differs, index math changes). Match peak/RMS/crest factor and the
   key score + margin against the Python reference, never sample values. Recipe:
   `references/dsp-recipes.md`.
6. **Deliver with the caveat attached** — key detection is a ranking; report the margin, not just
   the winner.

## Acceptance tests

- **Triad fixture:** render a C major triad and check the chroma peaks are exactly C, E, G at
  equal weight. Any other pitch class ranking means the bin→pitch-class mapping is wrong.
- **Shift-tracking:** pitch-shift the input by N semitones; the detector must report the key
  moved by exactly N. This is the acceptance test for a pitch shifter — a shifter that lies about
  pitch still sounds plausible to the ear.

## Pitfalls

- **Rotate the KS profile RIGHT by the root.** `rot[i] = prof[(i-root) % 12]`, i.e.
  `prof[-root:] + prof[:-root]` (root 0 → unchanged). Rotating LEFT by root aligns the wrong
  degree of the profile and made a C-major progression read as a remote minor key — with a
  plausible-looking correlation (≈0.83), so only the triad fixture catches it.
- **Relative keys are ambiguous by construction — report the ranking.** C major, A minor and F
  major share the same seven notes and cluster within ~0.06 correlation; a progression that never
  states its tonic cannot resolve them. Include the tonic-returning chord in the analysis window,
  or report top candidates with margins — never a single verdict on ambiguous input.
- **Size a shared render buffer for the LAST scheduled event, not the first.** When several
  sounds write into one output stream (a burst, a sequence), a buffer sized from the first event
  truncates every later one. Verify the final event's tail is present in the render — not just
  that the render call returned.

## Plugin-format routing (the "can Hermes build a VST?" ask)

An agent writes and builds plugins, but the compiler must exist on the user's machine — say that
first, then route by DAW. Decision table: `references/plugin-formats.md` (verify licence terms
before quoting them).

## Related

- `media/audio-post-production` — sung/spoken audio processing; this skill owns synthesis,
  analysis and plugin routing.
