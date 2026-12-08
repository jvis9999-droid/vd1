# Style Blueprint — "Sinking Assets" / "Broken Estate"

**Video:** vidrush documentary — forensic real-estate / AI-infrastructure estate collapse series.
**Core mechanic:** investigative documentary pacing, primary-source evidence, maps, financial charts, archival Ken Burns zooms (preserved from the `property disaster` engine in `remotion-template/src/`).
**Visual identity:** high-contrast dark slate/charcoal UI, crisp amber/crimson financial warning accents, clean condensed sans-serif headers, architectural blueprint grid overlays, sharp lower-thirds.

---

## 1. PALETTE — Deep Obsidian + Electric Cyan (GoMotion Brand)

| Role | Hex | Usage |
|------|-----|-------|
| Background | `#0B0E14` | Root canvas, full-canvas deep obsidian |
| Surface panel | `#131822` | Cards, stat boxes, lower-third containers |
| Border / hairline | `#202938` | CAD grid lines, panel borders |
| Primary text | `#F8FAFC` | Headlines, body copy |
| Muted text | `#94A3B8` | Subtitles, captions, metadata |
| **Electric Cyan accent** | `#00D2FF` | Map beacons, route arcs, stat highlights, connector lines |
| **Crimson accent** | `#FB7185` | Danger / distress signals, "sinking" flags, delinquency |
| Grid ink | `rgba(0,210,255,0.075)` | Subtle CAD grid overlay |
| Accent glow | `rgba(0,210,255,0.35)` | Cyan neon glow behind key numbers |

## 2. TYPOGRAPHY — Geometric Sans-Serif + Sharp Lower-Thirds

- **Headers:** Geometric sans-serif (Inter / Avenir Next / Segoe UI), `fontWeight: 800-900`, `letterSpacing: -0.02em`, uppercase, `textTransform: uppercase`.
  - Chapter title: `72px-96px`, primary `#F8FAFC`, text-shadow `0 4px 18px rgba(0,0,0,0.85)`.
  - Section header / stat label: `48px-64px`, primary `#F8FAFC`.
- **Body:** `28px-36px`, `#F8FAFC`, max-width 82%, center or left-aligned.
- **Stat numbers:** `>= 56px`, bold, Electric Cyan `#00D2FF` for headline metrics, crimson `#FB7185` for distress metrics.
- **Lower-thirds:** Sharp, rectangular, no rounded excess. Dark surface `#131822` with a `4px solid #00D2FF` left accent bar, `#F8FAFC` headline `30px-36px`, `#94A3B8` subline `24px`, left-aligned, safe-margin inset.
- **Serif reserved:** Legal/quote evidence callouts only (Georgia), `28px-36px`, italic.


## 3. CAD GRID OVERLAY (GoMotion Brand)

- Base canvas `1920x1080 @ 30fps`, root `width: '100%', height: '100%'`, background `#0B0E14`.
- CAD grid: `linear-gradient(rgba(0,210,255,.075) 1px, transparent 1px)` ×2, `backgroundSize: 48px 48px`, `opacity: 0.075`, `pointerEvents: none`, `zIndex: 0`. Full-canvas, subtle — reads as architectural drafting paper.
- Vignette: `radial-gradient(circle, transparent 45%, rgba(11,14,20,0.5) 100%)`, subtle, over media.

## 4. MAP ENGINE (Ready-Made, Accurate)

- **City / Strait / Regional (`mode: "beacon"` / `"route"`):** MapLibre GL JS with Carto Dark Matter / OpenFreeMap dark vector tiles, styled to Deep Obsidian + Electric Cyan. Real lat/lng coordinates (Forest City `[103.591, 1.336]`, Singapore `[103.819, 1.352]`). Smooth camera `flyTo` zoom, pulsing cyan beacon, bright glowing cyan dashed route arc with distance callout (`FOREST CITY, JOHOR ─── 2.1 KM ─── SINGAPORE`). Never black route lines.
- **Country Silhouette (`mode: "country"`):** `world-atlas` (`countries-50m.json`) + `d3-geo` for crisp national/regional outlines with zero network dependency.

## 5. SCENE / TEMPLATE MECHANICS (GoMotion Archetypes)

All templates in `remotion-template/src/` with the new palette:
- `ThesisStatementCard` — full-screen dark editorial punch card, Electric Cyan highlight block on key phrases. Replaces bottom subtitles (bottom captions `false` by default).
- `PunchInStatCounter` — rolling number over Ken Burns real photos/clips, `>=56px`.
- `TranslucentZoneOverlay` — semi-transparent Electric Cyan highlight box + white label card over aerial imagery.
- `SilhouetteTerritoryMap` — accurate map engine (see Section 4).
- `ActorNodeBoard` — obsidian canvas linking 2–4 actors with crisp right-angle cyan connector lines, framed portrait cards, uppercase name/role labels (badges above labels, zero overlap).
- `SplitChecklistPanel` — 40/60 split: dark glass checklist left, full-bleed Ken Burns right.
- `TelemetryCurveAndGauge` — glowing milestone line chart + animated radial donut ring (`0% → 100%`).
- `KineticQuoteCard`, `InteractiveMapPin`, `AnimatedBarChart`, `LegalDocHighlight` — legacy components retained for compatibility.

## 6. PACING & DOCUMENTARY RULES

- Canvas `1920x1080 @ 30fps`.
- Labels `>= 36px`, stat numbers `>= 56px`, thesis punchlines `>= 72px`.
- Mix: **75% real photos/videos** / **25% motion graphics**. Every `"type": "broll"` scene downloads actual `.mp4` video.
- Cut cadence: `0:00-0:30` every `2.0-3.0s`; `0:30-1:00` every `3.0-4.5s`; `1:00+` every `4.5-6.5s`.
- Cold open hook (scenes 1-3): shocking figure / contradiction, never a greeting.
- Pattern interrupts every `45-60s`.
- **Buffer Rule:** NEVER place two full-screen infographics back-to-back; require at least **2 real media scenes** between any two full-screen graphics.
- **Location-First Rule:** Whenever narration introduces a new city, border, island, capital, or spatial relationship, insert a 4–5s `SilhouetteTerritoryMap` (`beacon` or `route`) to anchor geographically (~15% of video).
- Ken Burns: image `scale 1 → 1.10` over scene duration.
- Audio: `edge-tts` (`en-US-AndrewMultilingualNeural`, `rate="-4%"`) with TTS pronunciation overrides, mixed over `-24 dB` dark ambient score and `-18 dB` transition whoosh/tick SFX.

## 7. MEDIA SELECTION & LICENSE (monetization-safe, mandatory)

### 7.1 License & source whitelist
- Only Pexels API, Pixabay API, Wikimedia Commons: `CC0`, `Public Domain`, `CC-BY-3.0`, `CC-BY-4.0` (plus the native Pexels / Pixabay licenses). Reject `NC`, `ND`, `SA`, `All Rights Reserved`, watermarked stock domains.
- Every selected asset writes `License`, `Author` and `Source` into `ATTRIBUTION.txt` (repo root and `out/`).

### 7.2 Camera-literal query rule (anti-mismatch)
- Every `media_query` in `project/manifest.json` MUST describe a **concrete, filmable subject or location**: a thing the camera can physically point at.
  - GOOD: `"kuala lumpur government building"`, `"modern waterfront apartment towers"`, `"johor coastline aerial"`, `"construction site cranes"`.
  - BAD: `"policy uncertainty"`, `"market sentiment"`, `"the business-model flaw"`, `"capital flight"` — these are narration ideas, not shots.
- 2–3 concrete nouns only (topic + location). Never pass full sentences to stock APIs.
- Optional per-scene `fallback_queries`: an ordered list of cleaner visual alternatives. The pipeline also auto-generates camera-literal fallbacks (`coastal land reclamation`, `construction site cranes`, `waterfront apartment towers`, …) when the primary query is weak or abstract.

### 7.3 Multi-candidate scoring (automatic, in `scripts/cloud_pipeline.py`)
For each scene the pipeline fetches the **top 6 candidates per query** from Pexels, Pixabay and Wikimedia Commons, scores them **before** downloading, and never reuses a clip:
- **Landscape enforcement:** reject any asset where `width <= height` (16:9 canvas).
- **Subject matching:** reward overlap with scene narration, `visual_subject`, `location`/`region`, and query terms; boost series locations (Johor / Malaysia / Singapore / Forest City / Causeway).
- **Hard rejects:** space/NASA/astronaut/Mars imagery, moon-landing or rocket-launch footage, anime/cartoon/unicorn, unrelated national flags, watermarked domains.
- **Soft penalties:** abstract loops (`abstract`, `particles`, `bokeh`, `gradient`, `confetti`, wireframe/neon filler) especially over real locations, unknown dimensions, low resolution, portrait-ish assets.
- **Duplicate guard:** the same asset id, download URL or long title can never appear twice in one video.
- If the best score is below the relevance threshold, the pipeline retries with `fallback_queries` and auto-generated simpler terms before settling for the closest match; a scene never goes blank.

### 7.4 Delivery format
- Real video: transcode fetched `.webm`/`.ogg`/`.mov` to H.264 30fps via `ffmpeg` for Remotion `<OffthreadVideo>`; always extract a `_poster.jpg`.
- At least 30–40% of real B-roll scenes use actual moving video clips; every `"type": "broll"` scene must download a real `.mp4`/`.webm`.
- Lower-third source tags on every real-media scene (Wikimedia Commons / Pexels / Pixabay / LOCAL ARCHIVE).
- Thumbnail: the `thumbnail.image` must be an existing still (`.jpg/.jpeg/.png/.webp`) — never a video path.


---

**Build id:** Sinking Assets v1 — `project/manifest.json` is the single source of truth; no `.tsx` edits during production; render 100% via GitHub Actions (`./out/`).
