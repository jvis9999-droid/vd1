import json

manifest_path = "project/rdj malibu dome/manifest.json"
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)

for s in manifest["scenes"]:
    sf = s.get("startFrame", 0)
    sent = s.get("sentence", "").lower()
    
    # 00:37: 00:37 skyscrapers -> coastal cliff waves erosion
    if 1000 <= sf <= 1500 and ("skyscraper" in sent or "city" in sent or "morning" in sent):
        s["media_query"] = "coastal cliff waves erosion"
        s["fallback_queries"] = ["ocean waves crashing shore", "malibu cliff waves"]
        s["media"] = "custom_media/coastal_erosion.jpg"
        s["media_type"] = "photo"
        
    # 05:46: shop -> suburban gated neighborhood street
    elif 10000 <= sf <= 11000 and ("gate" in sent or "street" in sent or "road" in sent):
        s["media_query"] = "suburban gated neighborhood street"
        s["fallback_queries"] = ["gated community entrance california", "suburban road"]
        s["media"] = "custom_media/point_dume.jpg"
        s["media_type"] = "photo"

    # 10:58: watch gears -> luxury coastal villa exterior
    elif 20700 <= sf <= 21200 and ("median" in sent or "million" in sent or "home" in sent):
        s["media_query"] = "luxury coastal villa exterior"
        s["fallback_queries"] = ["luxury house malibu exterior", "modern mansion ocean view"]
        s["media"] = "custom_media/point_dume.jpg"
        s["media_type"] = "photo"

with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print("Mismatched media queries swapped.")
