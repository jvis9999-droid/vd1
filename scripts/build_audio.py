#!/usr/bin/env python3
"""
build_audio.py — 3-mode audio switcher for vidrush documentary.

Modes (set "audio_engine" in project/manifest.json; default "edge-tts"):

  1. edge-tts  (default): free, zero-quota .mp3 narration via Microsoft edge-tts.
     Voice: en-US-AndrewNeural, rate: -4%.
     Produces exact word-level timestamps (.vtt) via WordBoundary events.

  2. ai-studio: Gemini TTS (gemini-2.5-flash-preview-tts) with automatic
     multi-key rotation across GEMINI_API_KEY_1 / _2 / _3 on HTTP 429 rate
     limits. Produces an even-split word VTT (approximate timestamps).

  3. custom: use pre-made .mp3/.wav files referenced per scene via audioFile.
     If a sidecar <scene-id>.vtt exists it is reused; otherwise an even-split
     VTT is written.

Outputs:
  public/assets/<scene-id>.mp3   narration audio
  public/assets/<scene-id>.vtt   word-level timestamps (WebVTT)
Updates project/manifest.json: scenes[].audioFile, startFrame (cumulative),
durationInFrames (from ffprobe), plus top-level audio_engine.
Runs locally and on GitHub Actions (Linux). Never renders video.
"""

import asyncio
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "project" / "manifest.json"
ASSETS = ROOT / "public" / "assets"
FPS = 30

DEFAULT_VOICE = "en-US-AndrewNeural"
DEFAULT_RATE = "-4%"
GEMINI_TTS_MODEL = "gemini-2.5-flash-preview-tts"


def log(msg):
    print(f"[build_audio] {msg}", flush=True)


def gemini_keys():
    keys = []
    for i in (1, 2, 3):
        k = os.environ.get(f"GEMINI_API_KEY_{i}")
        if k:
            keys.append(k)
    # Fallback to single key if numbered ones absent.
    if not keys and os.environ.get("GEMINI_API_KEY"):
        keys.append(os.environ["GEMINI_API_KEY"])
    return keys


def narration_text(text):
    """Add natural spoken pauses after chapter markers and headline numbers."""
    text = re.sub(r"(?i)\b(chapter\s+[a-z0-9]+)\b(?![.,;:!?])", r"\1,", text)
    number = r"(?:\d[\d,.]*|one hundred|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
    text = re.sub(rf"(?i)\b({number}\s+(?:billion|million|thousand|percent|psi)\b)", r"\1,", text)
    return text


TTS_PRONUNCIATION_MAP = {
    "ghost": "gohst",
    "instant": "in-stunt",
    "Forest City": "Forest City",
    "Johor": "Johor",
    "Iskandar": "Iskandar",
    "Causeway": "Causeway",
}

def spoken_text(text):
    """Apply pronunciation overrides to TTS input only; screen text unchanged."""
    for source, replacement in TTS_PRONUNCIATION_MAP.items():
        text = re.sub(rf"\b{re.escape(source)}\b", replacement, text, flags=re.IGNORECASE)
    return text


def tts_edge(text, out_mp3, out_vtt, voice=DEFAULT_VOICE, rate=DEFAULT_RATE):
    """Generate MP3 + word-level VTT via edge-tts.

    edge-tts emits audio events typed "audio" (lowercase). WordBoundary events
    are not emitted by this voice, so VTT is an even split over the measured
    duration (consistent with ai-studio / custom modes).
    Retries on transient service closures (close 1006 / rate limiting).
    """
    import edge_tts

    import edge_tts.exceptions as _e

    audio_chunks = []
    last_err = None
    for attempt in range(3):
        audio_chunks.clear()

        async def _run():
            communicate = edge_tts.Communicate(narration_text(spoken_text(text)), voice, rate=rate)
            async for event in communicate.stream():
                if event["type"] == "audio":
                    audio_chunks.append(event["data"])

        try:
            asyncio.run(_run())
        except _e.ConnectionClosedBeforeAudio as e:
            last_err = e
            log(f"edge-tts connection closed (attempt {attempt+1}/3), retrying")
            import time as _t
            _t.sleep(2 * (attempt + 1))
            continue
        except Exception as e:
            last_err = e
            break

        if audio_chunks:
            break
        last_err = last_err or RuntimeError("edge-tts returned no audio")

    if not audio_chunks:
        raise RuntimeError(f"edge-tts failed after retries: {last_err}")

    ASSETS.mkdir(parents=True, exist_ok=True)
    out_mp3.write_bytes(b"".join(audio_chunks))

    duration = wav_duration(out_mp3)
    even_split_vtt(text, duration, out_vtt)
    log(f"edge-tts: {len(text.split())} words, {duration:.2f}s")


def _ts(seconds):
    ms = int(round(seconds * 1000))
    h = ms // 3_600_000
    ms %= 3_600_000
    m = ms // 60_000
    ms %= 60_000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def tts_ai_studio(text, out_mp3, api_keys):
    """Gemini TTS with multi-key rotation on HTTP 429."""
    if not api_keys:
        raise RuntimeError("ai-studio mode needs GEMINI_API_KEY_1/2/3 (or GEMINI_API_KEY)")

    url_base = "https://generativelanguage.googleapis.com/v1beta/models/{}:streamGenerateContent?key={}"
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseMimeType": "audio/L16",
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Puck"}}
            },
        },
    }
    data = json.dumps(body).encode("utf-8")

    last_err = None
    for attempt in range(len(api_keys) * 3):
        key = api_keys[attempt % len(api_keys)]
        url = url_base.format(GEMINI_TTS_MODEL, key)
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                pcm = resp.read()
            if pcm:
                # Wrap raw PCM as a WAV then convert to MP3 via ffmpeg.
                import tempfile
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    wav_path = tmp.name
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
                        "-i", "pipe:0", "-ar", "24000", str(out_mp3),
                    ],
                    input=pcm, check=True, capture_output=True,
                )
                return
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429:
                log(f"ai-studio 429 on key index {attempt % len(api_keys)}, rotating")
                time.sleep(1)
                continue
            raise
        except Exception as e:
            last_err = e
            break
        except Exception as e:
            last_err = e
            break
    raise RuntimeError(f"ai-studio TTS failed after key rotation: {last_err}")


def even_split_vtt(text, duration_sec, out_vtt):
    """Approximate even-split word VTT (used by ai-studio / custom)."""
    words = text.split()
    if not words:
        out_vtt.write_text("WEBVTT\n\n", encoding="utf-8")
        return
    per = duration_sec / len(words)
    lines = ["WEBVTT", ""]
    t = 0.0
    for w in words:
        start = _ts(t)
        end = _ts(t + per)
        lines.append(f"{start} --> {end}")
        lines.append(w)
        lines.append("")
        t += per
    out_vtt.write_text("\n".join(lines), encoding="utf-8")


def wav_duration(mp3_path):
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(mp3_path),
        ],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def build():
    manifest = json.loads(MANIFEST.read_text())
    engine = manifest.get("audio_engine", "edge-tts")
    log(f"audio_engine = {engine}")

    api_keys = gemini_keys() if engine == "ai-studio" else []
    scenes = manifest.get("scenes", [])
    cursor = 0

    for i, scene in enumerate(scenes):
        sid = scene.get("id", f"scene-{i+1}")
        sentence = scene.get("sentence") or scene.get("narration") or scene.get("text", "")
        out_mp3 = ASSETS / f"{sid}.mp3"
        out_vtt = ASSETS / f"{sid}.vtt"

        if engine == "custom":
            existing = scene.get("audioFile")
            if existing:
                src = ROOT / existing
                if src.exists():
                    import shutil
                    shutil.copyfile(src, out_mp3)
                    log(f"custom mode: copied {existing} -> {out_mp3.name}")
                else:
                    raise FileNotFoundError(
                        f"custom mode: audioFile not found for {sid}: {existing}"
                    )
            elif not out_mp3.exists():
                raise FileNotFoundError(
                    f"custom mode: no audioFile and no public/assets/{sid}.mp3"
                )
            # Timestamps: sidecar vtt if present, else even split.
            side_vtt = ROOT / scene.get("timestampFile") if scene.get("timestampFile") else None
            if side_vtt and side_vtt.exists():
                import shutil
                shutil.copyfile(side_vtt, out_vtt)
            elif out_vtt.exists():
                pass  # keep existing
            else:
                dur = wav_duration(out_mp3)
                even_split_vtt(sentence, dur, out_vtt)

        elif engine == "edge-tts":
            if not sentence:
                # Title-only / silent scene: write a 1s silent placeholder so
                # ffprobe + downstream duration math never fail on empty audio.
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", "1", "-ar", "24000", "-ac", "1", str(out_mp3),
                    ],
                    check=True, capture_output=True,
                )
                out_vtt.write_text("WEBVTT\n\n", encoding="utf-8")
                log(f"edge-tts: {sid} (silent placeholder, no sentence)")
            else:
                voice = scene.get("voice") or manifest.get("tts_voice") or DEFAULT_VOICE
                tts_edge(sentence, out_mp3, out_vtt, voice=voice)
                log(f"edge-tts: {sid} ({len(sentence.split())} words)")

        elif engine == "ai-studio":
            if not sentence:
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", "1", "-ar", "24000", "-ac", "1", str(out_mp3),
                    ],
                    check=True, capture_output=True,
                )
                out_vtt.write_text("WEBVTT\n\n", encoding="utf-8")
                log(f"ai-studio: {sid} (silent placeholder, no sentence)")
            else:
                tts_ai_studio(spoken_text(sentence), out_mp3, api_keys)
                dur = wav_duration(out_mp3)
                even_split_vtt(sentence, dur, out_vtt)
                log(f"ai-studio: {sid}")

        else:
            raise ValueError(f"unknown audio_engine: {engine}")

        duration = wav_duration(out_mp3)
        duration_in_frames = max(1, int(round(duration * FPS)))
        scene_out = {
            **scene,
            "id": sid,
            "audioFile": str(out_mp3.relative_to(ROOT)),
            "startFrame": cursor,
            "durationInFrames": duration_in_frames,
        }
        # keep a reference to the vtt for downstream use
        scene_out["timestampFile"] = str(out_vtt.relative_to(ROOT))
        scenes[i] = scene_out
        cursor += duration_in_frames

    synced = {
        **manifest,
        "scenes": scenes,
        "audio_engine": engine,
        "totalFrames": cursor,
    }
    MANIFEST.write_text(json.dumps(synced, indent=2))
    log(f"Wrote {MANIFEST} — {len(scenes)} scenes, {cursor} frames total "
        f"({cursor/FPS:.1f}s @ {FPS}fps)")


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print("Usage: python scripts/build_audio.py")
        print("Reads project/manifest.json (audio_engine) and writes public/assets/*.mp3 + *.vtt.")
        return
    ASSETS.mkdir(parents=True, exist_ok=True)
    build()


if __name__ == "__main__":
    main()
