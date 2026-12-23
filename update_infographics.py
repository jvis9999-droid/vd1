import json

manifest_path = "project/rdj malibu dome/manifest.json"
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)

for s in manifest["scenes"]:
    sf = s.get("startFrame", 0)
    sent = s.get("sentence", "").lower()
    
    # Check item (5): InfographicBoard on 3 technical scenes:
    # 1) Binishell 4-step inflation diagram (around 02:07 / frame 3900-4200)
    if 3850 <= sf <= 4250 and ("beeny" in sent or "binishell" in sent or "inflate" in sent or "flexible" in sent):
        s["component"] = "InfographicBoard"
        s["title"] = "BINISHELL 4-STEP INFLATION"
        s["media"] = "custom_media/binishell_1.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"
        
    # 2) Malibu septic-to-sewer $125M / $269K diagram (around 07:16 / frame 13000-13600)
    elif 13000 <= sf <= 13600 and ("septic" in sent or "sewer" in sent or "wastewater" in sent):
        s["component"] = "InfographicBoard"
        s["title"] = "$125M SEPTIC TO SEWER"
        s["media"] = "custom_media/coastal_erosion.jpg"
        s["media_type"] = "photo"
        s["media_kind"] = "image"

    # 3) FAIR Plan $3M cap vs $15M home value gap bar (around 11:00 / frame 19900-20500)
    elif 19900 <= sf <= 20600 and ("fair plan" in sent or "cap" in sent or "residential coverage" in sent):
        s["component"] = "InfographicBoard"
        s["title"] = "FAIR PLAN $3M VS $15M"
        s["media"] = "custom_media/qr_audit.png"
        s["media_type"] = "photo"
        s["media_kind"] = "image"

with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print("InfographicBoard scenes updated.")
