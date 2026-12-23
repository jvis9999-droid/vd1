import os
import subprocess
import json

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

res = subprocess.run(['gh', 'api', '/repos/jvis9999-droid/vd1/actions/runs/51324519967/jobs'], capture_output=True, text=True)
data = json.loads(res.stdout)
for j in data.get('jobs', []):
    print(f"Job: {j['name']} | Status: {j['status']} | Conclusion: {j['conclusion']}")
