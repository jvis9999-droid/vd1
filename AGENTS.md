# Production Rules — vidrush documentary ("Sinking Assets" / "Broken Estate")

## STRICT RULE 1 — 100% CLOUD RENDER (NEVER render locally)
**Never run `npx remotion render` or local FFmpeg video encoding on this laptop. Zero laptop heat and CPU load.**
- All video rendering MUST happen 100% in the cloud via GitHub Actions (`.github/workflows/render.yml`).
- Renders are triggered by `workflow_dispatch` with a compressed manifest — never by a local render or by pushing `project/manifest.json` (it is gitignored/untracked).
- Locally, only lightweight syntax/bundle checks are allowed: `npx remotion bundle` (or TypeScript checks).
- The rendered `.mp4` lands in `./out/` after download.

## STRICT RULE 2 — LOW-TOKEN JSON WORKFLOW
- All videos are edited exclusively via `project/manifest.json` and modular templates in `src/templates/` (and `remotion-template/src/` for the frozen engine).
- NEVER write or edit React/TSX files unless explicitly asked to upgrade templates.
- `project/manifest.json` is the single source of truth for every scene (titles, subtitles, stats, media, templates, accents).
- `project/manifest.json` is gitignored and untracked (kept private). It is passed to the cloud run as a gzip+base64 `manifest_gz_b64` dispatch input — never committed, never in public history.
- The remotion engine (`remotion-template/`) is treated as a frozen, finished engine — no `.tsx` edits during production.

## STRICT RULE 3 — 360p DRAFT → 1080p FINAL
- `workflow_dispatch` accepts `manifest_gz_b64` (gzip-compressed + base64-encoded `project/manifest.json`) and `quality` (`360p` 15fps default, or `1080p` 30fps).
- Default **360p draft (`--width 640 --height 360 --fps 15 --crf=30`)** in a **single runner job**, outputting `DRAFT_360p.mp4` + `qa_grid.jpg`. This minimizes GitHub Actions runner minutes permanently.
- Full **1080p / 30 fps (`--width 1920 --height 1080 --fps 30 --crf=18`)** via `-f quality=1080p`.
- `concurrency: { group: render-${{ github.ref }}, cancel-in-progress: true }` — any superseded run cancels immediately.
- `actions/upload-artifact` uses `retention-days: 1` to avoid the 500 MB storage cap.
- `actions/cache` restores `~/.npm`, Remotion/Playwright browser cache, and `pip` so builds start in ~20 seconds.
- `./out/` and `reference/` are gitignored — downloaded artifacts are never pushed back to GitHub.

---

## Visual Identity — GoMotion ("Sinking Assets" / "Broken Estate")
See `STYLE_BLUEPRINT.md` for the complete aesthetic spec (Deep Obsidian `#0B0E14`, Electric Cyan `#00D2FF` / crimson `#FB7185` distress accents, geometric sans-serif headers, CAD grid overlays, sharp lower-thirds).

GoMotion engine (`remotion-template/src/`) — frozen during production except template upgrades:
- 7 archetypes: `SilhouetteTerritoryMap` (MapLibre/d3-geo accurate maps), `PunchInStatCounter`, `TranslucentZoneOverlay`, `ThesisStatementCard`, `ActorNodeBoard`, `SplitChecklistPanel`, `TelemetryCurveAndGauge`.
- Accurate map setup: `maplibre-gl` + Carto Dark Matter for `beacon`/`route`; `world-atlas` + `d3-geo` for `country` silhouettes.
- Real-video rule: fetch `.webm`/`.mp4` from Wikimedia/Pexels/Pixabay, transcode to H.264 30fps via `ffmpeg` for Remotion `<OffthreadVideo>`.
- Thumbnail: cloud-rendered `1280x720` `THUMBNAIL.png` (`BREAKING [LOCATION]` badge, 2-line headline).
- Audio: `edge-tts` + `-24 dB` dark ambient + `-18 dB` transition SFX mix.

## Monetization-Safe Media, Camera-Literal Queries & Video Quota (mandatory for every fetch)
- License filter: only Pexels API, Pixabay API, or Wikimedia Commons where license is `Public domain`, `CC0`, `CC-BY-3.0`, or `CC-BY-4.0`. Reject `CC-BY-SA`, `NC`, `ND`, `All Rights Reserved`, and watermarked stock domains.
- Attribution: every selected asset must record license + author + source URL; `scripts/cloud_pipeline.py` writes `ATTRIBUTION.txt` (repo root and `out/`) and the cloud run publishes it as an artifact.
- **Camera-literal query rule:** every `media_query` in `project/manifest.json` must name a concrete, filmable subject/location (`"kuala lumpur government building"`, `"modern waterfront apartment towers"`, `"johor coastline aerial"`), never an abstract concept (`"policy uncertainty"`, `"market sentiment"`, `"business-model flaw"`). 2–3 concrete nouns only; never full sentences.
- Optional per-scene `fallback_queries` (ordered list of cleaner visual terms). The pipeline also auto-generates camera-literal fallbacks when the primary query is abstract or scores poorly.
- Multi-candidate scoring (`fetch_media_smart` in `scripts/cloud_pipeline.py`): top 6 candidates per query from all three providers, scored **before** download.
  - Landscape only (`width > height`) for the 16:9 canvas — portrait/vertical assets are rejected.
  - Subject matching against narration, `visual_subject`, `location`/`region` and query terms; series locations (Johor / Malaysia / Singapore / Forest City / Causeway) boosted.
  - Hard rejects: space/NASA/astronaut/Mars, moon-landing/rocket-launch, anime/cartoon, unrelated national flags, watermarked domains.
  - Penalties for abstract/stock-loop filler (`abstract`, `particles`, `bokeh`, `gradient`, `confetti`, wireframe/neon), low resolution, unknown dimensions.
  - Duplicate guard: an asset id, download URL or long title can never repeat within one video; the previous-scene clip is always excluded.
  - Below-threshold scores trigger `fallback_queries` + auto-generated simpler terms; the closest match is used only as a logged last resort so no scene goes blank.
- Video Quota (45%+ .mp4): every `"type": "broll"` scene MUST download an actual `.mp4`/`.webm` video from Pexels/Pixabay/Wikimedia Video, transcoded to H.264 30fps with a `_poster.jpg`.
- Thumbnail safeguard: `thumbnail.image` must resolve to an existing still (`.jpg/.jpeg/.png/.webp`) — never a video path (Remotion `<Img>` cannot load `.mp4`).

## AUDIO SWITCHER (3-mode) — `scripts/build_audio.py`
Set `"audio_engine"` in `project/manifest.json`:

- **`"edge-tts"` (default):** free, zero-quota `.mp3` narration via Microsoft edge-tts (`en-US-AndrewMultilingualNeural`, `rate="-4%"`) with exact word-level timestamps (`.vtt` via WordBoundary events). No API keys, no rate limits — safe on GitHub Actions free tier.
- **`"ai-studio"`:** Gemini TTS (`gemini-2.5-flash-preview-tts`) with automatic multi-key rotation across `GEMINI_API_KEY_1` / `GEMINI_API_KEY_2` / `GEMINI_API_KEY_3` on HTTP 429 rate limits. Approximate even-split timestamps.
- **`"custom"`:** use pre-made `.mp3`/`.wav` files referenced per scene via `audioFile`; sidecar `.vtt` reused if present, else even-split.

`build_audio.py` writes `public/assets/<scene-id>.mp3` + `.vtt`, then updates `project/manifest.json` with `audioFile`, cumulative `startFrame`, and `durationInFrames` (from `ffprobe`) so every scene is frame-synced to its narration.

---

## Silent `manifest_gz_b64` render trigger (supports 60-min scripts)
Every render compresses `project/manifest.json` to `manifest_gz_b64` and dispatches the cloud run. The manifest is decoded **in memory with `set +x`** (never printed in public logs) and never stored in git.

1. **Compress the manifest** (one-liner, produces a single base64 string):
   ```
   gzip -c project/manifest.json | base64 -w0
   ```
2. **Trigger the cloud render** (decodes silently in memory, renders on a single cached runner):
   ```
   gh workflow run render.yml -f manifest_gz_b64="$(gzip -c project/manifest.json | base64 -w0)" -f quality=360p
   ```
   Use `-f quality=1080p` for the full 1080p / 30 fps render.
3. **Watch** via a single **blocking** `gh run watch <run_id> --exit-status` (15-minute shell timeout) until completion — never open GitHub in a browser, never poll in a loop.
4. **Download** artifacts to `./out/`:
   ```
   gh run download <run_id> -n DRAFT_360p -D ./out
   gh run download <run_id> -n qa_grid -D ./out
   ```
5. **Delete the remote artifact** immediately via `gh api` so storage stays at 0 MB:
   ```
   # list artifact IDs
   gh api /repos/jvis9999-droid/vd1/actions/artifacts
   # delete each artifact after download
   gh api -X DELETE /repos/jvis9999-droid/vd1/actions/artifacts/<artifact_id>
   ```

## Cloud Render Progress Monitoring
Immediately after every `gh workflow run render.yml ...`, run `python scripts/watch_ci.py` so the user sees live automatic progress until completion. It polls the GitHub Actions API every 20s for the latest run matching HEAD SHA.

## Auto-Watch & Download Rule (100% inside OpenCode, no browser)
After every `gh workflow run render.yml` (and whenever asked to "render 1080p"), OpenCode MUST:

1. Trigger the run: `gh workflow run render.yml -f manifest_gz_b64="$(gzip -c project/manifest.json | base64 -w0)" -f quality=360p` (or `1080p`).
2. Watch the run via a single **blocking** `gh run watch <run_id> --exit-status` command (15-minute shell timeout) until completion — never open GitHub in a browser, never poll in a loop.
3. If the run fails, auto-fetch the failed job logs, apply fixes, re-trigger, and re-watch the new run.
4. Once the run succeeds, download `DRAFT_360p` and `qa_grid` to `./out/` via `gh run download <run_id> -n DRAFT_360p -n qa_grid -D ./out` (or `python scripts/fetch_artifacts.py`).
5. **Immediately delete the remote artifact** via `gh api -X DELETE /repos/jvis9999-droid/vd1/actions/artifacts/<artifact_id>` so storage stays at 0 MB.
6. Report the local paths of the downloaded artifacts.

This keeps the entire trigger → watch → download → delete loop inside OpenCode, one blocking `gh run watch` at a time.

## Repo Hygiene & Blueprint
- `reference/` and `out/` are in `.gitignore`; never commit downloaded media or renders.
- Save a complete `project/manifest_template.json` demonstrating all 7 archetypes (including `beacon` and `route` maps + `ActorNodeBoard`).
- Future episodes ONLY edit `project/manifest.json`; `remotion-template/` is the frozen engine.

## Self-Audit Loop on qa_grid.jpg (mandatory, self-correcting QA)
After **every** 360p render finishes and `qa_grid.jpg` is downloaded into `./out/`, automatically:
1. Inspect the whole `qa_grid.jpg` using vision (open it in the Review pane) and audit **every panel** — not a sample — against its scene narration.
2. Identify any scene panel that looks off-topic, mismatched, or visually weak (e.g., space/astronauts for coastal reclamation, unrelated landmarks or statues, wrong-city skylines, abstract/stock-loop filler, blank/black frames, portrait video in a 16:9 scene, repeated clip across scenes).
3. Update only those scenes in `project/manifest.json`: replace the `media_query` with cleaner camera-literal 2–3 noun terms (topic + location) and/or add a `fallback_queries` list of alternatives.
4. Re-trigger the 360p draft (the cloud `prepare` step re-fetches media through multi-candidate scoring), then download and re-inspect the new `qa_grid.jpg`.
5. Loop up to 3 times. **Never promote a beat to 1080p until the 360p `qa_grid.jpg` passes** (no off-topic, repetitive or blank panels).
6. Only then is `final` / `render 1080p` allowed.

## Zero-App-Switching Commands (OpenCode)
- `approve` (draft): compress `project/manifest.json` → `gh workflow run render.yml -f manifest_gz_b64="$(gzip -c project/manifest.json | base64 -w0)" -f quality=360p`, then block on `gh run watch <run_id> --exit-status`, then download `DRAFT_360p` + `qa_grid` to `./out/` and delete the remote artifact via `gh api`. Then run the self-audit loop on `qa_grid.jpg`.
- `final`: same as `approve` but `-f quality=1080p`, then download to `./out/`.
- `render 1080p`: `gh workflow run render.yml -f manifest_gz_b64="$(gzip -c project/manifest.json | base64 -w0)" -f quality=1080p`, block on `gh run watch <run_id> --exit-status`, download via `gh run download` / `fetch_artifacts.py`, delete artifact via `gh api`.

## Git credentials (avoid the account-selector popup)
- `GITHUB_TOKEN` is **not** in `.env`; it comes from Git Credential Manager. To stop Windows Git Credential Manager popups on push:
  - `git config credential.helper ""` (locally, disables the popup)
  - `git remote set-url origin https://jvis9999-droid:${GITHUB_TOKEN}@github.com/jvis9999-droid/vd1.git` (embed the PAT in the remote URL)
- When cloning fresh repos, add the same rule: disable `credential.helper` and embed the PAT in the origin URL so `gh`/`git` never prompts interactively on headless runners.
