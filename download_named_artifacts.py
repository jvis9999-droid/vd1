import os
import subprocess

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

run_id = '51324519967'
out_dir = 'out/rdj-malibu-dome'
os.makedirs(out_dir, exist_ok=True)

# Download individual artifacts by name to avoid conflict
for name in ['DRAFT_360p', 'qa_grid', 'THUMBNAIL', 'ATTRIBUTION']:
    try:
        subprocess.run(['gh', 'run', 'download', run_id, '-n', name, '-D', out_dir], check=True)
        print(f"Downloaded artifact: {name}")
    except Exception as e:
        print(f"Could not download {name}: {e}")

# Delete remote artifacts
artifacts = subprocess.run(['gh', 'api', f'/repos/jvis9999-droid/vd1/actions/runs/{run_id}/artifacts'], capture_output=True, text=True)
import json
data = json.loads(artifacts.stdout)
for art in data.get('artifacts', []):
    art_id = art['id']
    print(f"Deleting remote artifact {art_id}...")
    subprocess.run(['gh', 'api', '-X', 'DELETE', f'/repos/jvis9999-droid/vd1/actions/runs/{run_id}/artifacts/{art_id}'], check=False)

print("Download & cleanup complete.")
