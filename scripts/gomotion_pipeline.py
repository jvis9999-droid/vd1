#!/usr/bin/env python3
"""GoMotion editorial, media, thumbnail-support, and sound-design helpers.

Runs inside the GitHub Actions cloud pipeline. No paid media or local rendering.
"""

import html
import json
import math
import os
import random
import shutil
import struct
import subprocess
import time
import urllib.parse
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ASSETS = ROOT / "project" / "assets"
MEDIA_DIR = ROOT / "remotion-template" / "public" / "media"
ASSETS = ROOT / "public" / "assets"
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "VidRushGoMotion/2.0 (https://github.com/jvis9999-droid/vd1)"
FULLSCREEN_GRAPHICS = {
    "SilhouetteTerritoryMap", "ThesisStatementCard", "ActorNodeBoard",
    "TelemetryCurveAndGauge", "KineticQuoteCard", "InteractiveMapPin",
    "AnimatedBarChart", "LegalDocHighlight",
}
TRANSITIONS = ["snap", "snap", "dissolve", "snap", "snap", "wipe", "snap", "snap", "dissolve", "snap"]


def log(message):
    print(f"[gomotion] {message}", flush=True)


def request_bytes(url, headers=None, timeout=90, retries=3):
    merged = {"User-Agent": USER_AGENT, **(headers or {})}
    last_error = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=merged), timeout=timeout) as response:
                return response.read(), response.headers.get("Content-Type", "")
        except Exception as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Download failed: {last_error}")


def request_json(url, params=None, headers=None):
    full_url = f"{url}?{urllib.parse.urlencode(params or {})}" if params else url
    raw, _ = request_bytes(full_url, headers=headers, timeout=60)
    return json.loads(raw.decode("utf-8"))


def short_query(scene):
    value = (
        scene.get("media_query") or scene.get("search_query")
        or scene.get("bg_image_query") or scene.get("title")
        or scene.get("visual_subject") or "city skyline"
    )
    return " ".join(str(value).split()[:3]) or "city skyline"


def video_path(path):
    return str(path).lower().endswith((".mp4", ".webm", ".mov"))


def write_poster(video, destination):
    try:
        subprocess.run([
            "ffmpeg", "-y", "-ss", "0.5", "-i", str(video),
            "-frames:v", "1", "-q:v", "2", str(destination),
            "-hide_banner", "-loglevel", "error",
        ], check=True, capture_output=True)
        return destination if destination.exists() else None
    except Exception:
        return None


def transcode_video(source, destination):
    """Transcode any video to H.264 30fps MP4 for Remotion <OffthreadVideo>."""
    try:
        subprocess.run([
            "ffmpeg", "-y", "-i", str(source),
            "-c:v", "libx264", "-preset", "fast", "-crf", "28",
            "-r", "30", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart",
            str(destination),
            "-hide_banner", "-loglevel", "error",
        ], check=True, capture_output=True)
        return destination if destination.exists() else None
    except Exception:
        return None


def image_extension(content_type, url):
    mime = (content_type or "").lower()
    if "png" in mime:
        return ".png"
    if "webp" in mime:
        return ".webp"
    suffix = Path(urllib.parse.urlparse(url).path).suffix.lower()
    return suffix if suffix in (".jpg", ".jpeg", ".png", ".webp") else ".jpg"


def local_asset(scene, index, query):
    explicit = scene.get("media_file") or scene.get("local_media")
    candidates = []
    if explicit and PROJECT_ASSETS.exists():
        candidate = (PROJECT_ASSETS / str(explicit)).resolve()
        if PROJECT_ASSETS.resolve() in candidate.parents and candidate.is_file():
            candidates.append(candidate)
    if not candidates and PROJECT_ASSETS.exists():
        tokens = [scene.get("id", "").lower()] + [token for token in query.lower().split() if len(token) > 2]
        for path in sorted(PROJECT_ASSETS.iterdir()):
            if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm", ".mov"):
                if any(token and token in path.stem.lower() for token in tokens):
                    candidates.append(path)
                    break
    if not candidates:
        return None
    source = candidates[0]
    destination = MEDIA_DIR / f"scene_{index:02d}{source.suffix.lower()}"
    shutil.copyfile(source, destination)
    asset = {
        "media": f"media/{destination.name}",
        "media_type": "video" if video_path(destination) else "photo",
        "media_source": f"LOCAL ARCHIVE / {source.name}",
    }
    if video_path(destination):
        poster = write_poster(destination, MEDIA_DIR / f"scene_{index:02d}_poster.jpg")
        if poster:
            asset["poster"] = f"media/{poster.name}"
    return asset


def license_allowed(value):
    license_name = value.lower().strip()
    if not license_name or any(term in license_name for term in ("nc", "nd", "sa", "all rights")):
        return False
    return "cc0" in license_name or "public domain" in license_name or license_name.startswith("cc by") or license_name.startswith("cc-by")


def wikimedia_asset(query, index):
    try:
        results = request_json(WIKIMEDIA_API, {
            "action": "query", "list": "search", "srsearch": query,
            "srnamespace": 6, "srlimit": 8, "format": "json",
        }).get("query", {}).get("search", [])
        titles = [result["title"] for result in results if result.get("title")]
        if not titles:
            return None
        pages = request_json(WIKIMEDIA_API, {
            "action": "query", "titles": "|".join(titles), "prop": "imageinfo",
            "iiprop": "url|size|extmetadata", "iiurlwidth": 1600, "format": "json",
        }).get("query", {}).get("pages", {}).values()
        candidates = []
        for page in pages:
            for info in page.get("imageinfo", []):
                metadata = info.get("extmetadata", {})
                license_name = metadata.get("LicenseShortName", {}).get("value", "")
                if not license_allowed(license_name):
                    continue
                if info.get("width", 0) >= 960 and info.get("height", 0) > 0 and info["width"] >= info["height"]:
                    candidates.append((info, page.get("title", "COMMONS"), license_name))
        if not candidates:
            return None
        info, title, license_name = max(candidates, key=lambda item: item[0].get("width", 0))
        url = info.get("thumburl") or info.get("url")
        raw, content_type = request_bytes(url)
        if len(raw) < 4096:
            return None
        extension = image_extension(content_type, url)
        destination = MEDIA_DIR / f"scene_{index:02d}{extension}"
        destination.write_bytes(raw)
        clean_title = title.removeprefix("File:")[:86]
        return {
            "media": f"media/{destination.name}", "media_type": "photo",
            "media_source": f"WIKIMEDIA COMMONS / {license_name.upper()} / {clean_title}",
        }
    except Exception as exc:
        log(f"Wikimedia '{query}' unavailable: {exc}")
        return None


def pexels_asset(query, index, want_video):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    try:
        headers = {"Authorization": key}
        if want_video:
            data = request_json("https://api.pexels.com/videos/search", {
                "query": query, "per_page": 8, "orientation": "landscape", "size": "medium",
            }, headers)
            videos = data.get("videos", [])
            files = [file for video in videos for file in video.get("video_files", []) if file.get("link")]
            if not files:
                return None
            chosen = max(files, key=lambda file: file.get("width", 0))
            url = chosen["link"]
            raw, _ = request_bytes(url, timeout=180)
            destination = MEDIA_DIR / f"scene_{index:02d}.mp4"
            destination.write_bytes(raw)
            poster = write_poster(destination, MEDIA_DIR / f"scene_{index:02d}_poster.jpg")
            asset = {"media": f"media/{destination.name}", "media_type": "video", "media_source": "PEXELS VIDEO"}
            if poster:
                asset["poster"] = f"media/{poster.name}"
            return asset
        data = request_json("https://api.pexels.com/v1/search", {
            "query": query, "per_page": 8, "orientation": "landscape", "size": "large",
        }, headers)
        photos = data.get("photos", [])
        if not photos:
            return None
        photo = photos[0]
        url = photo.get("src", {}).get("large2x") or photo.get("src", {}).get("original")
        raw, content_type = request_bytes(url)
        destination = MEDIA_DIR / f"scene_{index:02d}{image_extension(content_type, url)}"
        destination.write_bytes(raw)
        return {"media": f"media/{destination.name}", "media_type": "photo", "media_source": f"PEXELS / {photo.get('photographer', 'CONTRIBUTOR')}"}
    except Exception as exc:
        log(f"Pexels '{query}' unavailable: {exc}")
        return None


def pixabay_asset(query, index, want_video):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    try:
        if want_video:
            data = request_json("https://pixabay.com/api/videos/", {
                "key": key, "q": query, "per_page": 8, "safesearch": "true",
            })
            hits = data.get("hits", [])
            if not hits:
                return None
            videos = hits[0].get("videos", {})
            chosen = videos.get("large") or videos.get("medium") or videos.get("small")
            if not chosen or not chosen.get("url"):
                return None
            raw, _ = request_bytes(chosen["url"], timeout=180)
            destination = MEDIA_DIR / f"scene_{index:02d}.mp4"
            destination.write_bytes(raw)
            poster = write_poster(destination, MEDIA_DIR / f"scene_{index:02d}_poster.jpg")
            asset = {"media": f"media/{destination.name}", "media_type": "video", "media_source": "PIXABAY VIDEO"}
            if poster:
                asset["poster"] = f"media/{poster.name}"
            return asset
        data = request_json("https://pixabay.com/api/", {
            "key": key, "q": query, "per_page": 8, "image_type": "photo",
            "orientation": "horizontal", "safesearch": "true",
        })
        hits = data.get("hits", [])
        if not hits:
            return None
        hit = hits[0]
        url = hit.get("largeImageURL") or hit.get("webformatURL")
        raw, content_type = request_bytes(url)
        destination = MEDIA_DIR / f"scene_{index:02d}{image_extension(content_type, url)}"
        destination.write_bytes(raw)
        return {"media": f"media/{destination.name}", "media_type": "photo", "media_source": f"PIXABAY / {hit.get('user', 'CONTRIBUTOR')}"}
    except Exception as exc:
        log(f"Pixabay '{query}' unavailable: {exc}")
        return None


def procedural_asset(scene, index, query):
    label = html.escape((scene.get("title") or query).upper())
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">
<defs><pattern id="g" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#00D2FF" opacity=".09"/></pattern></defs>
<rect width="1920" height="1080" fill="#0B0E14"/><rect width="1920" height="1080" fill="url(#g)"/>
<circle cx="1500" cy="260" r="150" fill="#00D2FF" opacity=".22"/>
<g fill="#131822" stroke="#00D2FF" stroke-width="4"><rect x="180" y="420" width="280" height="450"/><rect x="540" y="230" width="330" height="640"/><rect x="960" y="380" width="260" height="490"/><rect x="1300" y="150" width="340" height="720"/></g>
<path d="M100 910H1800" stroke="#00D2FF" stroke-width="8" stroke-dasharray="30 22"/>
<text x="100" y="140" fill="#00D2FF" font-family="Arial,sans-serif" font-size="34" font-weight="700" letter-spacing="5">VIDRUSH / VISUAL EVIDENCE</text>
<text x="100" y="200" fill="#F8FAFC" font-family="Arial,sans-serif" font-size="52" font-weight="900">{label}</text></svg>'''
    destination = MEDIA_DIR / f"scene_{index:02d}_fallback.svg"
    destination.write_text(svg, encoding="utf-8")
    return {"media": f"media/{destination.name}", "media_type": "procedural_svg", "media_source": "GOMOTION STUDIO / PROCEDURAL FALLBACK"}


def fetch_gomotion_media(scenes):
    if not scenes:
        raise RuntimeError("No scenes supplied to GoMotion media fetch")
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    for index, scene in enumerate(scenes, 1):
        if scene.get("component") in FULLSCREEN_GRAPHICS or scene.get("media_type") == "graphic":
            scene["media"] = ""
            scene["media_type"] = "graphic"
            scene["media_source"] = "GOMOTION STUDIO / ORIGINAL VECTOR"
            continue
        query = short_query(scene)
        want_video = scene.get("media_kind") == "video" or scene.get("media_type") in ("video", "broll")
        asset = local_asset(scene, index, query)
        providers = (pexels_asset, pixabay_asset, wikimedia_asset) if want_video else (wikimedia_asset, pexels_asset, pixabay_asset)
        for provider in providers:
            if asset:
                break
            asset = provider(query, index, want_video) if provider is not wikimedia_asset else provider(query, index)
        if not asset:
            asset = procedural_asset(scene, index, query)
        scene.update(asset)
        scene["media_query"] = query
        log(f"Scene {index}: {asset['media_type']} / {query} / {asset['media_source']}")
        time.sleep(0.35)

    # Transcode any downloaded WebM/Ogg to H.264 30fps MP4 for Remotion.
    for index, scene in enumerate(scenes, 1):
        media = scene.get("media", "")
        if not media or scene.get("media_type") != "video":
            continue
        src = MEDIA_DIR / media.replace("media/", "")
        if not src.exists():
            continue
        if src.suffix.lower() in (".webm", ".ogg", ".mov"):
            mp4 = src.with_suffix(".mp4")
            if transcode_video(src, mp4):
                scene["media"] = f"media/{mp4.name}"
                scene["media_source"] = scene.get("media_source", "") + " (H.264 30fps)"
                try:
                    src.unlink()
                except OSError:
                    pass
                log(f"Transcoded {src.name} -> {mp4.name}")


def location_map_scene(scene, config):
    mode = config.get("mode", "beacon")
    label = config.get("location") or config.get("label") or scene.get("location") or "NEW LOCATION"
    sentence = config.get("sentence") or (f"{label}. The spatial relationship matters here." if mode == "route" else f"{label}. Let's establish exactly where this is.")
    return {
        "id": f"{scene.get('id', 'scene')}-location",
        "component": "SilhouetteTerritoryMap", "mode": mode,
        "location": label, "region": config.get("region", label),
        "fromLabel": config.get("fromLabel", config.get("from", "POINT A")),
        "toLabel": config.get("toLabel", config.get("to", "POINT B")),
        "distance": config.get("distance", "SPATIAL RELATIONSHIP"),
        "relationship": config.get("relationship", "GEOGRAPHIC CONNECTION"),
        "sentence": sentence, "durationInFrames": 135,
        "media_type": "graphic", "bottom_caption": False, "transition": "dissolve",
    }


def apply_editorial_rules(manifest, scenes):
    library = manifest.get("location_library", {})
    expanded = []
    for index, scene in enumerate(scenes):
        expanded.append(scene)
        if scene.get("component") == "SilhouetteTerritoryMap":
            continue
        trigger = scene.get("location_trigger")
        sentence = scene.get("sentence", "").lower()
        if not trigger:
            for name, config in library.items():
                if name.lower() in sentence:
                    trigger = config
                    break
        if not trigger:
            continue
        next_scene = scenes[index + 1] if index + 1 < len(scenes) else {}
        if next_scene.get("component") == "SilhouetteTerritoryMap":
            continue
        config = trigger if isinstance(trigger, dict) else library.get(trigger, {"location": str(trigger)})
        expanded.append(location_map_scene(scene, config))
    for index, scene in enumerate(expanded):
        scene.setdefault("transition", TRANSITIONS[index % len(TRANSITIONS)])
        scene.setdefault("bottom_caption", False)
    previous_graphic = False
    real_between = 0
    for scene in expanded:
        graphic = scene.get("component") in FULLSCREEN_GRAPHICS or scene.get("media_type") == "graphic"
        if graphic:
            previous_graphic = True
            real_between = 0
        elif previous_graphic:
            real_between += 1
    return expanded


def report_editorial_metrics(scenes):
    total = max(1, len(scenes))
    graphics = sum(scene.get("component") in FULLSCREEN_GRAPHICS or scene.get("media_type") == "graphic" for scene in scenes)
    map_frames = sum(scene.get("durationInFrames", 0) for scene in scenes if scene.get("component") == "SilhouetteTerritoryMap")
    total_frames = max(1, sum(scene.get("durationInFrames", 0) for scene in scenes))
    log(f"Media mix: {100 * (total - graphics) / total:.1f}% real-media scenes / {100 * graphics / total:.1f}% graphics (target 75/25)")
    log(f"Map time: {100 * map_frames / total_frames:.1f}% (target ~15%); cut cadence is narration-synced with a 4–6s target")


def write_sfx_track(scenes, duration, destination, fps=30):
    sample_rate = 24000
    samples = bytearray(int(math.ceil(duration * sample_rate)) * 2)
    randomizer = random.Random(42)
    for scene in scenes[1:]:
        start = scene.get("startFrame", 0) / fps
        length = int(sample_rate * 0.24)
        offset = int(start * sample_rate)
        for index in range(length):
            position = (offset + index) * 2
            if position + 1 >= len(samples):
                break
            progress = index / length
            envelope = (1 - progress) ** 2
            noise = randomizer.uniform(-1, 1) * 0.55
            tick = math.sin(2 * math.pi * (1200 + 900 * progress) * index / sample_rate) * 0.35
            struct.pack_into("<h", samples, position, int(15000 * envelope * (noise + tick)))
    with wave.open(str(destination), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(samples)


def mix_soundtrack(narration, scenes, total_frames, fps=30):
    duration = max(0.5, total_frames / fps)
    ambient = ASSETS / "dark_ambient.wav"
    sfx = ASSETS / "transition_sfx.wav"
    mixed = ASSETS / "full_mix.mp3"
    try:
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"sine=frequency=55:sample_rate=24000:duration={duration}",
            "-f", "lavfi", "-i", f"sine=frequency=82.41:sample_rate=24000:duration={duration}",
            "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.12:sample_rate=24000:duration={duration}",
            "-filter_complex", "[0:a]volume=0.35[a];[1:a]volume=0.16[b];[2:a]lowpass=f=180,volume=0.25[n];[a][b][n]amix=inputs=3:normalize=0",
            "-t", str(duration), str(ambient), "-hide_banner", "-loglevel", "error",
        ], check=True, capture_output=True)
        write_sfx_track(scenes, duration, sfx, fps)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(narration), "-i", str(ambient), "-i", str(sfx),
            "-filter_complex", "[0:a]volume=1[n];[1:a]volume=-24dB[bed];[2:a]volume=-18dB[sfx];[n][bed][sfx]amix=inputs=3:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95",
            "-c:a", "libmp3lame", "-q:a", "4", str(mixed), "-hide_banner", "-loglevel", "error",
        ], check=True, capture_output=True)
        log("Mixed narration + -24 dB dark ambient + -18 dB transition whoosh/tick")
        return mixed
    except Exception as exc:
        log(f"Sound-design mix failed ({exc}); using narration only")
        return narration
