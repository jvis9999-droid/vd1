#!/usr/bin/env python3
"""Fetch Wikimedia Commons images for the rdj-malibu-dome episode."""
import urllib.request
import json
import time
import os
from pathlib import Path

ROOT = Path("D:/vidrush documentary")
CUSTOM_MEDIA_DIR = ROOT / "project" / "rdj malibu dome" / "custom_media"
CUSTOM_MEDIA_DIR.mkdir(parents=True, exist_ok=True)

def search_wikimedia(query, limit=10):
    """Search Wikimedia Commons."""
    url = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={query}&srnamespace=6&srlimit={limit}&format=json"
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
    encoded_title = title.replace("File:", "").replace(" ", "%20")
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

# Images to fetch with their search queries
image_requests = [
    ("rdj.jpg", "Robert Downey Jr", "Actor headshot/shots"),
    ("binishell_dome.jpg", "Bini shell concrete dome Malibu", "Bini-shell concrete dome"),
    ("point_dume.jpg", "Point Dume Malibu", "Point Dume coastline"),
    ("coastal_erosion.jpg", "coastal erosion California", "Coastal erosion"),
    ("wildfire_scar.jpg", "wildfire scar California", "Wildfire burn scar"),
    ("qr_audit.png", "QR code audit", "QR code for policy audit"),
]

print("=" * 60)
print("Fetching Wikimedia Commons images for rdj-malibu-dome")
print("=" * 60)

for filename, search_query, description in image_requests:
    print(f"\n--- {description} ---")
    print(f"Searching for: {search_query}")
    
    # Search for the image
    results = search_wikimedia(search_query, limit=10)
    if not results:
        print(f"  No results found via search, trying direct title...")
        # Try with the exact filename
        results = search_wikimedia(filename.replace(".jpg", "").replace(".png", ""), limit=10)
    
    if results:
        # Try to find the best match
        best_match = None
        for r in results:
            title = r['title']
            # Check if this looks like a good match
            lower_title = title.lower()
            lower_query = search_query.lower()
            if search_query.lower() in lower_title or any(word in lower_title for word in search_query.lower().split() if len(word) > 3):
                best_match = r
                break
        
        if best_match:
            title = best_match['title']
            print(f"  Best match: {title}")
            info = get_image_info(title.replace("File:", ""))
            if info and info['url']:
                print(f"  URL: {info['url'][:80]}...")
                print(f"  Dimensions: {info['width']}x{info['height']}")
                print(f"  License: {info.get('metadata', {}).get('LicenseShortName', {}).get('value', 'unknown')}")
                
                # Download the file
                dest_path = CUSTOM_MEDIA_DIR / filename
                if download_file(info['url'], dest_path):
                    # Verify it's a valid image
                    if dest_path.stat().st_size > 1024:
                        print(f"  ✓ Saved to {dest_path}")
                    else:
                        print(f"  ✗ File too small, likely invalid")
                        dest_path.unlink(missing_ok=True)
                else:
                    print(f"  ✗ Failed to download")
            else:
                print(f"  ✗ No usable image info retrieved")
        else:
            print(f"  ✗ No good match found in search results")
    else:
        print(f"  ✗ No search results at all")
    
    time.sleep(1)  # Rate limiting

print("\n" + "=" * 60)
print("Fetch complete!")
print("=" * 60)
