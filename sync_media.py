import os
import shutil

src_dir = 'project/rdj malibu dome/custom_media'
dst_dir = 'remotion-template/public/custom_media'
os.makedirs(dst_dir, exist_ok=True)

for f in os.listdir(src_dir):
    src_path = os.path.join(src_dir, f)
    dst_path = os.path.join(dst_dir, f)
    if os.path.isfile(src_path):
        shutil.copy2(src_path, dst_path)
        print(f"Copied {f} to remotion-template/public/custom_media/")

# Also let's duplicate rdj.jpg as rdj_1.jpg, rdj_2.jpg, rdj_3.jpg, rdj_4.jpg if needed
rdj_src = os.path.join(dst_dir, 'rdj.jpg')
if os.path.exists(rdj_src):
    for i in range(1, 5):
        copy_dst = os.path.join(dst_dir, f'rdj_{i}.jpg')
        shutil.copy2(rdj_src, copy_dst)
        print(f"Created {copy_dst}")

# binishell_dome.jpg as binishell_1.jpg, binishell_2.jpg
binishell_src = os.path.join(dst_dir, 'binishell_dome.jpg')
if os.path.exists(binishell_src):
    for i in range(1, 3):
        copy_dst = os.path.join(dst_dir, f'binishell_{i}.jpg')
        shutil.copy2(binishell_src, copy_dst)
        print(f"Created {copy_dst}")
