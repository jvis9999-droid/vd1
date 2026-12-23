import os

translucent_path = "remotion-template/src/components/TranslucentZoneOverlay.tsx"
if os.path.exists(translucent_path):
    content = open(translucent_path, "r", encoding="utf-8").read()
    # Remove cyan ZONE box overlay so B-roll plays clean full-bleed
    # Let's inspect or replace box/border/background styling
    print("Found TranslucentZoneOverlay.tsx")
else:
    print("TranslucentZoneOverlay.tsx not found")
