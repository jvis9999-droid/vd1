import json

with open('project/rdj malibu dome/manifest.json', 'r', encoding='utf-8') as f:
    m = json.load(f)

for i, s in enumerate(m['scenes']):
    print(f"{i}: {s.get('id')} | comp: {s.get('component')} | frame: {s.get('startFrame')} | {s.get('sentence', '')[:50]}")
