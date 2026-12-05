# Style Blueprint — "Sinking Assets" / "Broken Estate"

**Video:** vidrush documentary — forensic real-estate / AI-infrastructure estate collapse series.
**Core mechanic:** investigative documentary pacing, primary-source evidence, maps, financial charts, archival Ken Burns zooms (preserved from the `property disaster` engine in `remotion-template/src/`).
**Visual identity:** high-contrast dark slate/charcoal UI, crisp amber/crimson financial warning accents, clean condensed sans-serif headers, architectural blueprint grid overlays, sharp lower-thirds.

---

## 1. PALETTE — Dark Slate / Charcoal Base + Financial Warning Accents

| Role | Hex | Usage |
|------|-----|-------|
| Background | `#0D1117` | Root canvas, full-canvas dark slate |
| Surface panel | `#161B22` | Cards, stat boxes, lower-third containers |
| Border / hairline | `#30363D` | Blueprint grid lines, panel borders |
| Primary text | `#F0F6FC` | Headlines, body copy |
| Muted text | `#8B949E` | Subtitles, captions, metadata |
| **Amber accent** | `#F59E0B` | Financial warning callouts, stat highlights, ruler marks |
| **Crimson accent** | `#EF4444` | Danger / distress signals, "sinking" flags, delinquency |
| Grid ink | `#1F2937` | Architectural blueprint grid overlay |
| Accent glow | `rgba(245,158,11,0.35)` | Amber neon glow behind key numbers |

## 2. TYPOGRAPHY — Condensed Sans-Serif Headers + Sharp Lower-Thirds

- **Headers:** Clean condensed sans-serif (Oswald / League Spartan / Impact-style), `fontWeight: 800-900`, `letterSpacing: -0.02em`, uppercase, `textTransform: uppercase`.
  - Chapter title: `72px-96px`, primary `#F0F6FC`, text-shadow `0 4px 18px rgba(0,0,0,0.85)`.
  - Section header / stat label: `48px-64px`, primary `#F0F6FC`.
- **Body:** `28px-36px`, `#E2E8F0`, max-width 82%, center or left-aligned.
- **Stat numbers:** `>= 56px`, bold, amber `#F59E0B` for warning metrics, crimson `#EF4444` for distress metrics.
- **Lower-thirds:** Sharp, rectangular, no rounded excess. Dark surface `#161B22` with a `4px solid #F59E0B` left accent bar, `#F0F6FC` headline `30px-36px`, `#8B949E` subline `24px`, left-aligned, safe-margin inset.
- **Serif reserved:** Legal/quote evidence callouts only (Georgia), `28px-36px`, italic.

## 3. ARCHITECTURAL BLUEPRINT GRID OVERLAY

- Base canvas `1920x1080 @ 30fps`, root `width: '100%', height: '100%'`, background `#0D1117`.
- Blueprint grid: `radial-gradient(#30363D 0.6px, transparent 0.6px)` ×2, `backgroundSize: 32px 32px`, `backgroundPosition: 0 0, 16px 16px`, `opacity: 0.10-0.14`, `pointerEvents: none`, `zIndex: 0`. Full-canvas, subtle — reads as architectural drafting paper.
- Optional secondary "ruler" axis: thin hairline `#30363D` top + left edges, `2px`, marking frame zones.
- Vignette: `radial-gradient(circle, transparent 45%, rgba(0,0,0,0.5) 100%)`, subtle, over media.

## 4. SCENE / TEMPLATE MECHANICS (from property disaster engine, re-themed)

All templates in `remotion-template/src/` reused with the new palette:
- `StatCounter` — counting number `>=56px`, amber `#F59E0B`, blueprint grid bg.
- `HighlightBox` — evidence callout, `4px solid #F59E0B` left bar, dark surface, sharp corners.
- `ThesisBanner` — punchline highlighted in amber pill on `#0D1117`.
- `PinboardCompare` — pre-loss / post-loss evidence side-by-side, crimson/amber borders.
- `OutlineMap` — dark vector map, glowing `#F59E0B` radar ring pulse, callout pin label.
- `DossierChecklist` — evidence items, amber checkbox `#F59E0B`, dark surface panel.
- `SimpleLineChart` — financial trend line, amber stroke, crimson drop markers.
- `RadialGauge` — percentage gauge, amber ring, `#F59E0B` center number `56px`.
- `NodeFlow` — cause → impact → verdict flow, amber/crimson nodes.
- `AnnotatedBrollFrame` — Ken Burns photo/video with sharp lower-third label, amber accent bar.
- `QrDocumentOverlay` / `QrFullScreenCard` — Gumroad QR, dark slate bg, `#F59E0B` border/header.

## 5. PACING & DOCUMENTARY RULES (preserved)

- Canvas `1920x1080 @ 30fps`.
- Labels `>= 36px`, stat numbers `>= 56px`, thesis punchlines `>= 72px`.
- Mix: `45%` B-roll (`.mp4`), `35%` Ken Burns photo, `20%` motion graphics.
- Cut cadence: `0:00-0:30` every `2.0-3.0s`; `0:30-1:00` every `3.0-4.5s`; `1:00+` every `4.5-6.5s`.
- Cold open hook (scenes 1-3): shocking figure / contradiction, never a greeting.
- Pattern interrupts every `45-60s`: alternate `character_callout`, `chart_focus`, `split_comparison`, `dialogue_banter`.
- Transitions: `fade()` (scene 0), `slide({direction: 'from-right'})` (12 frames).
- Ken Burns: image `scale 1 → 1.06` over scene duration.
- Audio: single non-looping `<Audio src={staticFile('/part1.mp3')} />`.

## 6. MEDIA & LICENSE (monetization-safe, mandatory)

- Only Pexels API, Pixabay API, Wikimedia Commons: `CC0`, `Public Domain`, `CC-BY`. Reject `NC`, `ND`, `All Rights Reserved`, watermarked.
- 2-Word Concrete Noun Search Rule: 2-3 concrete visual nouns only (e.g., `"sinking foundation"`, `"foreclosure auction"`).
- Video Quota (45%+ .mp4): every `"type": "broll"` scene MUST download actual `.mp4` video.

---

**Build id:** Sinking Assets v1 — `project/manifest.json` is the single source of truth; no `.tsx` edits during production; render 100% via GitHub Actions (`./out/`).
