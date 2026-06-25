#!/usr/bin/env python3
"""Push the portfolio folder to GitHub and enable Pages (classic PAT flow)."""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import urllib.error

env_token = os.environ.get("GITHUB_TOKEN", "")
if not env_token:
    env_path = os.path.expanduser("~/.hermes/.env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                k = "GITHUB_TOKEN" + "="
                if line.startswith(k):
                    env_token = line.split(k, 1)[1].strip().strip('"').strip("'")
                    break
if not env_token:
    print("ERROR: GITHUB_TOKEN not set", file=sys.stderr)
    sys.exit(1)

REPO = "Christian-Portfolio-"
OWNER = "RichardWhyte"
LOCAL_DIR = "/opt/data/christian-portfolio"


def run(cmd, **kw):
    print("$ " + " ".join(cmd))
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        sys.exit(r.returncode)
    return r


# Wipe prior .git
git_dir = os.path.join(LOCAL_DIR, ".git")
if os.path.isdir(git_dir):
    shutil.rmtree(git_dir)

# Classic PAT in remote URL — works for git push
remote_url = f"https://{env_token}@github.com/{OWNER}/{REPO}.git"

env = os.environ.copy()
env["GIT_TERMINAL_PROMPT"] = "0"

run(["git", "-c", "credential.helper=", "init", "-b", "main"], cwd=LOCAL_DIR, env=env)
run(["git", "-c", "credential.helper=", "config", "user.email", "hermes@deploy.local"], cwd=LOCAL_DIR, env=env)
run(["git", "-c", "credential.helper=", "config", "user.name", "hermes-deploy"], cwd=LOCAL_DIR, env=env)
run(["git", "-c", "credential.helper=", "remote", "add", "origin", remote_url], cwd=LOCAL_DIR, env=env)

run(["git", "add", "."], cwd=LOCAL_DIR, env=env)
run(["git", "commit", "-m", "Initial portfolio + resume site"], cwd=LOCAL_DIR, env=env)
run(["git", "push", "-u", "origin", "main", "--force"], cwd=LOCAL_DIR, env=env)

print()
print("PUSHED.")


# Enable Pages via API (classic token also works here)
def api(method, path, data=None):
    url = f"https://api.github.com{path}"
    headers = {
        "Authorization": "token " + env_token,
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "hermes-deploy",
    }
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode()), resp.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode()), e.code


print("Enabling GitHub Pages...")
res, status = api("POST", f"/repos/{OWNER}/{REPO}/pages", {
    "source": {"branch": "main", "path": "/"},
})
if status in (201, 409):
    if status == 201:
        print("  Pages enabled: " + res.get('html_url', ''))
    else:
        print("  Pages already enabled")
else:
    print("  Pages response: " + str(status) + " " + str(res)[:200])

print()
print("DONE.")
print("Repo:   https://github.com/" + OWNER + "/" + REPO)
print("Pages:  https://" + OWNER + ".github.io/" + REPO + "/")
