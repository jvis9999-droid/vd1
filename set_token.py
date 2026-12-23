import os
import subprocess
import re

token = os.getenv('GITHUB_TOKEN')
if not token:
    env_path = r'C:\Users\iskan\.config\opencode\.env'
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('GH_TOKEN=') or line.startswith('GITHUB_TOKEN='):
                    token = line.strip().split('=', 1)[1].strip('"\'')
if not token:
    res = subprocess.run(['git', 'remote', '-v'], capture_output=True, text=True)
    m = re.search(r'https://([^:@]+):([^@]+)@github\.com', res.stdout)
    if m:
        token = m.group(2)

if token:
    print('Token found!')
    # Update remote URL with token
    remote_url = f"https://jvis9999-droid:{token}@github.com/jvis9999-droid/vd1.git"
    subprocess.run(['git', 'remote', 'set-url', 'origin', remote_url], check=True)
    print('Origin remote URL updated with token.')
else:
    print('Token NOT found!')
