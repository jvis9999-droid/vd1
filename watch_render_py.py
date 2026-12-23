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
subprocess.run(['powershell', '-Command', f'./scripts/watch_render3.ps1 {run_id} rdj-malibu-dome'])
