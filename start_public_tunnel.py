import os
import sys
import time
import re
import subprocess

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
PYTHON_EXE = os.path.join(PROJECT_DIR, "venv", "Scripts", "python.exe")
RUN_PY = os.path.join(PROJECT_DIR, "run.py")
CLOUDFLARED_EXE = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai\cloudflared.exe"
PUBLIC_URL_FILE = os.path.join(PROJECT_DIR, "public_url.txt")

def main():
    print("Starting SkillMatch AI 3.0 server in background...", flush=True)
    server_proc = subprocess.Popen(
        [PYTHON_EXE, RUN_PY],
        cwd=PROJECT_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(3)

    print(f"Starting Cloudflare Quick Tunnel using {CLOUDFLARED_EXE}...", flush=True)
    tunnel_cmd = [CLOUDFLARED_EXE, "tunnel", "--url", "http://127.0.0.1:5050"]
    tunnel_proc = subprocess.Popen(
        tunnel_cmd,
        cwd=PROJECT_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    public_url = None
    url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")

    for line in iter(tunnel_proc.stdout.readline, ''):
        line_clean = line.strip()
        if line_clean:
            print(f"[cloudflared] {line_clean}", flush=True)
            match = url_pattern.search(line_clean)
            if match and not public_url:
                public_url = match.group(0)
                print("\n" + "="*70, flush=True)
                print(f"PUBLIC_URL_FOUND: {public_url}", flush=True)
                print("="*70 + "\n", flush=True)
                with open(PUBLIC_URL_FILE, "w", encoding="utf-8") as f:
                    f.write(public_url)

    server_proc.terminate()
    tunnel_proc.wait()

if __name__ == "__main__":
    main()
