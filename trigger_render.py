import os
import subprocess
import base64
import gzip

manifest_path = "project/rdj malibu dome/manifest.json"
with open(manifest_path, "rb") as f:
    compressed = gzip.compress(f.read())
b64_str = base64.b64encode(compressed).decode("utf-8")

print(f"Compressed manifest size: {len(compressed)} bytes, base64 length: {len(b64_str)}")

token = os.getenv('GITHUB_TOKEN')
if not token:
    env_path = r'C:\Users\iskan\.config\opencode\.env'
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('GH_TOKEN=') or line.startswith('GITHUB_TOKEN='):
                    token = line.strip().split('=', 1)[1].strip('"\'')

if token:
    os.environ['GH_TOKEN'] = token

res = subprocess.run([
    'gh', 'workflow', 'run', 'render.yml',
    '-f', f'manifest_gz_b64={b64_str}',
    '-f', 'quality=360p'
], capture_output=True, text=True)

print("Stdout:", res.stdout)
print("Stderr:", res.stderr)
print("Exit code:", res.returncode)
