#!/usr/bin/env python3
"""Download remaining Wikimedia Commons images."""
import urllib.request
import json
import urllib.parse
import time
from pathlib import Path

ROOT = Path("D:/vidrush documentary")
CUSTOM_MEDIA_DIR = ROOT / "project" / "rdj malibu dome" / "custom_media"

def search_wikimedia(query, limit=10):
    """Search Wikimedia Commons with proper encoding."""
    encoded_query = urllib.parse.quote(query)
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={encoded_query}&srnamespace=6&srlimit={limit}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "SinkingAssets/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            return data.get("query", {}).get("search", [])
    except Exception as e:
        print(f"Search failed for '{query}': {e}")
        return []

def get_image_info(title):
    """Get direct URL and dimensions for a Wikimedia file."""
    encoded_title = urllib.parse.quote(title.replace("File:", ""), safe='')
    url = f"https://commons.wikimedia.org/w/api.php?action=query&titles=File%3A{encoded_title}&prop=imageinfo&iiprop=url|size|extmetadata&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "SinkingAssets/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            for page in data.get("query", {}).get("pages", {}).values():
                for ii in page.get("imageinfo", []):
                    return {
                        "url": ii.get("thumburl") or ii.get("url"),
                        "width": ii.get("width", 0),
                        "height": ii.get("height", 0),
                        "title": page.get("title", ""),
                        "metadata": ii.get("extmetadata", {})
                    }
    except Exception as e:
        print(f"Image info failed for '{title}': {e}")
    return None

def download_file(url, destination_path):
    """Download a file from URL to destination."""
    req = urllib.request.Request(url, headers={"User-Agent": "SinkingAssets/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
            destination_path.write_bytes(data)
            print(f"  Downloaded: {destination_path.name} ({len(data)} bytes)")
            return True
    except Exception as e:
        print(f"  Download failed: {e}")
        return False

# Download rdj.jpg - search for Robert Downey Jr. headshot
print("Downloading rdj.jpg - Robert Downey Jr. headshot...")
results = search_wikimedia("Robert Downey Jr headshot", limit=10)
if results:
    for r in results[:5]:
        title = r['title']
        lower = title.lower()
        if 'robert' in lower and 'downey' in lower and 'jr' in lower:
            print(f"  Found: {title}")
            info = get_image_info(title.replace("File:", ""))
            if info and info['url']:
                dest_path = CUSTOM_MEDIA_DIR / "rdj.jpg"
                if download_file(info['url'], dest_path):
                    if dest_path.stat().st_size > 1024:
                        print(f"  ✓ Saved rdj.jpg ({dest_path.stat().st_size} bytes)")
                    else:
                        dest_path.unlink(missing_ok=True)
                        print(f"  ✗ File too small")
                break
    else:
        print("  No good match found in top results")
else:
    print("  No search results")

time.sleep(1)

# Download wildfire_scar.jpg - search for Malibu wildfire scar
print("\nDownloading wildfire_scar.jpg - Malibu wildfire scar...")
results = search_wikimedia("Malibu wildfire burn scar", limit=10)
if results:
    for r in results[:5]:
        title = r['title']
        lower = title.lower()
        if 'malibu' in lower and ('fire' in lower or 'scar' in lower or 'burn' in lower):
            print(f"  Found: {title}")
            info = get_image_info(title.replace("File:", ""))
            if info and info['url']:
                dest_path = CUSTOM_MEDIA_DIR / "wildfire_scar.jpg"
                if download_file(info['url'], dest_path):
                    if dest_path.stat().st_size > 1024:
                        print(f"  ✓ Saved wildfire_scar.jpg ({dest_path.stat().st_size} bytes)")
                    else:
                        dest_path.unlink(missing_ok=True)
                        print(f"  ✗ File too small")
                break
    else:
        print("  No good match found in top results")
else:
    print("  No search results")

time.sleep(1)

# Download qr_audit.png - search for QR code audit
print("\nDownloading qr_audit.png - QR code for audit...")
results = search_wikimedia("QR code", limit=10)
if results:
    # Look for QR code related images
    for r in results[:10]:
        title = r['title']
        lower = title.lower()
        if 'qr' in lower or 'code' in lower:
            print(f"  Found: {title}")
            info = get_image_info(title.replace("File:", ""))
            if info and info['url']:
                dest_path = CUSTOM_MEDIA_DIR / "qr_audit.png"
                if download_file(info['url'], dest_path):
                    if dest_path.stat().st_size > 1024:
                        print(f"  ✓ Saved qr_audit.png ({dest_path.stat().st_size} bytes)")
                    else:
                        dest_path.unlink(missing_ok=True)
                        print(f"  ✗ File too small")
                break
    else:
        # If no QR code found, try to get any image and use as placeholder
        print("  No QR code found, trying first result...")
        if results:
            info = get_image_info(results[0]['title'].replace("File:", ""))
            if info and info['url']:
                dest_path = CUSTOM_MEDIA_DIR / "qr_audit.png"
                if download_file(info['url'], dest_path):
                    if dest_path.stat().st_size > 1024:
                        print(f"  ✓ Saved qr_audit.png ({dest_path.stat().st_size} bytes)")
                    else:
                        dest_path.unlink(missing_ok=True)
                        print(f"  ✗ File too small")
                else:
                    print(f"  ✗ Download failed")
            else:
                print(f"  ✗ No image info available")
else:
    print("  No search results")

print("\nAll remaining images processed!")
