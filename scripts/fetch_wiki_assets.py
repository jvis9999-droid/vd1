#!/usr/bin/env python3
"""
Step 1 asset prep for project/rdj malibu dome/custom_media/.

Fetches real Wikimedia Commons photos (license-whitelisted: Public domain /
CC0 / CC-BY-3.0 / CC-BY-4.0, landscape, width>=960px) for:
  * "Robert Downey Jr"      -> custom_media/rdj.jpg
  * "California wildfire"   -> custom_media/wildfire_scar.jpg

Also generates the lead-magnet QR code as custom_media/qr_audit.png
(reusing the generate_qr.py ERROR_CORRECT_H style, Gumroad payload).

Run once, then re-run:  python scripts/update_manifest.py
"""

import json
import os
import sys
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUSTOM_MEDIA = ROOT / "project" / "rdj malibu dome" / "custom_media"
CUSTOM_MEDIA.mkdir(parents=True, exist_ok=True)

WIKIMEDIA_API = "https://commons.wikimedia.org/w/api.php"
STRICT_LICENSES = {"cc0", "public domain", "cc-by", "cc-by-2.0", "cc-by-3.0", "cc-by-4.0",
                   "cc by", "cc by 2.0", "cc by 3.0", "cc by 4.0"}
REJECT_TERMS = ("nc", "non-commercial", "nd", "no-derivs", "all rights reserved",
                "copyrighted", "proprietary", "restricted", "share-alike", "sa")
WATERMARKED = ("gettyimages", "shutterstock", "alamy", "istockphoto", "123rf",
               "dreamstime", "canstockphoto", "depositphotos", "pollinations.ai")
BLOCKED = ("flag of", "map of", "logo", "coat of arms", "seal of", "emblem",
           "wikimedia", "wikipedia", "portal:", "user:", "draft:", "template:")

HEADERS = {"User-Agent": "VidrushDocumentary/1.0 (contact: example@example.com)"}


def http_get_json(url, params):
    qs = urllib.parse.urlencode(params)
    req = urllib.request.Request(f"{url}?{qs}", headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_get_bytes(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read(), resp.headers.get("Content-Type", "")


def license_allowed(license_name):
    ln = (license_name or "").lower().strip()
    if not ln:
        return False
    for term in REJECT_TERMS:
        if term in ln:
            return False
    return any(safe in ln for safe in STRICT_LICENSES)


def is_blocked(title, text):
    low = (title + " " + text).lower()
    return any(b in low for b in BLOCKED) or any(d in low for d in WATERMARKED)


def fetch_wikimedia_photo(search_query, out_name):
    """Search Commons, pick the best licensed landscape photo, save to custom_media/out_name."""
    print(f"[fetch] Wikimedia search: {search_query!r}")
    search = http_get_json(WIKIMEDIA_API, {
        "action": "query", "list": "search", "srsearch": search_query,
        "srnamespace": 6, "srlimit": 12, "format": "json",
    })
    results = search.get("query", {}).get("search", [])
    titles = [r["title"] for r in results if r.get("title") and not is_blocked(r["title"], r.get("snippet", ""))]
    if not titles:
        print(f"[fetch] no usable Commons titles for {search_query!r}")
        return False

    titles_str = "|".join(titles[:8])
    info_resp = http_get_json(WIKIMEDIA_API, {
        "action": "query", "titles": titles_str, "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiurlwidth": 1600, "format": "json",
    })
    pages = info_resp.get("query", {}).get("pages", {}).values()

    candidates = []
    for page in pages:
        title = page.get("title", "")
        for info in page.get("imageinfo", []):
            metadata = info.get("extmetadata", {})
            relevance = json.dumps({"title": title, "metadata": metadata}, ensure_ascii=False)
            if is_blocked(title, relevance):
                continue
            license_name = metadata.get("LicenseShortName", {}).get("value", "")
            if not license_allowed(license_name):
                continue
            width = info.get("width", 0); height = info.get("height", 0)
            if width >= 960 and height > 0 and width >= height:
                candidates.append((width, info, title, license_name))
    if not candidates:
        print(f"[fetch] no licensed landscape candidates for {search_query!r}")
        return False

    _, info, title, license_name = max(candidates, key=lambda c: c[0])
    url = info.get("thumburl") or info.get("url")
    raw, content_type = http_get_bytes(url)
    if len(raw) < 4096:
        print(f"[fetch] download too small ({len(raw)} bytes) for {title}")
        return False
    dest = CUSTOM_MEDIA / out_name
    dest.write_bytes(raw)
    clean = title.removeprefix("File:")[:70]
    print(f"[fetch] saved {dest} ({len(raw)} bytes) — {clean} [{license_name.upper()}]")
    return True


def generate_qr_audit():
    import qrcode
    from qrcode.constants import ERROR_CORRECT_H
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_H, box_size=20, border=4)
    qr.add_data("https://gumroad.com/l/sinking-assets-policy-audit")
    qr.make(fit=True)
    img = qr.make_image(fill_color="#FACC15", back_color="#0B0E14").convert("RGB")
    dest = CUSTOM_MEDIA / "qr_audit.png"
    img.save(dest, "PNG")
    print(f"[qr] saved {dest} ({img.size[0]}x{img.size[1]})")


def main():
    import urllib.parse
    ok1 = fetch_wikimedia_photo("Robert Downey Jr", "rdj.jpg")
    ok2 = fetch_wikimedia_photo("California wildfire", "wildfire_scar.jpg")
    generate_qr_audit()
    print()
    print("rdj.jpg:", "OK" if ok1 else "MISSING")
    print("wildfire_scar.jpg:", "OK" if ok2 else "MISSING")
    print("qr_audit.png: generated")
    if not (ok1 and ok2):
        print("\nWARNING: some Wikimedia fetches failed; re-run update_manifest.py will skip missing files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
