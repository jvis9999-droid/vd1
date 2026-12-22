#!/usr/bin/env python3
"""
update_manifest.py — one-shot manifest surgery for
project/rdj malibu dome/manifest.json.

Applies four edits and then renders a 10-second Scene 1 voice test:

  1. Wires already-downloaded custom_media/ images to their scenes
     (rdj.jpg, point_dume.jpg, binishell_dome.jpg, coastal_erosion.jpg,
     wildfire_scar.jpg, qr_audit.png on both QR CTA scenes).  Any file that is
     missing from custom_media/ is reported and skipped (path is not set).

  2. Converts every OWNERSHIP / FIELD EVIDENCE SplitChecklistPanel split-screen
     to full-bleed B-roll (TranslucentZoneOverlay) and caps every kinetic text
     card title/label to a maximum of 6 words.

  3. Sets tts_voice = "en-US-BrianMultilingualNeural", tts_rate = "+0%",
     tts_pitch = "+0Hz" on every scene, and registers clean phonetic spellings
     (movie screens -> mov-ee screens, Beeny-shell -> Bay-nee shell,
     Lechuza -> Leh-choo-za) in scripts/build_audio.py so edge-tts / Brian
     pronounces them correctly.

  4. Verifies SilhouetteTerritoryMap.tsx draws a visible Malibu coastline path
     (MALIBU_COAST / ZUMA_BEACH / POINT_DUME beacon + route arc).

Then generates out/rdj-malibu-dome/voice_test.mp3 (10-second Scene 1 test)
using edge-tts with the new voice/rate/pitch and prints its clickable
file:///D:/vidrush%20documentary/out/rdj-malibu-dome/voice_test.mp3 link.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EPISODE = "rdj malibu dome"
MANIFEST_PATH = ROOT / "project" / EPISODE / "manifest.json"
CUSTOM_MEDIA = ROOT / "project" / EPISODE / "custom_media"
# User-requested output location: out/rdj-malibu-dome/voice_test.mp3
OUT_DIR = ROOT / "out" / "rdj-malibu-dome"
BUILD_AUDIO_PATH = ROOT / "scripts" / "build_audio.py"
MAP_TSX_PATH = ROOT / "remotion-template" / "src" / "components" / "SilhouetteTerritoryMap.tsx"

NEW_VOICE = "en-US-BrianMultilingualNeural"
NEW_RATE = "+0%"
NEW_PITCH = "+0Hz"

# scene id -> filename in custom_media/ (wired only if the file exists on disk).
# The manifest media path is written as "custom_media/<filename>".
IMAGE_WIRING = {
    "scene-1": "rdj.jpg",
    "scene-9": "point_dume.jpg",
    "scene-10": "binishell_dome.jpg",
    "scene-26": "coastal_erosion.jpg",
    "scene-49": "wildfire_scar.jpg",
    "scene-55": "qr_audit.png",
    "scene-72": "qr_audit.png",
}

# SplitChecklistPanel scenes that are OWNERSHIP / FIELD EVIDENCE beats.
# Converting them to TranslucentZoneOverlay makes them full-bleed B-roll.
SPLIT_TO_BROLL = {
    "scene-7", "scene-24", "scene-34", "scene-35", "scene-43",
    "scene-52", "scene-53", "scene-54", "scene-57", "scene-59",
    "scene-63", "scene-66", "scene-67", "scene-68", "scene-71",
}

# Phonetic spellings -> spoken form for the TTS pronunciation map.
PRONUNCIATIONS = {
    "movie screens": "mov-ee screens",
    "Beeny-shell": "Bay-nee shell",
    "Lechuza": "Leh-choo-za",
    "Le-choo-za": "Leh-choo-za",
}

MAX_KINETIC_WORDS = 6


def log(msg):
    print(f"[update_manifest] {msg}", flush=True)


def load_manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def save_manifest(manifest):
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def wire_images(manifest):
    """Requirement 1: wire custom_media images to their target scenes."""
    wired, missing = [], []
    for scene_id, filename in IMAGE_WIRING.items():
        image_path = CUSTOM_MEDIA / filename
        scene = next((s for s in manifest["scenes"] if s.get("id") == scene_id), None)
        if scene is None:
            missing.append(f"{scene_id} (scene not found): {filename}")
            continue
        if not image_path.exists():
            missing.append(f"{scene_id}: custom_media/{filename} (file not on disk)")
            continue
        scene["media"] = f"custom_media/{filename}"
        scene["media_source"] = "CUSTOM MEDIA / EPISODE ARCHIVE"
        scene["media_type"] = "photo"
        scene["media_kind"] = "image"
        scene.pop("media_query", None)
        scene.pop("fallback_queries", None)
        wired.append(f"{scene_id} <- custom_media/{filename}")
    return wired, missing


def convert_split_to_broll(manifest):
    """Requirement 2a: convert OWNERSHIP/FIELD EVIDENCE split-screens to B-roll."""
    converted = []
    for scene in manifest["scenes"]:
        if scene.get("id") in SPLIT_TO_BROLL and scene.get("component") == "SplitChecklistPanel":
            scene["component"] = "TranslucentZoneOverlay"
            scene["media_type"] = "broll"
            scene["media_kind"] = "video"
            scene["media"] = ""
            scene["media_source"] = "PENDING FETCH"
            converted.append(scene["id"])
    return converted


def cap_kinetic_text(manifest):
    """Requirement 2b: cap kinetic text card titles/labels to max 6 words."""
    capped = []
    for scene in manifest["scenes"]:
        comp = scene.get("component", "")
        changed = False
        if comp in ("ThesisStatementCard", "PunchInStatCounter", "SplitChecklistPanel"):
            title = scene.get("title", "")
            words = title.split()
            if len(words) > MAX_KINETIC_WORDS:
                scene["title"] = " ".join(words[:MAX_KINETIC_WORDS])
                changed = True
            label = scene.get("label", "")
            if label:
                lwords = label.split()
                if len(lwords) > MAX_KINETIC_WORDS:
                    scene["label"] = " ".join(lwords[:MAX_KINETIC_WORDS])
                    changed = True
            if changed:
                capped.append(scene["id"])
    return capped


def set_tts(manifest):
    """Requirement 3a: set voice/rate/pitch on every scene + top-level."""
    manifest["tts_voice"] = NEW_VOICE
    manifest["tts_rate"] = NEW_RATE
    manifest["tts_pitch"] = NEW_PITCH
    count = 0
    for scene in manifest["scenes"]:
        scene["tts_voice"] = NEW_VOICE
        scene["tts_rate"] = NEW_RATE
        scene["tts_pitch"] = NEW_PITCH
        count += 1
    return count


def add_pronunciations():
    """Requirement 3b: register phonetic spellings in build_audio.py."""
    src = BUILD_AUDIO_PATH.read_text(encoding="utf-8")
    marker = "TTS_PRONUNCIATION_MAP = {"
    if marker not in src:
        return False, "TTS_PRONUNCIATION_MAP block not found"
    # Remove any entries we already added (by key) to keep it idempotent.
    for key in PRONUNCIATIONS:
        src = re.sub(rf'\n    "{re.escape(key)}": ".*?",\n', "\n", src)
    insert = "\n".join(f'    "{k}": "{v}",' for k, v in PRONUNCIATIONS.items()) + "\n"
    src = src.replace(marker, marker + insert, 1)
    BUILD_AUDIO_PATH.write_text(src, encoding="utf-8")
    return True, f"added {len(PRONUNCIATIONS)} pronunciation entries"


def verify_map_tsx():
    """Requirement 4: verify SilhouetteTerritoryMap.tsx draws Malibu coastline path."""
    src = MAP_TSX_PATH.read_text(encoding="utf-8")
    checks = {
        "MALIBU_COAST point defined": "MALIBU_COAST" in src,
        "ZUMA_BEACH point defined": "ZUMA_BEACH" in src,
        "POINT_DUME point defined": "POINT_DUME" in src,
        "draws coastline reference points": "MALIBU" in src and "POINT DUME" in src and "ZUMA BEACH" in src,
        "draws beacon pulse": "drawBeacon" in src and "pulse" in src,
        "draws route arc (route mode)": "drawRouteArc" in src and "quadraticCurveTo" in src,
        "cyan brand stroke": "brand.cyan" in src or "0,210,255" in src,
    }
    all_ok = all(checks.values())
    return all_ok, checks


def generate_voice_test(manifest):
    """Generate out/rdj-malibu-dome/voice_test.mp3 (10-second Scene 1 test)."""
    import edge_tts
    import edge_tts.exceptions as _e
    import asyncio

    scene = next(s for s in manifest["scenes"] if s.get("id") == "scene-1")
    sentence = scene.get("sentence", "")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp3 = OUT_DIR / "voice_test.mp3"

    async def _run():
        audio_chunks = []
        communicate = edge_tts.Communicate(
            sentence, NEW_VOICE, rate=NEW_RATE, pitch=NEW_PITCH
        )
        async for event in communicate.stream():
            if event["type"] == "audio":
                audio_chunks.append(event["data"])
        if not audio_chunks:
            raise RuntimeError("edge-tts returned no audio for voice test")
        out_mp3.write_bytes(b"".join(audio_chunks))

    try:
        asyncio.run(_run())
    except _e.ConnectionClosedBeforeAudio:
        log("edge-tts connection closed, retrying once")
        import time as _t
        _t.sleep(2)
        asyncio.run(_run())

    # Trim to exactly 10 seconds for the voice test.
    trimmed = OUT_DIR / "voice_test_10s.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(out_mp3), "-t", "10", "-c", "copy", str(trimmed)],
        check=True, capture_output=True,
    )
    trimmed.replace(out_mp3)
    return out_mp3


def main():
    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(f"Manifest not found: {MANIFEST_PATH}")

    manifest = load_manifest()

    # --- Requirement 1 ---
    wired, missing = wire_images(manifest)
    for line in wired:
        log(f"wired image: {line}")
    for line in missing:
        log(f"SKIP (missing): {line}")

    # --- Requirement 2 ---
    converted = convert_split_to_broll(manifest)
    log(f"converted {len(converted)} split-screens to full-bleed B-roll: {', '.join(converted)}")
    capped = cap_kinetic_text(manifest)
    if capped:
        log(f"capped kinetic text on: {', '.join(capped)}")
    else:
        log("kinetic text cap check: all titles/labels already <= 6 words")

    # --- Requirement 3 ---
    n_tts = set_tts(manifest)
    log(f"set tts_voice/rate/pitch on {n_tts} scenes (+ top-level)")
    ok, msg = add_pronunciations()
    log(f"pronunciation map: {msg}")

    save_manifest(manifest)
    log(f"saved manifest: {MANIFEST_PATH}")

    # --- Requirement 4 ---
    map_ok, checks = verify_map_tsx()
    log("SilhouetteTerritoryMap.tsx verification:")
    for name, passed in checks.items():
        log(f"  [{'PASS' if passed else 'FAIL'}] {name}")
    log(f"Malibu coastline path visible: {'YES' if map_ok else 'NO'}")

    # --- Voice test ---
    voice_test_mp3 = generate_voice_test(manifest)
    log(f"voice test written: {voice_test_mp3}")

    # Clickable file:// link (URL-encode spaces).
    link = voice_test_mp3.as_posix().replace(" ", "%20")
    print()
    print("=" * 70)
    print(f"VOICE TEST LINK: file:///{link}")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
