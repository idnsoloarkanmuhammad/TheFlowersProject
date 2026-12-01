# Sakuga VFX — Stage 2 Audition Findings

**Project:** The Flowers Project v4  
**Pinned Sakuga revision:** `c3dabb173928a3ad2372183103caf2e6f50953d0`  
**Browser used:** Chromium 144.0.7559.96  
**Antislop:** DURING (session override)

## Scope and evidence

The audition board is an internal verification page at `verification/audition-board.html`. It is not linked from the production navigation and does not add a public route or alter the flower renderers. It loads the local pinned core only.

Evidence captured from actual Sakuga API renders:

- 11 drawing primitives × 3 intensity levels on desktop: 33 samples.
- The same 11 primitives at Balanced intensity on mobile: 11 samples.
- All 6 upstream lettering keys at Balanced on desktop and mobile: 12 samples.
- 11 native-control compositions on desktop and mobile: 22 screenshots.
- `squashy()` and `Spring` native-button candidates, including active/settled captures.

Machine-readable evidence is in `verification/logs/audition-primitives.json`, `audition-compositions.json`, `audition-spring-pointer.json`, and `audition-spring-api.json`. Screenshots are under `verification/screenshots/audition/`.

## Primitive inventory and decision

| Primitive / candidate | Audition result | Production decision | Reason |
|---|---|---|---|
| `burst()` | Impact shape; Subtle/Balanced/Expressive rendered | **Use — Replay** | Clear primary-action punctuation; can remain compact beside the Replay button |
| `puff()` | Soft smoke puff / follow-through rendered | **Use — Replay** | Adds a softer second beat to the impact without creating a permanent motif |
| `shards()` | Low-count fragments rendered | Do not ship | At the sizes appropriate to the control, fragments read as hard chips rather than botanical/petal movement |
| `ring()` | Outline pulse rendered | **Use — Palette and Pause** | Clearly communicates state transition and settles without a large spreading field |
| `splash()` | Spreading transition rendered | Do not ship | Its droplets spread farther into the control area and risk competing with label/swatches |
| `slash()` | Short sweep rendered | Audition only | Technically available, but the sharp cut reads more like an attack/action stroke than the botanical study's interaction language; A2 was compared on the actual Replay control |
| `lines()` | Directional motion marks rendered | **Use — Resume** | Gives Resume a movement cue distinct from Pause |
| `ticks()` | Accent marks rendered | **Use — Resume** | Small secondary marks complement motion lines; retained as one part of a composition rather than the only production effect |
| `donut()` | Soft smoke ring rendered | Do not ship | Ring communicates the state more directly; the smoke-ring drift adds little extra meaning next to `ring()` |
| `wob()` | Settling/wobble marks rendered | **Use — Pause** | A short settle response matches the transition into a paused state |
| `kira()` | Small glint rendered | **Use — Palette** | A compact glint adds a second visual beat without spreading across the dock |

At least seven distinct drawing primitives are used in production: `burst`, `puff`, `ring`, `kira`, `wob`, `lines`, and `ticks`. `ticks()` is no longer the sole production primitive.

## Sound-effect lettering

The pinned `WORDS` object exposes exactly six keys: `don`, `gogo`, `kachi`, `pon`, `shu`, and `zuza`. All six were rendered and captured at Balanced size on desktop and mobile. Replay compositions A3 compared `DON` and `GOGO` on the native Lily Replay control. `DON` had the strongest recognition at the tested scale and was selected for the primary `#replay-hero` reaction only. Secondary study Replay buttons do not display lettering. The remaining four glyphs were auditioned but not selected because their small-scale reading was less immediate in this control context.

Production rate limiting keeps the word to the primary Replay only and at most once per 900 ms. It is decorative; native label and state text remain authoritative.

## Composition comparisons

| Composition | Composition tested | Outcome |
|---|---|---|
| Replay A1 | `burst()` + `puff()` + Balanced Spring | Strong impact / soft follow-through pairing |
| Replay A2 | `slash()` + `lines()` + Balanced Spring | Clear sweep; visually sharper and less botanical than the selected Replay family |
| Replay A3-DON | `burst()` + `sfx('don')` + Balanced Spring | Strong lettering candidate; selected as the signature word treatment |
| Replay A3-GOGO | `puff()` + `sfx('gogo')` + Balanced Spring | Tested alternative; word was less immediately readable at its control scale |
| Replay A4 | `shards()` + `kira()` + Balanced Spring | Too fragment-like for the botanic tone |
| Replay A5 Signature | `burst()` + `puff()` + `sfx('don')` + Balanced Spring | Best full Replay expression; adapted for hero only, with lettering rate limit |
| Palette B1 | `ring()` + `kira()` | Selected; controlled pulse and glint |
| Palette B2 | `splash()` | Rejected; spread/particles too close to palette text and swatches |
| Palette B3 | `donut()` + `kira()` | Rejected; less direct than B1 |
| Pause C1 | `wob()` + `ring()` | Selected; settle reaction |
| Resume C2 | `lines()` + `ticks()` | Selected; distinct return-to-motion cue |

The selected production compositions use a maximum of two drawing primitives, plus at most one lettering word. They are not all piled onto every interaction.

## Spring feedback

Two upstream routes were examined:

1. `squashy()` was triggered on real native-button pointer input at three intensity levels. The project's existing `.button-primary:active { transform: scale(.97) !important; }` wins over the `transform` written by `squashy()`. This makes the upstream helper unsuitable unchanged on these controls.
2. `Spring` was auditioned at Subtle, Balanced, and Expressive levels using CSS individual `scale`, leaving the original `transform`, focus treatment, and pressed style untouched. One temporary audition manager advances the spring only while it is moving and returns the inline `scale` to its original value when settled.

The production adapter uses the second approach. Runtime tests observed a transient scale such as `1.0114 0.9904` while active, then an empty inline scale and zero pending Spring callbacks after settling. This is an interaction spring, not a permanent animation.

## Selected production mapping

- **Replay:** compact `burst()` + soft `puff()` + transient `Spring`; the primary Lily Replay additionally gets one `sfx('don')` under the 900 ms lettering guard.
- **Palette:** `ring()` + `kira()`.
- **Pause:** `wob()` + `ring()`.
- **Resume:** `lines()` + `ticks()`.

Palette parameters are set from the currently displayed renderer swatches for Peony, Violet, and registry studies. Lily's `bouquet:state` event does not provide swatches and its palette dock has no renderer-populated swatch ID, so it uses the existing `--blue` token (`#2997FF`) as the documented fallback. No flower palette table was copied or changed.

## Audit note

The audition screenshots include a first version of Resume placement that sat too close to the Palette swatches. DURING review flagged this. The production position was moved above the Pause button; new desktop, tablet, and mobile screenshots confirm that the button icon, Palette label, and swatches are not covered.
