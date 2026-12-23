import os

files = ['out/rdj-malibu-dome/DRAFT_360p.mp4', 'out/rdj-malibu-dome/qa_grid.jpg']
for f in files:
    if os.path.exists(f):
        abs_path = os.path.abspath(f)
        url_path = abs_path.replace('\\', '/').replace(' ', '%20')
        print(f"[{f}](file:///{url_path})")
