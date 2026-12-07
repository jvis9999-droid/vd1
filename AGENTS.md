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
- `./out/` is gitignored — downloaded `.mp4` videos are never pushed back to GitHub.

---

## Visual Identity — "Sinking Assets" / "Broken Estate"
See `STYLE_BLUEPRINT.md` for the complete aesthetic spec (dark slate `#0D1117`, amber `#F59E0B` / crimson `#EF4444` financial warning accents, condensed sans-serif headers, architectural blueprint grid overlays, sharp lower-thirds).

Documentary mechanics (investigative pacing, primary-source evidence, maps, financial charts, archival Ken Burns zooms) are preserved from the `property disaster` engine in `remotion-template/src/` (`StatCounter`, `HighlightBox`, `ThesisBanner`, `PinboardCompare`, `OutlineMap`, `DossierChecklist`, `SimpleLineChart`, `RadialGauge`, `NodeFlow`, `AnnotatedBrollFrame`, `QrDocumentOverlay`, `QrFullScreenCard`).

## Monetization-Safe Media & Video Quota (mandatory for every fetch)
- License filter: only Pexels API, Pixabay API, or Wikimedia Commons where license is `CC0`, `Public Domain`, or `CC-BY`. Reject `NC`, `ND`, `All Rights Reserved`, watermarked domains.
- 2-Word Concrete Noun Search Rule: never pass full sentences to stock APIs; always 2–3 concrete visual nouns (e.g., `"coastal cliff waves"`).
- Video Quota (45%+ .mp4): every `"type": "broll"` scene MUST download an actual `.mp4` video from Pexels Video or Pixabay Video.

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

## Zero-App-Switching Commands (OpenCode)
- `approve` (draft): compress `project/manifest.json` → `gh workflow run render.yml -f manifest_gz_b64="$(gzip -c project/manifest.json | base64 -w0)" -f quality=360p`, then block on `gh run watch <run_id> --exit-status`, then download `DRAFT_360p` + `qa_grid` to `./out/` and delete the remote artifact via `gh api`.
- `final`: same as `approve` but `-f quality=1080p`, then download to `./out/`.
- `render 1080p`: `gh workflow run render.yml -f manifest_gz_b64="$(gzip -c project/manifest.json | base64 -w0)" -f quality=1080p`, block on `gh run watch <run_id> --exit-status`, download via `gh run download` / `fetch_artifacts.py`, delete artifact via `gh api`.

## Git credentials (avoid the account-selector popup)
- `GITHUB_TOKEN` is **not** in `.env`; it comes from Git Credential Manager. To stop Windows Git Credential Manager popups on push:
  - `git config credential.helper ""` (locally, disables the popup)
  - `git remote set-url origin https://jvis9999-droid:${GITHUB_TOKEN}@github.com/jvis9999-droid/vd1.git` (embed the PAT in the remote URL)
- When cloning fresh repos, add the same rule: disable `credential.helper` and embed the PAT in the origin URL so `gh`/`git` never prompts interactively on headless runners.
