import json

manifest_path = "project/rdj malibu dome/manifest.json"
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)

# Let's inspect scenes and update them according to user instructions:
# (2) wire EVERY scene whose narration mentions Robert Downey Jr. or Downey:
# 00:00 (scene-1) with rdj_1.jpg + 4-word title $13.4M MALIBU DOME TRAP and fix M-O-V-E -> MOVIE
# 01:39 (scene-9) with rdj_2.jpg + $13.4M counter
# 03:04 (scene-18) with rdj_3.jpg
# 04:05 (scene-24) with binishell_1.jpg
# 12:00 (scene-67) with rdj_4.jpg
# 12:42 (scene-68) with rdj_2.jpg
# plus 01:52 (scene-20 or whichever is at ~01:52 / scene-19/20) with binishell_1.jpg
# 02:31 with binishell_2.jpg
# 04:59 with coastal_erosion.jpg
# 08:06 with wildfire_scar.jpg
# 09:27/09:45/12:57 with qr_audit.png + max-6-word headline, NEVER full script paragraphs

for s in manifest["scenes"]:
    # Let's check matching by id or sentence or startFrame
    sf = s.get("startFrame", 0)
    sent = s.get("sentence", "")
    
    # 00:00 (scene-1): rdj_1.jpg, 4-word title "$13.4M MALIBU DOME TRAP", fix M-O-V-E -> MOVIE in sentence
    if s["id"] == "scene-1":
        s["media"] = "custom_media/rdj_1.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / WIKIMEDIA"
        s["title"] = "$13.4M MALIBU DOME TRAP"
        s["sentence"] = s["sentence"].replace("movie", "MOVIE").replace("screen", "screen").replace("screens", "screens")
        # Ensure sentence has MOVIE instead of spaced/hyphenated if any
        s["sentence"] = "Right as Robert Downey Jr. steps onto MOVIE screens this weekend as Doctor Doom in Avengers Doomsday, a real-life concrete dome sits on his seven-acre Malibu estate. It highlights a harsh coastal reality that just locked dozens of his neighbors out of their own homes."

    # 01:39 (scene-9 or frame around 2800-3050): rdj_2.jpg + $13.4M counter
    elif "two-thousand-nine" in sent.lower() or s["id"] == "scene-9":
        s["media"] = "custom_media/rdj_2.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / WIKIMEDIA"
        s["component"] = "PunchInStatCounter"
        s["toValue"] = 13.4
        s["prefix"] = "$"
        s["suffix"] = "M"
        s["title"] = "MALIBU ESTATE PURCHASE"

    # 03:04 (scene-18): rdj_3.jpg
    elif s["id"] == "scene-18" or (5600 <= sf <= 5800):
        s["media"] = "custom_media/rdj_3.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / WIKIMEDIA"
        s["title"] = "CONCRETE DOME REFUGE"

    # 04:05 (scene-24): binishell_1.jpg
    elif s["id"] == "scene-24" or (7500 <= sf <= 8000 and "downey" in sent.lower()):
        s["media"] = "custom_media/binishell_1.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / BINISHELL"
        s["title"] = "SEVEN-ACRE HILLTOP ESTATE"

    # 12:00 (scene-67): rdj_4.jpg
    elif s["id"] == "scene-67" or (22500 <= sf <= 22700):
        s["media"] = "custom_media/rdj_4.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / WIKIMEDIA"
        s["title"] = "ULTRA-WEALTHY BUYERS"

    # 12:42 (scene-68): rdj_2.jpg
    elif s["id"] == "scene-68" or (22800 <= sf <= 23100):
        s["media"] = "custom_media/rdj_2.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / WIKIMEDIA"
        s["title"] = "COASTAL INEQUALITY"

    # 01:52: binishell_1.jpg (scene-20 or around frame 6500)
    elif s["id"] == "scene-20" or (6400 <= sf <= 6700):
        s["media"] = "custom_media/binishell_1.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / BINISHELL"
        s["title"] = "WILDFIRE RESISTANCE"

    # 02:31: binishell_2.jpg (around frame 7100-7300)
    elif s["id"] == "scene-21" or (7100 <= sf <= 7300):
        s["media"] = "custom_media/binishell_2.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / BINISHELL"
        s["title"] = "DEFENSIBLE SPACE"

    # 04:59: coastal_erosion.jpg (around frame 8000-8400)
    elif s["id"] == "scene-26" or (8000 <= sf <= 8400):
        s["media"] = "custom_media/coastal_erosion.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / EROSION"
        s["title"] = "SOFT SANDSTONE CLIFFS"

    # 08:06: wildfire_scar.jpg (around frame 15150-15600)
    elif s["id"] == "scene-49" or (15100 <= sf <= 15600):
        s["media"] = "custom_media/wildfire_scar.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "CUSTOM MEDIA / WILDFIRE"
        s["title"] = "PALISADES BURN SCAR"

    # 09:27, 09:45, 12:57: qr_audit.png + max-6-word headline
    elif s["id"] in ("scene-56", "scene-57", "scene-69") or sf in (18207, 18954, 23376):
        s["media"] = "custom_media/qr_audit.png"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        s["media_source"] = "LEAD MAGNET QR"
        s["component"] = "QrCard"
        s["qrCta"] = True
        if s["id"] == "scene-56":
            s["title"] = "FREE MALIBU PROPERTY GUIDE"
        elif s["id"] == "scene-57":
            s["title"] = "FINE PRINT INSURANCE EXCLUSIONS"
        else:
            s["title"] = "PROTECT YOUR HOME EQUITY"

with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print("Manifest updated successfully.")
