#!/usr/bin/env python3
"""GoMotion editorial, media, thumbnail-support, and sound-design helpers.

Runs inside the GitHub Actions cloud pipeline. No paid media or local rendering.
"""

import html
import json
import math
import os
import random
import re
import shutil
import struct
import subprocess
import time
import urllib.parse
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Load .env (local API keys) without requiring python-dotenv.
def _load_env():
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v

_load_env()
PROJECT_ASSETS = ROOT / "project" / "assets"
MEDIA_DIR = ROOT / "remotion-template" / "public" / "media"
ASSETS = ROOT / "public" / "assets"
WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BROWSER_HEADERS = {"User-Agent": USER_AGENT, "Accept": "application/json, text/plain, */*"}
WIKIMEDIA_NEGATIVE_KEYWORDS = (
    "comic", "strip", "papyrus", "painting", "museum", "spain", "quebec",
    "melbourne", "dubai", "palm jumeirah",
)
LOCAL_LANDMARK_TERMS = (
    "forest city", "johor singapore causeway", "johor-singapore causeway",
    "country garden", "tanjung kupang", "iskandar puteri",
)
MOVING_VIDEO_TERMS = (
    "urban", "construction", "skyline", "ocean", "city", "apartment",
    "reclamation", "crane", "coast", "mangrove", "fishing", "office",
)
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
            # Use curl with --max-time for robust downloads that don't hang
            # indefinitely on slow/stale CDN connections (e.g. Pixabay CDN).
            cmd = ["curl", "-fsSL", "--max-time", str(timeout), "-o", "/tmp/rb_download"]
            for hkey, hval in merged.items():
                cmd.extend(["-H", f"{hkey}: {hval}"])
            cmd.append(url)
            result = subprocess.run(cmd, capture_output=True, timeout=timeout + 5)
            if result.returncode != 0:
                raise RuntimeError(f"curl failed (exit {result.returncode}): {result.stderr.decode()[:200]}")
            with open("/tmp/rb_download", "rb") as f:
                return f.read(), "application/octet-stream"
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


def wikimedia_blocked(value):
    searchable = html.unescape(re.sub(r"<[^>]+>", " ", str(value))).lower()
    return any(keyword in searchable for keyword in WIKIMEDIA_NEGATIVE_KEYWORDS)


def local_landmark_query(query):
    normalized = query.lower().replace("–", "-")
    return any(term in normalized for term in LOCAL_LANDMARK_TERMS)


def query_candidates(scene, query):
    """Original concrete query plus three shorter, two-word video searches."""
    words = query.split()
    if any(term in query.lower() for term in ("construction", "reclamation", "crane")):
        fallbacks = ["construction site", "building cranes", "urban construction"]
    elif any(term in query.lower() for term in ("ocean", "coast", "mangrove", "fishing")):
        fallbacks = ["coastal water", "ocean shoreline", "fishing boats"]
    elif any(term in query.lower() for term in ("office", "financial", "currency")):
        fallbacks = ["business office", "financial district", "modern office"]
    else:
        fallbacks = ["urban skyline", "city aerial", "city buildings"]
    original = " ".join(words[:3])
    candidates = [original]
    if len(words) > 2:
        candidates.append(" ".join(words[:2]))
    candidates.extend(fallbacks)
    return list(dict.fromkeys(candidate for candidate in candidates if candidate))[:4]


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
    if not license_name or any(term in license_name for term in ("nc", "nd", "all rights")):
        return False
    return ("cc0" in license_name or "public domain" in license_name
            or license_name.startswith("cc by") or license_name.startswith("cc-by")
            or "cc-by-sa" in license_name or "cc by-sa" in license_name)


def wikimedia_asset(query, index, landmark=False):
    try:
        results = request_json(WIKIMEDIA_API, {
            "action": "query", "list": "search", "srsearch": query,
            "srnamespace": 6, "srlimit": 8, "format": "json",
        }).get("query", {}).get("search", [])
        landmark_terms = ("johor", "malaysia", "forest city", "causeway", "singapore")
        titles = [
            result["title"] for result in results
            if result.get("title")
            and not wikimedia_blocked(json.dumps(result, ensure_ascii=False))
            and (not landmark or sum(term in result["title"].lower() for term in landmark_terms) >= 2)
        ]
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
                relevance_text = json.dumps(
                    {"title": page.get("title", ""), "metadata": metadata}, ensure_ascii=False,
                )
                if wikimedia_blocked(relevance_text):
                    continue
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
    key = os.environ.get("PIXABAY_API_KEY", "")
    if not key:
        return None
    # Strip accidental quotes / whitespace so a copied .env value is usable.
    key = key.strip().strip('"').strip("'")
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


def wikimedia_video_asset(query, index):
    """Zero-key Wikimedia Commons video search (filetype:video) for .webm/.mp4 clips."""
    try:
        results = request_json(WIKIMEDIA_API, {
            "action": "query", "list": "search", "srsearch": f"{query} filetype:video",
            "srnamespace": 6, "srlimit": 8, "format": "json",
        }).get("query", {}).get("search", [])
        titles = [
            result["title"] for result in results
            if result.get("title") and not wikimedia_blocked(json.dumps(result, ensure_ascii=False))
        ]
        if not titles:
            return None
        pages = request_json(WIKIMEDIA_API, {
            "action": "query", "titles": "|".join(titles), "prop": "imageinfo",
            "iiprop": "url|size|extmetadata", "iiurlwidth": 1600, "format": "json",
        }).get("query", {}).get("pages", {}).values()
        candidates = []
        for page in pages:
            for info in page.get("imageinfo", []):
                url = (info.get("thumburl") or info.get("url") or "").lower()
                if not url.endswith((".webm", ".mp4", ".ogg", ".ogv")):
                    continue
                metadata = info.get("extmetadata", {})
                license_name = metadata.get("LicenseShortName", {}).get("value", "")
                if not license_allowed(license_name):
                    continue
                if info.get("width", 0) >= 640 and info.get("height", 0) > 0:
                    candidates.append((info, page.get("title", "COMMONS"), license_name))
        if not candidates:
            return None
        info, title, license_name = max(candidates, key=lambda item: item[0].get("width", 0))
        url = info.get("thumburl") or info.get("url")
        raw, _ = request_bytes(url, timeout=180)
        if len(raw) < 4096:
            return None
        ext = ".webm" if url.lower().endswith(".webm") else ".mp4"
        destination = MEDIA_DIR / f"scene_{index:02d}{ext}"
        destination.write_bytes(raw)
        clean_title = title.removeprefix("File:")[:86]
        return {
            "media": f"media/{destination.name}", "media_type": "video",
            "media_source": f"WIKIMEDIA COMMONS VIDEO / {license_name.upper()} / {clean_title}",
        }
    except Exception as exc:
        log(f"Wikimedia video '{query}' unavailable: {exc}")
        return None


def archive_org_video_asset(query, index):
    """Zero-key Archive.org .mp4 fallback for generic video scenes."""
    try:
        params = {
            "q": f"{query} AND (mediatype:movies) AND (format:MPEG4)",
            "fl[]": ["identifier", "title"],
            "rows": "5", "output": "json",
        }
        data = request_json("https://archive.org/advancedsearch.php", params)
        docs = data.get("response", {}).get("docs", [])
        if not docs:
            return None
        ident = docs[0].get("identifier") if isinstance(docs[0], dict) else docs[0]
        if not ident:
            return None
        meta = request_json(f"https://archive.org/metadata/{ident}")
        files = meta.get("files", [])
        mp4 = None
        for f in files:
            name = f.get("name", "")
            if name.lower().endswith(".mp4") and f.get("format") == "MPEG4":
                mp4 = f
                break
        if not mp4:
            return None
        url = mp4.get("url") or mp4.get("src")
        if not url:
            return None
        if not url.startswith("http"):
            url = f"https://archive.org/download/{ident}/{url}"
        raw, _ = request_bytes(url, timeout=180)
        if len(raw) < 4096:
            return None
        destination = MEDIA_DIR / f"scene_{index:02d}.mp4"
        destination.write_bytes(raw)
        title = meta.get("metadata", {}).get("title", ident)
        return {
            "media": f"media/{destination.name}", "media_type": "video",
            "media_source": f"ARCHIVE.ORG / {title}",
        }
    except Exception as exc:
        log(f"Archive.org '{query}' unavailable: {exc}")
        return None


def fetch_gomotion_media(scenes):
    """Fetch relevant licensed media; never substitute wireframe placeholders."""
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
        requested_video = scene.get("media_kind") == "video" or scene.get("media_type") in ("video", "broll")
        landmark = local_landmark_query(query)
        prefer_video = requested_video or any(term in query.lower() for term in MOVING_VIDEO_TERMS)
        asset = local_asset(scene, index, query)

        # 1) Wikimedia Commons first — it works without a paid key and is the
        #    guaranteed safe source for local landmarks (Johor–Singapore Causeway,
        #    Forest City SFZ) and general photo scenes where stock libraries
        #    have nothing relevant.
        if not asset and not requested_video:
            asset = wikimedia_asset(query, index, landmark=landmark)

        # 2) Try moving clips from Pexels/Pixabay when a key is configured.
        #    These are bonus sources; a missing key must never stall the render.
        if not asset and prefer_video:
            candidates = query_candidates(scene, query) if not landmark else [query]
            for candidate in candidates:
                for provider in (pexels_asset, pixabay_asset):
                    asset = provider(candidate, index, True)
                    if asset:
                        break
                if asset:
                    break

        # 3) Zero-key video fallbacks so video scenes always get real .mp4/.webm.
        if not asset and prefer_video:
            asset = wikimedia_video_asset(query, index)
        if not asset and prefer_video:
            asset = archive_org_video_asset(query, index)

        # 4) Generic photo fallback from Commons / providers for any remaining scene.
        if not asset:
            asset = wikimedia_asset(query, index, landmark=landmark)
            # For exact local landmarks with no Commons image, try a broader
            # Commons query so the scene still gets a real photo.
            if not asset and landmark:
                # Any Johor/Malaysia landmark can use a broader Johor Commons image.
                broader = "Johor" if any(t in query.lower() for t in ("forest city","johor","causeway","country garden","sfz")) else query
                if broader != query:
                    asset = wikimedia_asset(broader, index, landmark=False)
            if not asset:
                candidates = query_candidates(scene, query)[:2] if not landmark else [query]
                for candidate in candidates:
                    for provider in (pexels_asset, pixabay_asset):
                        provider_asset = provider(candidate, index, False)
                        if provider_asset:
                            asset = provider_asset
                            break
                    if asset:
                        break

        if not asset:
            raise RuntimeError(
                f"No licensed relevant media for scene {scene.get('id', index)} "
                f"('{query}'); procedural fallbacks are disabled"
            )
        # Normalize kind metadata; do NOT require MP4 when no video key is available.
        scene.update(asset)
        scene["media_query"] = query
        if asset.get("media_type") == "video":
            scene["media_kind"] = "video"
        log(f"Scene {index}: {asset['media_type']} / {query} / {asset['media_source']}")
        time.sleep(0.35)

    # Transcode downloaded WebM/Ogg/MOV to H.264 30fps MP4 for Remotion.
    for index, scene in enumerate(scenes, 1):
        media = scene.get("media", "")
        if not media or scene.get("media_type") != "video":
            continue
        src = MEDIA_DIR / media.replace("media/", "")
        if not src.exists():
            continue
        if src.suffix.lower() in (".webm", ".ogg", ".mov"):
            mp4 = src.with_suffix(".mp4")
            if not transcode_video(src, mp4):
                raise RuntimeError(f"Could not transcode {src.name} to H.264 MP4")
            scene["media"] = f"media/{mp4.name}"
            scene["media_source"] = scene.get("media_source", "") + " (H.264 30fps)"
            try:
                src.unlink()
            except OSError:
                pass
            log(f"Transcoded {src.name} -> {mp4.name}")


def apply_editorial_rules(manifest, scenes):
    """Apply metadata only; never inject maps, placeholders, or recycled narration."""
    expanded = list(scenes)
    for index, scene in enumerate(expanded):
        scene.setdefault("transition", TRANSITIONS[index % len(TRANSITIONS)])
        scene.setdefault("bottom_caption", False)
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
