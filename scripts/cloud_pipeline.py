#!/usr/bin/env python3
"""
stickman animate cloud — cloud pipeline
Zero-local-render: runs only on GitHub Actions.
Modes:
  prepare  — Gemini scene director pass + rate-limited TTS + exact audio sync -> build/synced_manifest.json
           + fetches dynamic media (Wikimedia Commons / Pixabay) into remotion-template/public/media/
  concat   — ffmpeg -c copy stitch of build/chunk_0.mp4..build/chunk_3.mp4 -> build/final_video.mp4
"""

import base64
import html
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from gomotion_pipeline import (
    apply_editorial_rules,
    fetch_gomotion_media,
    mix_soundtrack,
    report_editorial_metrics,
)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "project" / "manifest.json"
SCHEMA = ROOT / "templates" / "manifest_schema.json"
SYNCED = ROOT / "build" / "synced_manifest.json"
BUILD_DIR = ROOT / "build"
BUILD_IMG_DIR = ROOT / "public" / "build"
ASSETS = ROOT / "public" / "assets"
MEDIA_DIR = ROOT / "remotion-template" / "public" / "media"

FPS = 30
WORDS_LIMIT = 18
PAUSE_SEC = 0.12
TTS_SLEEP = 1.5
TTS_MAX_RETRIES = 3
TTS_MODEL = "gemini-2.5-flash-preview-tts"
DIRECTOR_MODEL = "gemini-2.5-flash"
VISION_MODEL = "gemini-2.5-flash"
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/models/{}:streamGenerateContent?key={}"
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
MIN_IMAGE_WIDTH = 1280
VISION_MIN_SCORE = 7
VISION_MAX_FALLBACKS = 3


def log(msg):
    print(f"[pipeline] {msg}", flush=True)


def gemini_api_keys():
    """Return ordered Gemini API keys for rotation: GEMINI_API_KEY_1/2/3, then GEMINI_API_KEY."""
    keys = []
    for i in (1, 2, 3):
        k = os.environ.get(f"GEMINI_API_KEY_{i}")
        if k:
            keys.append(k)
    if not keys and os.environ.get("GEMINI_API_KEY"):
        keys.append(os.environ["GEMINI_API_KEY"])
    return keys


def has_gemini_key():
    return len(gemini_api_keys()) > 0


def scenes_already_structured(scenes):
    """True if scenes already carry frame/audio structure (skip Gemini director pass)."""
    if not scenes:
        return False
    return all(
        s.get("audioFile") or s.get("startFrame") is not None
        for s in scenes
    )


def gemini_call(model, contents, response_mime_type=None, api_keys=None):
    keys = api_keys or gemini_api_keys()
    if not keys:
        raise RuntimeError(
            "no Gemini API keys configured (set GEMINI_API_KEY_1/2/3 or GEMINI_API_KEY)"
        )
    last_err = None
    for attempt in range(len(keys) * 3):
        key = keys[attempt % len(keys)]
        url = GEMINI_BASE.format(model, key)
        body = {"contents": contents}
        if response_mime_type:
            body["generationConfig"] = {"responseMimeType": response_mime_type}
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return resp.read().decode("utf-8")
        except Exception as e:
            last_err = e
            msg = str(e)
            if "429" in msg and attempt < len(keys) * 3 - 1:
                log(f"Gemini 429 on key index {attempt % len(keys)}, rotating")
                time.sleep(1)
                continue
            raise
    raise RuntimeError(f"Gemini call failed after key rotation: {last_err}")


def tts_audio(scene, api_key):
    """Generate PCM via gemini-2.5-flash-preview-tts, retry on 429.
    Falls back to edge-tts (en-US-AndrewNeural) on any HTTP error, 429 rate
    limit, timeout, or empty audio so prepare NEVER fails to produce a wav."""
    text = scene["sentence"]
    voice = scene.get("voice", "Puck")

    # 1) Primary: Gemini TTS
    contents = {
        "parts": [{"text": text}],
    }
    config = {
        "responseMimeType": "audio/L16",
        "speechConfig": {
            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}
        },
    }
    body = {"contents": [contents], "generationConfig": config}
    data = json.dumps(body).encode("utf-8")

    last_err = None
    for attempt in range(1, TTS_MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(
                GEMINI_BASE.format(TTS_MODEL, api_key),
                data=data,
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=180) as resp:
                pcm = resp.read()
            if pcm:
                return pcm
            last_err = RuntimeError("Gemini TTS returned empty audio")
        except Exception as e:
            last_err = e
            msg = str(e)
            if "429" in msg and attempt < TTS_MAX_RETRIES:
                wait = 2 * attempt
                log(f"TTS 429 on scene {scene['id']}, retry {attempt}/{TTS_MAX_RETRIES} in {wait}s")
                time.sleep(wait)
                continue
            break  # fall through to edge-tts fallback

    # 2) Fallback: edge-tts -> MP3 -> ffmpeg -> PCM WAV
    log(f"Gemini TTS unavailable for scene {scene['id']} ({last_err}); using edge-tts fallback (en-US-AndrewNeural)")
    return _edge_tts_pcm(text)


def _edge_tts_pcm(text, voice="en-US-AndrewNeural"):
    """Synthesize text to raw PCM (24000 Hz mono) via edge-tts + ffmpeg."""
    import tempfile
    import os

    tmp_dir = tempfile.mkdtemp()
    mp3_path = os.path.join(tmp_dir, "tts.mp3")
    wav_path = os.path.join(tmp_dir, "tts.wav")
    try:
        subprocess.run(
            ["edge-tts", "--voice", voice, "--text", text, "--write-media", mp3_path],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_path, "-ar", "24000", "-ac", "1", wav_path],
            check=True,
            capture_output=True,
        )
        with open(wav_path, "rb") as f:
            wav_bytes = f.read()
    finally:
        for p in (mp3_path, wav_path):
            try:
                os.remove(p)
            except OSError:
                pass
        try:
            os.rmdir(tmp_dir)
        except OSError:
            pass
    # Strip the 44-byte WAV header to yield raw PCM (matches Gemini audio/L16).
    return wav_bytes[44:] if len(wav_bytes) > 44 else wav_bytes


def pcm_to_wav(pcm, wav_path):
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "s16le",
            "-ar", "24000", "-ac", "1",
            "-i", "pipe:0",
            "-ar", "24000",
            str(wav_path),
        ],
        input=pcm,
        check=True,
        capture_output=True,
    )


def wav_duration(wav_path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(wav_path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def http_get_json(url, params=None, timeout=60, retries=3):
    """GET JSON with retry-with-backoff on HTTP 429 (Wikimedia rate limiting)."""
    query = urllib.parse.urlencode(params or {})
    full = f"{url}?{query}" if params else url
    headers = {
        "User-Agent": "SinkingAssetsRenderEngine/1.0 (https://github.com/jvis9999-droid/vd1; contact: vidrush@local)"
    }
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(full, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            last_err = e
            msg = str(e)
            if "429" in msg and attempt < retries - 1:
                wait = 2 * (attempt + 1)
                log(f"HTTP 429 on {url}, retrying in {wait}s (attempt {attempt+1}/{retries})")
                time.sleep(wait)
                continue
            raise
    raise RuntimeError(f"HTTP request failed after {retries} retries: {last_err}")


def wikimedia_search(query, limit=10):
    """Search Wikimedia Commons for landscape images matching query."""
    try:
        data = http_get_json(
            WIKIMEDIA_API,
            {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srnamespace": 6,  # File namespace
                "srlimit": limit,
                "format": "json",
            },
        )
        return data.get("query", {}).get("search", [])
    except Exception as e:
        log(f"Wikimedia search failed for '{query}': {e}")
        return []


def wikimedia_image_info(titles):
    """Get direct URL + dimensions for Wikimedia file titles."""
    if not titles:
        return []
    pipe = "|".join(titles)
    try:
        data = http_get_json(
            WIKIMEDIA_API,
            {
                "action": "query",
                "titles": pipe,
                "prop": "imageinfo",
                "iiprop": "url|size|extmetadata",
                "iiurlwidth": 1600,
                "format": "json",
            },
        )
        out = []
        for page in data.get("query", {}).get("pages", {}).values():
            for ii in page.get("imageinfo", []):
                out.append(
                    {
                        "url": ii.get("thumburl") or ii.get("url"),
                        "width": ii.get("width", 0),
                        "height": ii.get("height", 0),
                        "title": page.get("title", ""),
                    }
                )
        return out
    except Exception as e:
        log(f"Wikimedia imageinfo failed: {e}")
        return []


def fetch_best_image(query, api_key):
    """Fetch a hi-res landscape photo via Wikimedia Commons.

    Tries multiple query variations and retries persistently with exponential
    backoff on any error (including HTTP 429 rate limiting) so the cloud
    render reliably obtains a real photo even when the shared runner IP is
    throttled. Falls back to lower width thresholds if needed.
    """
    # Build a shortlist of 2-3 concrete-noun query variations (never sentences).
    words = query.split()
    queries = []
    if len(words) >= 2:
        queries.append(" ".join(words[:2]))
    queries.append(query)
    if len(words) >= 3:
        queries.append(" ".join(words[:3]))
    # De-dupe while preserving order.
    seen = set()
    queries = [q for q in queries if not (q in seen or seen.add(q))]

    width_floors = [MIN_IMAGE_WIDTH, 960, 640]  # relax resolution if needed

    headers = {
        "User-Agent": "SinkingAssetsRenderEngine/1.0 (https://github.com/jvis9999-droid/vd1; contact: vidrush@local)"
    }

    for floor in width_floors:
        for q in queries:
            # Search + pick a candidate, retrying on 429 / transient errors.
            titles = []
            last_err = None
            for attempt in range(6):
                try:
                    results = wikimedia_search(q)
                    titles = [r["title"] for r in results if r.get("title")]
                    break
                except Exception as e:
                    last_err = e
                    msg = str(e)
                    if "429" in msg and attempt < 5:
                        wait = min(30, 2 ** (attempt + 1))
                        log(f"Wikimedia search 429 for '{q}', retrying in {wait}s")
                        time.sleep(wait)
                        continue
                    break
            if not titles:
                continue

            infos = wikimedia_image_info(titles)
            candidates = [
                i
                for i in infos
                if i.get("url")
                and i.get("width", 0) >= floor
                and i.get("height", 0) > 0
                and i["width"] >= i["height"]
            ]
            if not candidates:
                continue
            candidates.sort(key=lambda i: i["width"], reverse=True)
            top = candidates[0]

            # Download the image, retrying on 429 / transient errors.
            for attempt in range(6):
                req = urllib.request.Request(top["url"], headers=headers)
                try:
                    with urllib.request.urlopen(req, timeout=90) as resp:
                        return resp.read()
                except Exception as e:
                    last_err = e
                    msg = str(e)
                    if "429" in msg and attempt < 5:
                        wait = min(30, 2 ** (attempt + 1))
                        log(f"Image download 429 for '{q}', retrying in {wait}s")
                        time.sleep(wait)
                        continue
                    break
    log(f"Image fetch failed for '{query}': {last_err}")
    return None


def image_to_data_uri(image_bytes):
    ext = mimetypes.guess_extension("image/jpeg") or ".jpg"
    mime = "image/jpeg"
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def verify_image_relevance(image_bytes, query, api_key):
    """Gemini 2.5 Flash Vision: score relevance 0-10. True if >= VISION_MIN_SCORE."""
    data_uri = image_to_data_uri(image_bytes)
    prompt = (
        f"You are a strict editorial image checker for a stickman finance animation. "
        f"The scene is about: '{query}'. "
        f"Rate this image's visual relevance to that topic from 0 to 10. "
        f"Return ONLY a single integer 0-10, no other text."
    )
    body = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(image_bytes).decode("utf-8")}},
                ]
            }
        ]
    }
    try:
        raw = gemini_call(VISION_MODEL, [body["contents"][0]], api_key=api_key)
        score = int("".join(c for c in raw.strip() if c.isdigit()) or "0")
        return score >= VISION_MIN_SCORE
    except Exception as e:
        log(f"Vision verification failed: {e}")
        return False


def save_reference_image(image_bytes, idx):
    """Save image bytes to public/build/img_XXXX.jpg and return path relative to ROOT."""
    BUILD_IMG_DIR.mkdir(parents=True, exist_ok=True)
    fname = f"img_{idx:04d}.jpg"
    fpath = BUILD_IMG_DIR / fname
    fpath.write_bytes(image_bytes)
    return str(fpath.relative_to(ROOT))


def svg_cartoon_fallback(prompt, idx):
    """Detailed multi-layered SVG cartoon backdrop fallback when image generation is offline."""
    width, height = 1920, 1080
    # Pick a warm editorial base color from the prompt
    base = "#EFE3CD"
    if "trading" in prompt.lower() or "wall street" in prompt.lower():
        base = "#D8D8D8"
    if "vault" in prompt.lower() or "bank" in prompt.lower():
        base = "#D4C7A8"
    if "easel" in prompt.lower() or "stage" in prompt.lower():
        base = "#D8C3A5"
    svg = f"""<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="vignette" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="100%" stop-color="#18181B" stop-opacity="0.18"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" fill="{base}"/>
  <rect width="{width}" height="700" fill="#F5EFDA" opacity="0.6"/>
  <rect x="0" y="700" width="{width}" height="380" fill="#8B5A2B"/>
  <rect x="100" y="120" width="700" height="420" fill="#FFFFFF" stroke="#18181B" stroke-width="6"/>
  <rect x="140" y="140" width="640" height="380" fill="#FAF7F0"/>
  <rect x="850" y="120" width="970" height="420" fill="#FFFFFF" stroke="#18181B" stroke-width="6"/>
  <rect x="870" y="140" width="910" height="380" fill="#FAF7F0"/>
  <text x="960" y="560" font-size="40" fill="#18181B" font-family="Georgia,serif" text-anchor="middle" font-weight="bold">Paper Billions Editorial Background</text>
  <rect width="{width}" height="{height}" fill="url(#vignette)"/>
</svg>"""
    ASSETS.mkdir(parents=True, exist_ok=True)
    fname = f"bg-scene-{idx:02d}.png"
    fpath = ASSETS / fname
    fpath.write_text(svg)
    return str(fpath.relative_to(ROOT))


def generate_bg_image(prompt, api_key, idx):
    """Generate a rich 16:9 flat-vector cartoon backdrop via Google's image generation endpoint.
    Returns path relative to ROOT (public/assets/bg-scene-N.png) or an SVG fallback.
    Never raises: on any failure, falls back to the local SVG cartoon backdrop."""
    try:
        ASSETS.mkdir(parents=True, exist_ok=True)
        fname = f"bg-scene-{idx:02d}.png"
        fpath = ASSETS / fname

        # Try imagen-3.0-generate-002 predict endpoint
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-002:predict?key={api_key}"
            body = {
                "instances": [{"prompt": prompt}],
                "parameters": {
                    "sampleCount": 1,
                    "aspectRatio": "16:9",
                    "safetySetting": [{"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_LOW_AND_ABOVE"}],
                },
            }
            data = json.dumps(body).encode("utf-8")
            req = urllib.request.Request(
                url, data=data, headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            predictions = raw.get("predictions", []) if isinstance(raw, dict) else []
            if predictions:
                b64 = predictions[0].get("bytesBase64Encoded") or predictions[0].get("imageBytesBase64")
                if b64:
                    fpath.write_bytes(base64.b64decode(b64))
                    return str(fpath.relative_to(ROOT))
        except Exception as e:
            log(f"Image generation endpoint failed for scene {idx}: {e}")

        # Fallback: detailed multi-layered SVG cartoon backdrop
        return svg_cartoon_fallback(prompt, idx)
    except Exception as e:
        log(f"Backdrop generation failed entirely for scene {idx}: {e}")
        # Last-resort fallback: write a minimal solid-color SVG
        try:
            ASSETS.mkdir(parents=True, exist_ok=True)
            fname = f"bg-scene-{idx:02d}.png"
            fpath = ASSETS / fname
            fpath.write_text(f'<svg width="1920" height="1080" xmlns="http://www.w3.org/2000/svg"><rect width="1920" height="1080" fill="#FAF7F0"/></svg>')
            return f"public/assets/{fname}"
        except Exception:
            return None


def refine_scenes_with_gemini(manifest, api_keys=None):
    """Gemini 2.5 Flash cloud validator: polishes poses, charts, and SFX.

    Splits >18-word sentences into two 5s scenes, matches stickman poses/expressions
    to line emotion, prevents consecutive duplicate layouts, and assigns accurate sfx.
    Returns the refined manifest dict. Raises on any API failure so the caller
    can fall back to the local project/manifest.json.
    """
    prompt = (
        "You are a cloud scene director for a stickman finance animation. "
        "Audit this manifest JSON and apply the Viral Script & Storyboard Standard. "
        f"1) Every sentence must be under {WORDS_LIMIT} words; split any >18-word sentence into two 5s scenes. "
        "2) Fact-check any dollar figures, percentages, or company claims; correct or soften dubious numbers. "
        "3) Match stickman poses/expressions to line emotion. "
        "4) Prevent consecutive duplicate layouts. "
        "5) Assign accurate sfx from: pop, whoosh, ding, pen_draw, thud. "
        "6) Keep templates stickman_scene / qr_midroll / qr_endcard. "
        "7) Add pattern_interrupt (character_callout / chart_focus / split_comparison / dialogue_banter) "
        "every 45–60s of cumulative runtime. "
        "8) On key historical or company scenes where a real photo/chart cutout would help, "
        'add a "bg_image_query" field: a short Wikimedia Commons / Pixabay-safe search query '
        '(e.g. "New York Stock Exchange trading floor", "Apple headquarters"). '
        "Return ONLY valid JSON matching the input schema, no markdown fences.\n\n"
        f"INPUT:\n{json.dumps(manifest, indent=2)}"
    )
    raw = gemini_call(DIRECTOR_MODEL, [{"parts": [{"text": prompt}]}],
                      response_mime_type="application/json", api_keys=api_keys)
    # Strip potential fences
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(raw)


def prepare(api_keys=None):
    """Build synced_manifest.json.

    Audio is delegated to scripts/build_audio.py (edge-tts default, ai-studio,
    or custom). The Gemini director pass is optional: skipped when no Gemini
    key is configured or when project/manifest.json already has structured
    scenes, in which case we fall straight through to build_audio.py.
    """
    api_keys = api_keys or gemini_api_keys()
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(MANIFEST.read_text())

    # a) Optional Cloud Scene Director pass (Gemini). Skipped when no Gemini key
    #    is configured or when project/manifest.json already has structured
    #    scenes; falls back to local project/manifest.json scenes.
    scenes = manifest.get("scenes", [])
    # Guard against empty scenes array (crash-proof).
    if not scenes:
        raise RuntimeError("project/manifest.json has no scenes; refusing to create a blank render")
    if api_keys and not scenes_already_structured(scenes) and manifest.get("engine_version") != "gomotion-2":
        log("Running Cloud Scene Director pass (gemini-2.5-flash)")
        try:
            refined = refine_scenes_with_gemini(manifest, api_keys)
            scenes = refined.get("scenes", scenes)
            manifest["scenes"] = scenes
            log("Gemini director pass applied successfully")
        except Exception as e:
            import traceback
            log(f"Gemini director pass failed ({e}); using local project/manifest.json scenes")
            traceback.print_exc()
            scenes = manifest.get("scenes", [])
    else:
        reason = "no Gemini API key configured" if not api_keys else "scenes already structured"
        log(f"Skipping Gemini director pass ({reason}); using local project/manifest.json scenes")

    # Apply location triggers, transition ratios, captions default, and graphic buffers.
    scenes = apply_editorial_rules(manifest, scenes)
    manifest["scenes"] = scenes
    manifest.setdefault("bottom_captions", False)

    # Persist (possibly refined) scenes so build_audio.py reads the current scene list.
    MANIFEST.write_text(json.dumps(manifest, indent=2))

    # b) Fetch dynamic media (Wikimedia Commons / Pixabay) for every scene
    #    into remotion-template/public/media/. Falls back to procedural SVG
    #    illustrations when offline. Never fails the pipeline.
    log("Fetching dynamic media for all scenes")
    try:
        fetch_gomotion_media(scenes)
    except Exception as e:
        log(f"Media fetch failed entirely: {e}; continuing without media")

    # Persist media assignments before build_audio.py rereads the manifest.
    manifest["scenes"] = scenes
    MANIFEST.write_text(json.dumps(manifest, indent=2))

    # c) Audio generation via scripts/build_audio.py (edge-tts default).
    #    Generates public/assets/<scene-id>.mp3 + .vtt and updates
    #    project/manifest.json with audioFile, startFrame, durationInFrames.
    log("Generating audio via scripts/build_audio.py")
    build_audio = ROOT / "scripts" / "build_audio.py"
    res = subprocess.run(
        [sys.executable, str(build_audio)],
        capture_output=True, text=True,
    )
    if res.stdout:
        print(res.stdout, end="")
    if res.returncode != 0:
        print(res.stderr, end="")
        raise RuntimeError(f"build_audio.py failed (exit {res.returncode})")

    # Re-read the audio-synced manifest.
    manifest = json.loads(MANIFEST.read_text())
    synced_scenes = manifest.get("scenes", [])
    if not synced_scenes:
        raise RuntimeError("Audio sync produced no scenes; refusing to create a blank render")
    cursor = int(manifest.get("totalFrames") or 0)
    if cursor == 0 and synced_scenes:
        cursor = sum(int(s.get("durationInFrames", 0)) for s in synced_scenes)
    report_editorial_metrics(synced_scenes)

    # Concatenate all per-scene narration into a single full_narration.mp3
    # so Remotion can play one continuous <Audio> track in sync with scenes.
    audio_files = [ASSETS / f"{s.get('id', f'scene-{i+1}')}.mp3" for i, s in enumerate(synced_scenes)]
    existing_audio = [str(a) for a in audio_files if a.exists()]
    if existing_audio:
        concat_list = BUILD_DIR / "audio_concat.txt"
        with open(concat_list, "w") as f:
            for af in existing_audio:
                f.write(f"file '{af}'\n")
        full_audio = ASSETS / "full_narration.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", str(concat_list), "-c", "copy", str(full_audio),
            ],
            check=True, capture_output=True,
        )
        log(f"Concatenated {len(existing_audio)} audio files -> {full_audio}")
    else:
        full_audio = None
        log("No per-scene audio files found; skipping concatenation")

    if full_audio:
        full_audio = mix_soundtrack(full_audio, synced_scenes, cursor, manifest.get("fps", FPS))

    synced_manifest = {
        **manifest,
        "scenes": synced_scenes,
        "totalFrames": cursor,
    }
    if full_audio:
        # Store audioFile relative to public/ (what staticFile() resolves from),
        # not relative to project root.
        audio_rel = str(full_audio.relative_to(ROOT))
        if audio_rel.startswith("public/"):
            audio_rel = audio_rel[len("public/"):]
        synced_manifest["audioFile"] = audio_rel
    SYNCED.write_text(json.dumps(synced_manifest, indent=2))
    log(f"Wrote build/synced_manifest.json — {len(synced_scenes)} scenes, {cursor} frames total")

    # Also write remotion-template/src/manifest-data.ts for MainDoc.tsx import.
    scenes_ts = []
    for s in synced_scenes:
        # Strip public/ prefix from audioFile so staticFile() works correctly
        scene_audio = str(s.get("audioFile", "")).replace("\\", "/")
        if scene_audio.startswith("public/"):
            scene_audio = scene_audio[len("public/"):]
        # Preserve the complete scene contract: component, titles, quote, map
        # coordinates, chart data, legal highlighting, media, and accent props.
        entry = dict(s)
        entry.update({
            "id": s.get("id", ""),
            "component": s.get("component") or "KineticQuoteCard",
            "sentence": s.get("sentence", s.get("narration", s.get("text", ""))),
            "audioFile": scene_audio,
            "startFrame": s.get("startFrame", 0),
            "durationInFrames": s.get("durationInFrames", 0),
            "chartPeakFrame": s.get("chartPeakFrame", 0),
            "template": s.get("template", "stickman_scene"),
        })
        scenes_ts.append(entry)
    theme = manifest.get("theme", {})
    duration_in_frames = cursor if cursor > 0 else manifest.get("durationInFrames", 0)
    fps = manifest.get("fps", 30)
    ts_content = f"""// Auto-generated by scripts/cloud_pipeline.py - do not edit manually
export type Scene = {{
  id: string;
  sentence: string;
  audioFile: string;
  startFrame: number;
  durationInFrames: number;
  chartPeakFrame: number;
  template: "stickman_scene" | "qr_midroll" | "qr_endcard";
  [key: string]: any;
}};

export const scenes: Scene[] = {json.dumps(scenes_ts, indent=2)};

export const theme = {json.dumps(theme, indent=2)};

export const durationInFrames = {duration_in_frames};

export const fps = {fps};
"""
    # Write to remotion-template/src/manifest-data.ts so MainDoc.tsx can import it.
    MANIFEST_DATA_TS = ROOT.joinpath("remotion-template", "src", "manifest-data.ts")
    MANIFEST_DATA_TS.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_DATA_TS.write_text(ts_content)
    log(f"Wrote remotion-template/src/manifest-data.ts — {len(scenes_ts)} scenes")



def procedural_media_fallback(scene, idx, query):
    """Write a rich, high-contrast editorial SVG when no real photo is available."""
    component = scene.get("component", "KineticQuoteCard")
    label = html.escape((scene.get("title") or query or "FOREST CITY").upper())
    if component == "InteractiveMapPin":
        artwork = """
  <path d="M0 250 L420 190 L690 320 L990 240 L1230 330 L1550 210 L1920 270 L1920 0 L0 0Z" fill="#294A3C"/>
  <path d="M0 720 L330 630 L620 760 L940 660 L1280 790 L1580 640 L1920 730 L1920 1080 L0 1080Z" fill="#1C3C34"/>
  <path d="M0 520 C420 390 720 640 1080 470 S1620 360 1920 490" fill="none" stroke="#38BDF8" stroke-width="90" opacity=".42"/>
  <path d="M240 840 L720 560 L1110 610 L1540 350" fill="none" stroke="#F59E0B" stroke-width="10" stroke-dasharray="24 18"/>
  <circle cx="1110" cy="610" r="170" fill="none" stroke="#F59E0B" stroke-width="12" opacity=".28"/>
  <circle cx="1110" cy="610" r="100" fill="none" stroke="#F59E0B" stroke-width="14" opacity=".55"/>
  <circle cx="1110" cy="610" r="34" fill="#F59E0B"/>
  <circle cx="1110" cy="610" r="12" fill="#FFFFFF"/>
"""
    elif component == "AnimatedBarChart":
        artwork = """
  <g opacity=".9"><line x1="260" y1="820" x2="1700" y2="820" stroke="#8B949E" stroke-width="5"/>
  <line x1="260" y1="250" x2="260" y2="820" stroke="#8B949E" stroke-width="5"/>
  <rect x="410" y="300" width="220" height="520" fill="#F59E0B"/>
  <rect x="790" y="650" width="220" height="170" fill="#EF4444"/>
  <rect x="1170" y="740" width="220" height="80" fill="#F0F6FC"/>
  <path d="M480 260 L870 560 L1260 700 L1580 790" fill="none" stroke="#EF4444" stroke-width="16"/>
  <circle cx="480" cy="260" r="18" fill="#FFFFFF"/><circle cx="870" cy="560" r="18" fill="#FFFFFF"/><circle cx="1260" cy="700" r="18" fill="#FFFFFF"/></g>
"""
    elif component == "LegalDocHighlight":
        artwork = """
  <g transform="rotate(-5 960 540)"><rect x="460" y="170" width="1000" height="730" fill="#E7E0D2" opacity=".94"/>
  <rect x="540" y="250" width="560" height="34" fill="#263445"/>
  <rect x="540" y="340" width="760" height="20" fill="#64748B"/><rect x="540" y="400" width="690" height="20" fill="#64748B"/>
  <rect x="540" y="460" width="740" height="20" fill="#64748B"/><rect x="540" y="540" width="510" height="52" fill="#F59E0B" opacity=".78"/>
  <rect x="540" y="650" width="700" height="20" fill="#64748B"/><rect x="540" y="710" width="610" height="20" fill="#64748B"/>
  <circle cx="1320" cy="760" r="86" fill="none" stroke="#EF4444" stroke-width="16"/><path d="M1260 760 L1380 760" stroke="#EF4444" stroke-width="14"/></g>
"""
    else:
        artwork = """
  <circle cx="1510" cy="230" r="110" fill="#F59E0B" opacity=".65"/>
  <path d="M0 830 L1920 830" stroke="#38BDF8" stroke-width="110" opacity=".24"/>
  <g fill="#26384A" stroke="#8B949E" stroke-width="4">
  <rect x="120" y="430" width="250" height="400"/><rect x="420" y="250" width="280" height="580"/>
  <rect x="760" y="370" width="230" height="460"/><rect x="1050" y="170" width="300" height="660"/>
  <rect x="1410" y="390" width="260" height="440"/></g>
  <g fill="#F59E0B" opacity=".78"><rect x="480" y="320" width="42" height="48"/><rect x="570" y="320" width="42" height="48"/>
  <rect x="1110" y="250" width="48" height="54"/><rect x="1220" y="250" width="48" height="54"/>
  <rect x="1110" y="350" width="48" height="54"/><rect x="1220" y="350" width="48" height="54"/>
  <rect x="1470" y="470" width="48" height="54"/><rect x="1570" y="470" width="48" height="54"/></g>
  <path d="M90 900 L1790 900" stroke="#F59E0B" stroke-width="8" stroke-dasharray="36 22"/>
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
  <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1D3347"/><stop offset="1" stop-color="#0D1117"/></linearGradient>
  <pattern id="grid" width="120" height="120" patternUnits="userSpaceOnUse"><path d="M120 0H0V120" fill="none" stroke="#F59E0B" stroke-width="2" opacity=".13"/></pattern></defs>
  <rect width="1920" height="1080" fill="url(#bg)"/><rect width="1920" height="1080" fill="url(#grid)"/>
  {artwork}
  <rect x="70" y="70" width="20" height="120" fill="#F59E0B"/>
  <text x="120" y="130" fill="#F59E0B" font-family="Arial,sans-serif" font-size="34" font-weight="700" letter-spacing="5">SINKING ASSETS / VISUAL EVIDENCE</text>
  <text x="120" y="185" fill="#F0F6FC" font-family="Arial,sans-serif" font-size="46" font-weight="900">{label}</text>
</svg>"""
    fpath = MEDIA_DIR / f"scene_{idx:02d}_fallback.svg"
    fpath.write_text(svg, encoding="utf-8")
    return f"media/{fpath.name}"


def fetch_scene_media(scenes):
    """Guarantee a topic-relevant local image for every scene.

    Wikimedia Commons is attempted first with short concrete-noun queries. A
    high-contrast procedural editorial SVG is written whenever search, download,
    or validation fails, so no scene ever receives an empty media path.
    """
    if not scenes:
        raise RuntimeError("No scenes supplied to media fetch")
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    for idx, scene in enumerate(scenes):
        scene_number = idx + 1
        query = (
            scene.get("search_query")
            or scene.get("bg_image_query")
            or scene.get("title")
            or scene.get("visual_subject")
            or "Forest City skyline"
        )
        concrete_query = " ".join(str(query).split()[:3]) or "city skyline"
        photo_path = MEDIA_DIR / f"scene_{scene_number}.jpg"
        media_path = None
        try:
            media_bytes = fetch_best_image(concrete_query, None)
            if media_bytes and len(media_bytes) > 4096:
                photo_path.write_bytes(media_bytes)
                media_path = f"media/{photo_path.name}"
                scene["media_type"] = "photo"
                log(f"Wikimedia photo for scene {scene_number}: '{concrete_query}' -> {media_path}")
        except Exception as exc:
            log(f"Wikimedia failed for scene {scene_number} ('{concrete_query}'): {exc}")
        if not media_path:
            media_path = procedural_media_fallback(scene, scene_number, concrete_query)
            scene["media_type"] = "procedural_svg"
            log(f"Procedural high-contrast media for scene {scene_number} -> {media_path}")
        scene["media"] = media_path
        scene["visual_subject"] = scene.get("visual_subject") or concrete_query
        if idx < len(scenes) - 1:
            time.sleep(1)


def concat():
    log("Starting concat mode")
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    inputs = [BUILD_DIR / f"chunk_{i}.mp4" for i in range(4)]
    missing = [str(p) for p in inputs if not p.exists()]
    if missing:
        log(f"Missing chunks: {missing}")
        sys.exit(1)

    list_file = BUILD_DIR / "chunks.txt"
    with open(list_file, "w") as f:
        for p in inputs:
            f.write(f"file '{p}'\n")

    out = BUILD_DIR / "final_video.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
         "-c", "copy", str(out)],
        check=True,
    )
    log(f"Wrote {out}")


def main():
    if len(sys.argv) < 2:
        print("Usage: cloud_pipeline.py <prepare|concat>", flush=True)
        sys.exit(2)
    mode = sys.argv[1]
    if mode == "prepare":
        prepare(gemini_api_keys())
    elif mode == "concat":
        concat()
    else:
        print(f"Unknown mode: {mode}", flush=True)
        sys.exit(2)


if __name__ == "__main__":
    main()
