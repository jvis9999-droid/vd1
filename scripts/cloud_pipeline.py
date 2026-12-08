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
import json
import mimetypes
import os
import re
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
FULLSCREEN_GRAPHICS = {
    "ThesisStatementCard", "SilhouetteTerritoryMap", "ActorNodeBoard",
    "TelemetryCurveAndGauge", "AnimatedBarChart", "KineticQuoteCard",
    "InteractiveMapPin", "LegalDocHighlight",
}
REAL_MEDIA_COMPONENTS = {
    "PunchInStatCounter", "TranslucentZoneOverlay", "SplitChecklistPanel",
    "AnnotatedBrollFrame",
}
MIN_REAL_SCENES_BETWEEN_GRAPHICS = 2
TTS_PRONUNCIATION_MAP = {"ghost": "gohst", "instant": "in-stunt"}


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
    for source, replacement in TTS_PRONUNCIATION_MAP.items():
        text = re.sub(rf"\b{re.escape(source)}\b", replacement, text, flags=re.IGNORECASE)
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


def image_to_data_uri(image_bytes):
    ext = mimetypes.guess_extension("image/jpeg") or ".jpg"
    mime = "image/jpeg"
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def save_reference_image(image_bytes, idx):
    """Save image bytes to public/build/img_XXXX.jpg and return path relative to ROOT."""
    BUILD_IMG_DIR.mkdir(parents=True, exist_ok=True)
    fname = f"img_{idx:04d}.jpg"
    fpath = BUILD_IMG_DIR / fname
    fpath.write_bytes(image_bytes)
    return str(fpath.relative_to(ROOT))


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


def validate_editorial_pacing(scenes):
    """Reject placeholders, recycled narration, and graphics-heavy pacing."""
    if not scenes:
        raise ValueError("Manifest contains no scenes")
    narrations = {}
    graphic_count = 0
    previous_graphic = None
    for index, scene in enumerate(scenes):
        scene_id = scene.get("id", f"scene-{index + 1}")
        sentence = str(scene.get("sentence") or scene.get("narration") or "").strip()
        if not sentence:
            raise ValueError(f"{scene_id}: missing narration")
        normalized = re.sub(r"[^a-z0-9]+", " ", sentence.lower()).strip()
        if normalized in narrations:
            raise ValueError(f"{scene_id}: narration duplicates {narrations[normalized]}")
        narrations[normalized] = scene_id
        visible_text = " ".join(str(scene.get(key, "")) for key in ("title", "label", "sentence"))
        if "buffer scene" in visible_text.lower() or str(scene.get("title", "")).strip().upper() == "BUFFER":
            raise ValueError(f"{scene_id}: placeholder text is forbidden")

        graphic = scene.get("component") in FULLSCREEN_GRAPHICS or scene.get("media_type") == "graphic"
        if graphic:
            graphic_count += 1
            if previous_graphic is not None:
                real_between = sum(
                    s.get("component") not in FULLSCREEN_GRAPHICS and s.get("media_type") != "graphic"
                    for s in scenes[previous_graphic + 1:index]
                )
                if real_between < MIN_REAL_SCENES_BETWEEN_GRAPHICS:
                    raise ValueError(
                        f"{scene_id}: only {real_between} real-media scenes after "
                        f"{scenes[previous_graphic].get('id')}; need at least 2"
                    )
            previous_graphic = index
        elif scene.get("component") not in REAL_MEDIA_COMPONENTS and scene.get("media_type") not in ("photo", "video", "broll"):
            raise ValueError(f"{scene_id}: non-graphic scene must use real video/photo media")

    if graphic_count * 4 > len(scenes):
        raise ValueError(
            f"75/25 pacing violated: {graphic_count}/{len(scenes)} graphics; "
            "full-screen graphics cannot exceed 25%"
        )
    log(
        f"Validated {len(scenes) - graphic_count}/{len(scenes)} real-media scenes, "
        f"{graphic_count} graphics, unique narration, and 2-scene graphic spacing"
    )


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

    # Normalize editorial metadata, then enforce the master-template contract.
    scenes = apply_editorial_rules(manifest, scenes)
    validate_editorial_pacing(scenes)
    manifest["scenes"] = scenes
    manifest.setdefault("bottom_captions", False)

    # Persist (possibly refined) scenes so build_audio.py reads the current scene list.
    MANIFEST.write_text(json.dumps(manifest, indent=2))

    # b) Fetch licensed real media. Missing media fails loudly instead of
    #    producing irrelevant procedural wireframes or blank scenes.
    log("Fetching dynamic real media for all scenes")
    try:
        fetch_gomotion_media(scenes)
    except Exception as e:
        raise RuntimeError(f"Real-media fetch failed; refusing a blank/procedural render: {e}") from e

    # Point the thumbnail at a real available STILL image so the 1280x720 still
    # never 404s and never hands an .mp4 to Remotion's <Img> (scene 1 is often a
    # full-screen graphic with no media).
    thumb = manifest.get("thumbnail", {}) or {}
    image_exts = (".jpg", ".jpeg", ".png", ".webp")
    real_image = ""
    for s in scenes:
        m = str(s.get("media") or "")
        if m and m.lower().endswith(image_exts) and not m.endswith("_fallback.svg"):
            real_image = m
            break
    if not real_image:
        # No still assigned; fall back to an extracted poster frame of a video.
        for s in scenes:
            poster = str(s.get("poster") or "")
            if poster and poster.lower().endswith(image_exts) and not poster.endswith("_fallback.svg"):
                real_image = poster
                break
    if not real_image:
        log("Thumbnail has no still image available; rendering with the graphic fallback")
    thumb["image"] = real_image
    manifest["thumbnail"] = thumb
    log(f"Thumbnail image set to {real_image or '(none)'}")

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
    validate_editorial_pacing(synced_scenes)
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

    # Write ATTRIBUTION.txt — source credits for every real-media scene.
    attr_lines = ["VIDRUSH / GOMOTION — MEDIA ATTRIBUTION", "=" * 52, ""]
    for s in synced_scenes:
        if s.get("media_type") in ("photo", "video") and s.get("media_source"):
            attr_lines.append(f"{s.get('id', '?')}: {s['media_source']}")
    attr_lines.append("")
    attr_lines.append("Licenses: Wikimedia Commons / Pexels / Pixabay — Public domain, CC0, CC-BY-3.0, CC-BY-4.0 only.")
    attr_lines.append("NC, ND, CC-BY-SA, All Rights Reserved, and watermarked stock domains are rejected.")
    (ROOT / "ATTRIBUTION.txt").write_text("\n".join(attr_lines), encoding="utf-8")
    log("Wrote ATTRIBUTION.txt")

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
