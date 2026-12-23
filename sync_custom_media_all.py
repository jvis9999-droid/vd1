import os
import shutil

src_dir = 'project/rdj malibu dome/custom_media'
dst_dir = 'remotion-template/public/custom_media'
os.makedirs(dst_dir, exist_ok=True)

if os.path.exists(src_dir):
    for f in os.listdir(src_dir):
        shutil.copy2(os.path.join(src_dir, f), os.path.join(dst_dir, f))
        print(f"Copied {f} to remotion-template/public/custom_media/")

# Ensure exact names expected: rdj_1.jpg, rdj_2.jpg, rdj_3.jpg, rdj_4.jpg, binishell_1.jpg, binishell_2.jpg, point_dume.jpg, coastal_erosion.jpg, wildfire_scar.jpg, qr_audit.png
rdj_base = os.path.join(dst_dir, 'rdj.jpg')
if os.path.exists(rdj_base):
    for i in range(1, 5):
        shutil.copy2(rdj_base, os.path.join(dst_dir, f'rdj_{i}.jpg'))

binishell_base = os.path.join(dst_dir, 'binishell_dome.jpg')
if os.path.exists(binishell_base):
    for i in range(1, 3):
        shutil.copy2(binishell_base, os.path.join(dst_dir, f'binishell_{i}.jpg'))

print("Custom media sync completed.")
